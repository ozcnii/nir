# Приложение Б. Листинг модулей программы

В приложении приведены фрагменты исходного кода модулей, реализующих основные алгоритмы обработки
данных системы: приём объявления и выбор объекта, сопоставление квартир, отбор объектов для
страницы выдачи и расчёт показателей обзора цен. Фрагменты соответствуют схемам алгоритмов
на рисунках 34–37 подраздела 2.5. Исходный код написан на языке Python и расположен в каталоге app
серверной части системы.

Листинг Б.1 – Модуль catalog/publications.py: приём объявления и выбор объекта

Функция accept_snapshot реализует алгоритм приёма объявления, схема которого приведена на рисунке 34: проверяет общие поля, возвращает результат «недоступно» для недоступного объявления и выполняет запись в одной транзакции. Функция _write_snapshot ищет объявление по площадке и номеру на площадке, обрабатывает повтор, устаревшее наблюдение, смену вида сделки и снятие с публикации, проверяет сведения и выбирает объект. Функция _new_match соответствует ветви выбора объекта для нового объявления на рисунке 35, функция _record_price добавляет наблюдение цены, если цена отличается от последней записанной.

```python
def accept_snapshot(snapshot: Mapping[str, object]) -> SnapshotResult:
    """Accept one P3 snapshot atomically."""
    source = snapshot.get("source_code")
    external_id = snapshot.get("external_id")
    observed_at = snapshot.get("observed_at")
    state = snapshot.get("state")
    if (
        source not in SOURCE_CODES
        or not is_nonblank_text(external_id)
        or not isinstance(observed_at, datetime)
        or observed_at.utcoffset() is None
        or state not in ("active", "removed", "unavailable")
    ):
        return SnapshotResult("rejected", reason="invalid_envelope")
    if state == "unavailable":
        return SnapshotResult("unavailable")

    try:
        with catalog_transaction(wait=True):
            return _write_snapshot(
                cast(str, source), external_id, snapshot, observed_at
            )
    except IntegrityError as error:
        cause = error.__cause__
        if (
            isinstance(cause, CheckViolation)
            and cause.diag.constraint_name == "ad_photos_url_array"
        ):
            return SnapshotResult("rejected", reason="invalid_active_snapshot")
        raise


def _write_snapshot(
    source: str, external_id: str, snapshot: Mapping[str, object], observed_at: datetime
) -> SnapshotResult:
    publication = Ad.objects.filter(source_id=source, external_id=external_id)
    previous = publication.first()
    if previous is not None and observed_at <= previous.observed_at:
        return SnapshotResult(
            "ignored" if observed_at == previous.observed_at else "stale",
            previous.id,
            previous.property_id,
        )
    deal = snapshot.get("deal_type")
    if previous is not None and deal in DealType.values and deal != previous.deal_type:
        return SnapshotResult(
            "conflict",
            previous.id,
            previous.property_id,
            reason="deal_type_changed",
            previous_deal_type=cast(Deal, previous.deal_type),
            incoming_deal_type=cast(Deal, deal),
        )
    if snapshot["state"] == "removed":
        if deal not in DealType.values or not is_publication_url(snapshot.get("url")):
            return SnapshotResult("rejected", reason="invalid_removed_snapshot")
        if previous is None:
            return SnapshotResult("not_found")
        publication.update(is_active=False, observed_at=observed_at)
        return SnapshotResult(
            "updated" if previous.is_active else "unchanged",
            previous.id,
            previous.property_id,
        )
    if not has_active_payload(snapshot):
        return SnapshotResult("rejected", reason="invalid_active_snapshot")
    if snapshot["property_type_id"] == ROOM_TYPE_ID and snapshot["rooms"] == 0:
        return SnapshotResult("rejected", reason="invalid_active_snapshot")
    if not _references_exist(snapshot):
        return SnapshotResult("rejected", reason="unknown_reference")
    region = REGION_NAMES.get(snapshot["region_id"])
    house = (
        parse_house_address(snapshot["address"], region or "")
        if snapshot["property_type_id"] == HOUSE_TYPE_ID
        else None
    )
    match = None
    if previous is not None:
        repeat = _repeat_match(snapshot, previous, region, house)
        if isinstance(repeat, SnapshotResult):
            return repeat
        match = repeat
    if snapshot["property_type_id"] == HOUSE_TYPE_ID:
        if snapshot["floor"] is not None or snapshot["rooms"] == 0:
            return SnapshotResult("rejected", reason="invalid_house_facts")
        if previous is None and not has_confirmed_block(house):
            return SnapshotResult("rejected", reason="unconfirmed_house_block")
    if previous is None:
        match = _new_match(snapshot, region, house)
    return _store_active(snapshot, previous, match)


def _new_match(
    snapshot: ActiveSnapshot, region: str | None, house: HouseAddress | None
) -> Match | None:
    property_type = snapshot["property_type_id"]
    if region is None or property_type not in MATCHED_TYPES:
        return None
    candidates = matching_candidates(snapshot["region_id"], property_type)
    if property_type == HOUSE_TYPE_ID:
        if snapshot["area_m2"] is None or snapshot["floors_total"] is None:
            return None
        if house is not None and house.complete:
            return choose_house(snapshot, house, candidates, region)
        return None
    if property_type == ROOM_TYPE_ID:
        address = parse_room_address(snapshot["address"], region)
        return choose_room(snapshot, address, candidates, region) if address else None
    address = parse_address(snapshot["address"], region)
    return choose_flat(snapshot, address, candidates, region) if address else None


def _record_price(ad_id: int, observed_at: datetime, price: KnownPrice) -> bool:
    pair = (price["price_rub"], price["price_kind"])
    history = PriceHistory.objects.filter(ad_id=ad_id)
    latest = (
        history.order_by("-observed_at").values_list("price_rub", "price_kind").first()
    )
    if latest == pair:
        return False
    history.create(
        ad_id=ad_id, observed_at=observed_at, price_rub=pair[0], price_kind=pair[1]
    )
    return True
```

