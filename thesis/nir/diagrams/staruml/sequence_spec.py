import json, sys
def M(a, b, name, args=None, sort="call", tag=None, until=None):
    d = {"msg": [a, b], "name": name, "sort": sort}
    if args: d["args"] = args
    if tag: d["tag"] = tag
    if until: d["until"] = until
    return d
def R(a, b, name, tag=None): return M(a, b, name, sort="reply", tag=tag)
def F(kind, *ops, full=False):
    d = {"frag": kind, "ops": [{"guard": g, "items": its} for g, its in ops]}
    d["full"] = True
    return d
V, P, C, D = "v", "p", "c", "db"
def select(cond, tag):
    return [M(P, C, "Отобрать объявления", cond),
            M(C, D, "Выбрать", "объекты по условиям"),
            R(D, C, "объекты"),
            M(C, C, "Сформировать страницу выдачи", "номер"),
            R(C, P, "страница выдачи", tag=tag)]
items = [
    M(V, P, "Открыть", "раздел «Поиск»", until="t7"),
    *select("условия", None),
    M(P, P, "Вывести", "панель фильтров, список объектов", tag="t7"),
    F("loop", ("Посетитель изменяет условия", [
        F("alt",
          ("Выбран регион", [
              M(V, P, "Выбрать", "регион", until="t11"),
              M(P, P, "Вывести", "«Обновляем список районов и станций…»"),
              M(P, D, "Запросить", "районы и станции региона"),
              R(D, P, "районы и станции"),
              F("alt",
                ("Районы и станции есть", [M(P, P, "Заполнить", "поля «Район», «Метро»", tag="t11a")]),
                ("Районов и станций нет", [M(P, P, "Вывести", "«Нет данных» в полях «Район», «Метро»", tag="t11")]), full=True)]),
          ("Изменено другое условие", [
              M(V, P, "Изменить", "условие отбора")])),
        M(P, P, "Проверить", "введённые значения", until="t19"),
        F("alt",
          ("Значение некорректно", [M(P, P, "Вывести", "сообщение под полем")]),
          ("Значения корректны", [
              *select("условия", "t19"),
              F("alt",
                ("Объекты найдены", [
                    M(P, P, "Вывести", "число объектов, первые 20 объектов"),
                    F("opt", ("Изменить порядок", [
                        M(V, P, "Выбрать", "сортировку", until="t26"),
                        M(P, C, "Отсортировать объекты", "порядок"),
                        M(C, D, "Выбрать", "объекты, порядок"),
                        R(D, C, "объекты"),
                        M(C, C, "Сформировать страницу выдачи", "номер"),
                        R(C, P, "страница выдачи"),
                        M(P, P, "Вывести", "упорядоченный список", tag="t26")]))]),
                ("Объектов нет", [
                    M(P, P, "Вывести", "«По выбранным фильтрам ничего не найдено»"),
                    F("opt", ("Сбросить фильтры", [
                        M(V, P, "Нажать", "«Сбросить фильтры»", until="t34"),
                        *select("вид сделки", None),
                        M(P, P, "Вывести", "список объектов", tag="t34")]))]))]))]),
      full=True),
]
seq = {"name": "Поиск жилья", "file": "umlE7_sequence_search", "type": "sequence", "fontSize": 15,
       "layout": {"frameW": 1050, "fragLeft": 15, "fragRight": 1040, "fragHead": 80, "opHead": 58, "inset": 14,
                  "step": 42, "selfStep": 54, "firstGap": 48, "headH": 44},
       "lifelines": [
           {"id": V, "actor": "Посетитель", "x": 78, "w": 100},
           {"id": P, "name": "Страница «Поиск недвижимости»", "x": 345, "w": 250},
           {"id": C, "name": "Каталог", "x": 680, "w": 120, "selfLabelLeft": True},
           {"id": D, "name": "База данных", "x": 960, "w": 130}],
       "items": items}
json.dump({"out": sys.argv[1], "diagrams": [seq]}, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
