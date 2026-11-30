"""Диаграмма компонентов (подраздел 3.2.1)."""
import json, sys
def F(id, name): return {"id": id, "kind": "component", "name": name, "stereotype": "form"}
def C(id, name): return {"id": id, "kind": "component", "name": name}
def D(a, b): return {"from": a, "to": b, "kind": "dep"}
nodes = [F("search", "Поиск недвижимости"), F("card", "Карточка объекта"), F("map", "Поиск по карте"),
         F("fav", "Избранное"), F("cmp", "Сравнение"), F("market", "Обзор цен"),
         F("login", "Форма авторизации"), F("adm", "Панель администрирования"),
         F("src", "Источники"), F("reg", "Регионы"), F("pt", "Виды жилья"),
         C("collect", "Подсистема сбора сведений"), C("db", "БД")]
edges = [D("search", "card"), D("search", "map"), D("search", "fav"), D("search", "cmp"), D("search", "market"),
         D("map", "card"), D("fav", "card"), D("cmp", "card"), D("market", "search"), D("map", "search"),
         D("login", "adm"), D("adm", "src"), D("adm", "reg"), D("adm", "pt")] + \
        [D(x, "db") for x in ["search", "card", "map", "fav", "cmp", "market", "login", "src", "reg", "pt", "collect"]]
comp = {"name": "umlE9_component", "type": "component", "direction": "TB", "nodesep": 0.45, "ranksep": 0.6,
        "nodes": nodes, "edges": edges,
        "chains": [["market", "login"], ["card", "adm"]]}
json.dump({"out": sys.argv[1], "diagrams": [comp]}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
