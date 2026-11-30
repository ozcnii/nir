import json, re, sys
D = sys.argv[1]
def parse_uc(path, name):
    s = open(path, encoding='utf-8').read()
    nodes, edges = [], []
    for k, label, nid in re.findall(r'^(actor|usecase) "([^"]+)" as (\w+)', s, re.M):
        nodes.append({"id": nid, "kind": k, "name": label.replace('\\n', ' ')})
    for a, b in re.findall(r'^(\w+) -- (\w+)$', s, re.M):
        edges.append({"from": a, "to": b, "kind": "assoc"})
    for a, b in re.findall(r'^(\w+) \.\.> (\w+) : <<include>>', s, re.M):
        edges.append({"from": a, "to": b, "kind": "include"})
    for a, b in re.findall(r'^(\w+) \.\.> (\w+) : <<extend>>', s, re.M):
        edges.append({"from": a, "to": b, "kind": "extend"})
    for a, b in re.findall(r'^(\w+) <\.\. (\w+) : <<extend>>', s, re.M):
        edges.append({"from": b, "to": a, "kind": "extend"})
    return {"name": name, "type": "usecase", "direction": "LR", "nodesep": 0.15, "ranksep": 0.6, "nodes": nodes, "edges": edges}
diagrams = [parse_uc(f"{D}/{f}.puml", f) for f in ["umlE1_usecase", "umlE1b_usecase_view", "umlE1b_usecase_fav", "umlE1c_usecase_operator", "umlE1d_usecase_admin"]]
def cls(id, name, attrs=(), ops=()): return {"id": id, "kind": "class", "name": name, "attrs": [list(a) for a in attrs], "ops": list(ops)}
classes = {"name": "umlE4b_class_design", "type": "class", "direction": "TB", "nodesep": 0.4, "ranksep": 1.0, "nodes": [
 cls("Collector", "Сборщик", ops=["Собрать карточку(адрес публикации)", "Выполнить региональный обход(источники, регион, вид жилья, вид сделки, сегмент)", "Нормализовать сведения(карточка)"]),
 cls("Matching", "Сопоставление объявлений", ops=["Принять сведения объявления(сведения)", "Выбрать объект для объявления(сведения)"]),
 cls("Catalog", "Каталог", ops=["Отобрать объявления(условия)", "Отсортировать объекты(порядок)", "Сформировать страницу выдачи(номер)"]),
 cls("Source", "Источник", [("код", "строка"), ("включён", "логическое")], ["Включить источник()", "Отключить источник()"]),
 cls("Ad", "Объявление", [("объект", "Объект недвижимости"), ("источник", "Источник"), ("идентификатор на площадке", "строка"), ("адрес публикации", "строка"), ("вид сделки", "строка"), ("сегмент рынка", "строка"), ("описание", "строка"), ("активно", "логическое"), ("время наблюдения", "дата и время"), ("фотографии", "список"), ("время наблюдения фотографий", "дата и время")]),
 cls("Property", "Объект недвижимости", [("регион", "Регион"), ("вид жилья", "Вид жилья"), ("адрес", "строка"), ("широта", "дробное"), ("долгота", "дробное"), ("площадь", "дробное"), ("число комнат", "целое"), ("этаж", "целое"), ("этажность", "целое"), ("площадь участка", "дробное")]),
 cls("Price", "Наблюдение цены", [("объявление", "Объявление"), ("время наблюдения", "дата и время"), ("цена", "дробное"), ("вид цены", "строка")]),
 cls("Region", "Регион", [("название", "строка")], ["Добавить регион()", "Изменить регион()", "Удалить регион()"]),
 cls("PType", "Вид жилья", [("название", "строка")], ["Добавить вид жилья()", "Изменить вид жилья()", "Удалить вид жилья()"]),
 cls("Market", "Обзор цен", ops=["Рассчитать медианную цену(условия)", "Рассчитать интервал средних 50 % цен(условия)", "Распределить объявления по площадкам(условия)"]),
 cls("Favorites", "Избранное", [("объекты", "список")], ["Добавить объект(вид сделки, объект)", "Удалить объект(вид сделки, объект)"]),
 cls("Comparison", "Сравнение", [("объекты", "список")], ["Добавить объект(вид сделки, объект)", "Удалить объект(вид сделки, объект)", "Выбрать пару(объект, объект)", "Выбрать рекомендуемый вариант(бюджет, критерий)"])],
 "edges": [
 {"from": "Collector", "to": "Matching", "kind": "dep"}, {"from": "Collector", "to": "Source", "kind": "dep"},
 {"from": "Matching", "to": "Ad", "kind": "dep"}, {"from": "Matching", "to": "Property", "kind": "dep"}, {"from": "Matching", "to": "Price", "kind": "dep"},
 {"from": "Catalog", "to": "Property", "kind": "dep"}, {"from": "Catalog", "to": "Ad", "kind": "dep"}, {"from": "Catalog", "to": "Price", "kind": "dep"},
 {"from": "Source", "to": "Ad", "kind": "assoc", "m1": "1", "m2": "0..*"},
 {"from": "Ad", "to": "Property", "kind": "assoc", "m1": "1..*", "m2": "1"},
 {"from": "Ad", "to": "Price", "kind": "assoc", "m1": "1", "m2": "0..*"},
 {"from": "Property", "to": "Region", "kind": "assoc", "m1": "0..*", "m2": "1"},
 {"from": "Property", "to": "PType", "kind": "assoc", "m1": "0..*", "m2": "1"},
 {"from": "Market", "to": "Ad", "kind": "dep"}, {"from": "Market", "to": "Price", "kind": "dep"},
 {"from": "Favorites", "to": "Property", "kind": "dep"}, {"from": "Comparison", "to": "Property", "kind": "dep"}]}
diagrams.append(classes)
json.dump({"out": sys.argv[2], "diagrams": diagrams}, open(sys.argv[3], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for d in diagrams: print(d["name"], len(d["nodes"]), len(d["edges"]))
