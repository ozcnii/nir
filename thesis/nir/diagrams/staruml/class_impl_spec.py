"""Диаграмма классов этапа реализации (подраздел 3.2.3)."""
import json, sys
def cls(id, name, attrs=(), ops=(), st=None):
    d = {"id": id, "kind": "class", "name": name, "attrs": [list(a) for a in attrs], "ops": list(ops)}
    if st: d["stereotype"] = st
    return d
def mod(id, name, ops): return cls(id, name, (), ops, "module")
def A(a, b, m1, m2): return {"from": a, "to": b, "kind": "assoc", "m1": m1, "m2": m2}
def D(a, b): return {"from": a, "to": b, "kind": "dep"}
nodes = [
    cls("Source", "Source", [("code", "str"), ("enabled", "bool")]),
    cls("Region", "Region", [("name", "str")]),
    cls("PropertyType", "PropertyType", [("name", "str")]),
    cls("Property", "Property", [("region", "Region"), ("property_type", "PropertyType"), ("address", "str"),
        ("latitude", "Decimal"), ("longitude", "Decimal"), ("area_m2", "Decimal"), ("rooms", "int"),
        ("floor", "int"), ("floors_total", "int"), ("land_area_m2", "Decimal")]),
    cls("Ad", "Ad", [("property", "Property"), ("source", "Source"), ("external_id", "str"), ("url", "str"),
        ("deal_type", "str"), ("market_segment", "str"), ("description", "str"), ("is_active", "bool"),
        ("observed_at", "datetime"), ("photos", "list"), ("photos_observed_at", "datetime")]),
    cls("PriceHistory", "PriceHistory", [("ad", "Ad"), ("observed_at", "datetime"), ("price_rub", "Decimal"),
        ("price_kind", "str")]),
    cls("CatalogFilters", "CatalogFilters", [("deal_type", "str"), ("category", "str"), ("region_id", "int"),
        ("district", "str"), ("metro", "str"), ("price_min", "Decimal"), ("price_max", "Decimal"),
        ("area_min", "Decimal"), ("area_max", "Decimal"), ("rooms_min", "int"), ("rooms_max", "int"),
        ("floor_min", "int"), ("floor_max", "int"), ("sort", "str"), ("page", "str")],
        ["set_region_choices()", "set_location_choices()", "clean()", "field_errors()", "canonical_query()"]),
    cls("CatalogResult", "CatalogResult", [("property", "Property"), ("offers", "list")]),
    mod("catalog_queries", "catalog_queries", ["matching_offers()", "sort_properties()",
        "read_catalog()", "read_selected()"]),
    mod("shortlist", "shortlist", ["favorites()", "saved_properties()"]),
    mod("comparison", "comparison", ["selected_property()", "recommendation()"]),
    mod("market", "market", ["market()"]),
    cls("Command", "Command", [], ["add_arguments()", "handle()"]),
    mod("search", "search", ["collect_search()"]),
    mod("one_card", "one_card", ["collect_card()"]),
    cls("ActiveSnapshot", "ActiveSnapshot", [("source_code", "str"), ("external_id", "str"), ("observed_at", "datetime"), ("url", "str"), ("region_id", "int"), ("property_type_id", "int"),
        ("deal_type", "str"), ("market_segment", "str"), ("description", "str"), ("price", "KnownPrice"),
        ("photos", "KnownPhotos")]),
    mod("publications", "publications", ["accept_snapshot()"]),
    mod("matching", "matching", ["choose_flat()", "property_patch()"]),
    cls("SourceAdmin", "SourceAdmin", [], ["has_add_permission()", "has_delete_permission()", "save_model()"]),
    cls("ReferenceAdmin", "ReferenceAdmin", [], ["delete_model()", "delete_view()"]),
]
edges = [
    A("Source", "Ad", "1", "0..*"), A("Ad", "Property", "1..*", "1"), A("Ad", "PriceHistory", "1", "0..*"),
    A("Region", "Property", "1", "0..*"), A("PropertyType", "Property", "1", "0..*"),
    D("catalog_queries", "CatalogFilters"), D("catalog_queries", "CatalogResult"), D("catalog_queries", "Ad"),
    D("CatalogResult", "Property"), D("shortlist", "catalog_queries"), D("comparison", "CatalogResult"),
    D("market", "catalog_queries"), D("market", "PriceHistory"), D("market", "CatalogFilters"), D("catalog_queries", "PriceHistory"), D("shortlist", "comparison"),
    D("Command", "search"), D("Command", "one_card"), D("search", "publications"), D("one_card", "publications"), D("search", "Source"), D("one_card", "Source"),
    D("publications", "ActiveSnapshot"), D("publications", "matching"), D("publications", "Ad"),
    D("SourceAdmin", "Source"), D("ReferenceAdmin", "Region"), D("ReferenceAdmin", "PropertyType"),
]
diag = {"name": "umlE11_class_impl", "type": "class", "direction": "TB", "nodesep": 0.3, "ranksep": 0.75,
        "nodes": nodes, "edges": edges}
json.dump({"out": sys.argv[1], "diagrams": [diag]}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
