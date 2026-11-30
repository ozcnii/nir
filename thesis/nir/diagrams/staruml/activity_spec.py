import json, sys
def A(id, lane, row, name, col=0): return {"id": id, "kind": "action", "lane": lane, "row": row, "col": col, "name": name}
def K(id, lane, row, kind, col=0): return {"id": id, "kind": kind, "lane": lane, "row": row, "col": col}
def E(a, b, g=None, via=None, route=None, off=None, side=None):
    d = {"from": a, "to": b}
    if off: d["off"] = off
    if side: d["labelSide"] = side
    if g: d["guard"] = g
    if via: d["via"] = via
    if route: d["route"] = route
    return d
search = {"name": "umlE5_activity_search", "type": "activity", "lanes": ["Посетитель", "Система"],
 "rowHeight": 66, "actionWidth": 150, "bus": 60,
 "nodes": [
  K("i", 0, 0, "initial"),
  A("s1", 1, 0, "Отобразить страницу «Поиск недвижимости»"),
  K("d0", 0, 2, "decision"),
  A("a1", 0, 3, "Выбрать вид сделки"), A("a2", 0, 4, "Выбрать вид жилья"), A("a3", 0, 5, "Выбрать регион"),
  A("s2", 1, 5, "Обновить список районов и станций", 1),
  A("a4", 0, 6, "Выбрать район или станцию метро"), A("a5", 0, 7, "Ввести границы цены, площади и этажа"),
  A("a6", 0, 8, "Выбрать число комнат"),
  K("m1", 1, 9, "merge"),
  A("s3", 1, 10, "Проверить введённые значения"), K("d1", 1, 11, "decision"),
  A("s5", 1, 12, "Отобрать объекты с активной публикацией"), A("s4", 1, 12, "Вывести сообщение под полем", 1),
  K("d2", 1, 13, "decision"),
  A("s7", 1, 14, "Вывести число объектов и первые 20 объектов"),
  A("s6", 1, 14, "Вывести сообщение «По выбранным фильтрам ничего не найдено»", 1),
  K("d3", 0, 15, "decision"),
  A("a7", 0, 16, "Выбрать порядок сортировки"), A("s9", 1, 16, "Упорядочить список объектов"),
  K("d4", 0, 17, "decision"),
  A("a8", 0, 18, "Нажать кнопку «Сбросить фильтры»"), A("s8", 1, 18, "Очистить условия, кроме вида сделки", 1),
  K("f", 0, 19, "final")],
 "edges": [
  E("i", "s1"), E("s1", "d0", route="topin"),
  E("d0", "a1", route="leftbus"), E("d0", "a2", route="leftbus"), E("d0", "a3", route="leftbus"),
  E("d0", "a4", route="leftbus"), E("d0", "a5", route="leftbus"), E("d0", "a6", route="leftbus"),
  E("a3", "s2"),
  E("a1", "m1", route="rightbus"), E("a2", "m1", route="rightbus"), E("s2", "m1"),
  E("a4", "m1", route="rightbus"), E("a5", "m1", route="rightbus"), E("a6", "m1", route="rightbus"),
  E("m1", "s3"), E("s3", "d1"),
  E("d1", "s4", "Значение некорректно"), E("s4", "d0", via="right", off=8),
  E("d1", "s5", "Значения корректны"), E("s5", "d2"),
  E("d2", "s7", "Объекты найдены", side="left"), E("d2", "s6", "Объектов нет"),
  E("s7", "d3", route="hfirst"),
  E("d3", "a7", "Изменить порядок"), E("a7", "s9"), E("s9", "s7"),
  E("d3", "d0", "Изменить условия", via="left", off=30),
  E("d3", "f", "Поиск завершён", via="leftdown", off=6),
  E("s6", "d4"),
  E("d4", "a8", "Сбросить фильтры"), E("a8", "s8"), E("s8", "m1", via="right", off=20),
  E("d4", "d0", "Изменить условия", via="left", off=22),
  E("d4", "f", "Поиск завершён", via="leftdown", off=14)]}
json.dump({"out": sys.argv[1], "diagrams": [search]}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