Листинг Б.2 – Модуль catalog/matching.py: правила сопоставления квартир

Функция choose_flat отбирает объекты того же дома без противоречий в уточнениях адреса, проверяет совпадение известных с обеих сторон площади, числа комнат и этажа и применяет правило сопоставления по номеру квартиры или по тексту описания. Шаблонные описания исключаются, а объявление привязывается к объекту, только если подходит ровно один объект.

```python
def choose_flat(
    incoming: ActiveSnapshot,
    address: Address,
    candidates: Iterable[Candidate],
    region: str,
) -> Match | None:
    seller = matching_description(incoming["description"])
    unit = address.detail("квартира")
    numbered: list[tuple[Address, str]] = []
    if unit is not None:
        numbered.append((address, unit))
    choices: list[tuple[Candidate, Address, bool]] = []
    for candidate in candidates:
        other = parse_address(candidate.facts["address"], region)
        if other is None or not same_house(address, other):
            continue
        other_unit = other.detail("квартира")
        same_text = seller is not None and any(
            normalize_description(text) == seller for text in candidate.descriptions
        )
        if same_text and other_unit is not None:
            numbered.append((other, other_unit))
        if details_conflict(address, other):
            continue
        common = [
            left == right
            for left, right in (
                (incoming["area_m2"], candidate.facts["area_m2"]),
                (incoming["rooms"], candidate.facts["rooms"]),
                (incoming["floor"], candidate.facts["floor"]),
            )
            if left is not None and right is not None
        ]
        if not common or not all(common):
            continue
        by_number = unit is not None and other_unit is not None
        if by_number or (
            same_text
            and incoming["area_m2"] is not None
            and incoming["area_m2"] == candidate.facts["area_m2"]
            and incoming["floor"] is not None
            and incoming["floor"] == candidate.facts["floor"]
        ):
            choices.append((candidate, other, by_number))

    valid = [
        (candidate, house)
        for candidate, house, by_number in choices
        if by_number or not _is_template(house, numbered)
    ]
    if len(valid) != 1:
        return None
    candidate, house = valid[0]
    return Match(
        candidate.property_id,
        property_patch(
            candidate.facts,
            incoming,
            address_patch(house, address),
        ),
    )
```

Листинг Б.3 – Модуль catalog/catalog_queries.py: отбор объектов для страницы выдачи

Функция matching_offers отбирает активные объявления по условиям отбора, в том числе по последней записанной цене. Функции lowest_quote и sort_properties определяют наименьшую последнюю цену объекта и порядок сортировки, функция _catalog_page отбирает объекты и разбивает список на страницы, функция read_catalog выполняет чтение в одной транзакции. Схема алгоритма приведена на рисунке 36.

