"""Диаграмма развёртывания (подраздел 3.2.2)."""
import json, sys
def N(id, name, x, y, w, h, parent=None, kind="node"):
    d = {"id": id, "kind": kind, "name": name, "x": x, "y": y, "w": w, "h": h}
    if parent: d["parent"] = parent
    return d
def C(id, name, x, y, w=210, h=50, parent=None): return N(id, name, x, y, w, h, parent, "component")
nodes = [
    N("client", "Клиент – персональный компьютер", 20, 60, 270, 250),
    C("os_c", "Операционная система", 50, 120, parent="client"),
    C("browser", "Браузер", 50, 220, parent="client"),
    N("server", "Сервер", 360, 20, 660, 470),
    C("os_s", "Операционная система Linux", 390, 70, 260, parent="server"),
    N("app", "Контейнер приложения", 390, 150, 300, 310, parent="server"),
    C("web", "Веб-приложение", 415, 205, 250, parent="app"),
    C("collect", "Подсистема сбора сведений", 415, 300, 250, parent="app"),
    C("chromium", "Браузер Chromium", 415, 395, 250, parent="app"),
    N("dbn", "Контейнер СУБД", 715, 150, 280, 220, parent="server"),
    C("pg", "PostgreSQL", 745, 205, 220, parent="dbn"),
    C("db", "База данных", 745, 300, 220, parent="dbn"),
    N("sites", "Сайты площадок", 20, 400, 270, 90),
]
edges = [
    {"from": "os_c", "to": "browser", "kind": "dep"},
    {"from": "client", "to": "server", "kind": "path", "label": "HTTP"},
    {"from": "web", "to": "pg", "kind": "dep"},
    {"from": "collect", "to": "pg", "kind": "dep"},
    {"from": "collect", "to": "chromium", "kind": "dep"},
    {"from": "pg", "to": "db", "kind": "dep"},
    {"from": "server", "to": "sites", "kind": "path", "label": "HTTPS"},
]
dep = {"name": "umlE10_deployment", "type": "deployment", "nodes": nodes, "edges": edges}
json.dump({"out": sys.argv[1], "diagrams": [dep]}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