```python
def matching_offers(filters: CatalogFilters) -> QuerySet[Ad]:
    values = filters.cleaned_data
    ads = Ad.objects.filter(is_active=True, deal_type=values["deal_type"])
    category = values["category"]
    if (property_type := _PROPERTY_TYPES.get(category)) is not None:
        ads = ads.filter(property__property_type_id=property_type)
    if category in (MarketSegment.RESALE, MarketSegment.NEW_BUILD):
        ads = ads.filter(market_segment=category)
    if (region := values.get("region_id")) is not None:
        ads = ads.filter(property__region_id=region)
    ads = ads.filter(location_conditions(values))
    for quantity, field in (
        ("area", "property__area_m2"),
        ("rooms", "property__rooms"),
        ("floor", "property__floor"),
    ):
        ads = ads.filter(**_with_bounds(field, filters, quantity=quantity))
    price_bounds = _with_bounds("latest_price", filters, quantity="price")
    if price_bounds:
        most_recent = PriceHistory.objects.filter(ad_id=OuterRef("pk")).order_by(
            "-observed_at"
        )
        ads = ads.alias(
            latest_price=Subquery(most_recent.values("price_rub")[:1])
        ).filter(**price_bounds)
    return ads


def lowest_quote(ads: QuerySet[Ad]) -> tuple[Subquery, Subquery]:
    latest = PriceHistory.objects.filter(ad_id=OuterRef("pk")).order_by("-observed_at")
    cheapest = (
        ads.filter(property_id=OuterRef("pk"))
        .annotate(
            quote=Subquery(latest.values("price_rub")[:1]),
            quote_kind=Subquery(latest.values("price_kind")[:1]),
        )
        .order_by(F("quote").asc(nulls_last=True), "source_id", "external_id")
    )
    return (
        Subquery(cheapest.values("quote")[:1]),
        Subquery(cheapest.values("quote_kind")[:1]),
    )


def sort_properties(properties: QuerySet[Property], sort: str) -> QuerySet[Property]:
    if not sort:
        if demo_prefix := getattr(settings, "CATALOG_DEMO_PREFIX", ""):
            demo = Ad.objects.filter(
                property_id=OuterRef("pk"), external_id__startswith=demo_prefix
            )
            return properties.order_by(Exists(demo).desc(), "pk")
        return properties.order_by("pk")
    field, _, direction = sort.partition("_")
    value = F("quote" if field == "price" else "area_m2")
    ordering = (
        value.asc(nulls_last=True)
        if direction == "asc"
        else value.desc(nulls_last=True)
    )
    return properties.order_by(ordering, "pk")


def _catalog_page(filters: CatalogFilters) -> Page[Property]:
    number: str = filters.cleaned_data["page"]
    # Beyond the range of property IDs there can be no such page.
    if len(number) > 19:
        raise EmptyPage
    ads = matching_offers(filters)
    properties = Property.objects.filter(
        Exists(ads.filter(property_id=OuterRef("pk")))
    ).select_related("region", "property_type")
    sort = filters.cleaned_data["sort"]
    if sort.startswith("price_"):
        quote, _ = lowest_quote(ads)
        properties = properties.alias(quote=quote)
    return Paginator(sort_properties(properties, sort), PAGE_SIZE).page(number)


def read_catalog(filters: CatalogFilters) -> tuple[Page[Property], list[CatalogResult]]:
    """Read the page count, properties, matching offers and prices together."""
    with read_snapshot():
        page = _catalog_page(filters)
        return page, _with_prices(list(page), matching_offers(filters))
```

Листинг Б.4 – Модуль catalog/market.py: расчёт показателей обзора цен

Функция _summarize реализует алгоритм расчёта показателей обзора цен, схема которого приведена на рисунке 37: для каждого объявления берёт последнюю цену, распределяет объявления по площадкам и видам цены, вычисляет медиану, квартили и медианы площадок.

```python
def _summarize(filters: CatalogFilters) -> dict[str, object]:
    latest = PriceHistory.objects.filter(ad_id=OuterRef("pk")).order_by("-observed_at")
    offers = (
        matching_offers(filters)
        .order_by()
        .annotate(
            amount=Subquery(latest.values("price_rub")[:1]),
            kind=Subquery(latest.values("price_kind")[:1]),
        )
    )
    sources: Counter[str] = Counter()
    exact: defaultdict[str, list[Decimal]] = defaultdict(list)
    objects: set[int] = set()
    lower_bounds = 0
    with read_snapshot():
        for source, item, amount, kind in offers.values_list(
            "source_id", "property_id", "amount", "kind"
        ).iterator():
            sources[source] += 1
            objects.add(item)
            if kind == PriceKind.LISTED and amount is not None:
                exact[source].append(amount)
            elif kind == PriceKind.FROM:
                lower_bounds += 1
    amounts = [value for prices in exact.values() for value in prices]
    quartiles = (
        quantiles(amounts, n=4, method="inclusive") if len(amounts) > 1 else None
    )
    return {
        "total": sources.total(),
        "objects": len(objects),
        "exact_count": len(amounts),
        "lower_bounds": lower_bounds,
        "unknown_count": sources.total() - len(amounts) - lower_bounds,
        "median_price": median(amounts) if amounts else None,
        "middle": (quartiles[0], quartiles[2]) if quartiles else None,
        "sources": [
            SourceSummary(
                SOURCE_LABELS.get(source, source),
                count,
                len(exact[source]),
                median(exact[source]) if exact[source] else None,
                source,
            )
            for source, count in sources.most_common()
        ],
    }
```
