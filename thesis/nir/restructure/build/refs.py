#!/usr/bin/env python3
"""Нумерация источников отчёта НИР (однократная замена заглушек [?]).

Источники 1–23 – из итоговой редакции (введение и глава 1, порядок сохранён).
Дальше – в порядке первого упоминания в главах 2, 3 и приложении В.
ASSIGN – источник для каждой заглушки [?] в порядке её появления в тексте.
Запуск: python3 refs.py old_refs.txt  (из каталога thesis/nir/restructure/build)
"""
import re, sys
from pathlib import Path

D = "(дата обращения: 30.11.2026)."
OLD = {}  # заполняется из old_refs.txt (номер -> описание без номера)

REG = {
 "ARCH": f"ISO/IEC/IEEE 42010:2011. Systems and software engineering – Architecture description (заменён ISO/IEC/IEEE 42010:2022) [Электронный ресурс]. URL: https://www.iso.org/standard/50508.html {D}",
 "SRC": f"Исходный код и руководство проекта [Электронный ресурс]. URL: https://github.com/ozcnii/nir/tree/main/implementation {D}",
 "STRUCT": f"Структурный подход к проектированию ИС [Электронный ресурс]. URL: http://citforum.ru/database/case/glava2_1.shtml {D}",
 "ISO24765": f"ISO/IEC/IEEE 24765:2017. Systems and software engineering – Vocabulary [Электронный ресурс]. URL: https://www.iso.org/obp/ui/#iso:std:iso-iec-ieee:24765:ed-2:v1:en {D}",
 "PROTO": f"Prototyping in UX Design – Benefits & Types [Электронный ресурс]. URL: https://www.geeksforgeeks.org/prototyping-in-ux-design-benefits-types/ {D}",
 "STARUML": f"StarUML. Documentation [Электронный ресурс]. URL: https://docs.staruml.io/ {D}",
 "BOOCH": "Буч, Г. Язык UML. Руководство пользователя [Текст] / Г. Буч, Д. Рамбо, И. Якобсон ; пер. с англ. Н. Мухина. – 2-е изд. – Москва : ДМК Пресс, 2006. – 496 с.",
 "ZEL": "Зеленко, Л. С. Методические указания к лабораторному практикуму по дисциплине «Программная инженерия» [Текст] / Л. С. Зеленко. – Самара : СГАУ, 2012.",
 "KGSU": f"Унифицированный язык моделирования UML. Базовые понятия диаграмм классов [Электронный ресурс]. URL: http://it.kgsu.ru/UML/uml_0076.html {D}",
 "ITGOST": f"Диаграмма состояний [Электронный ресурс]. URL: http://it-gost.ru/articles/view_articles/97 {D}",
 "ACAD": f"Диаграмма деятельности [Электронный ресурс]. URL: https://dic.academic.ru/dic.nsf/ruwiki/1299093 {D}",
 "SEQ": f"Диаграмма последовательности [Электронный ресурс] // Википедия. URL: https://ru.wikipedia.org/wiki/Диаграмма_последовательности {D}",
 "SUSU": f"Основные понятия баз данных [Электронный ресурс]. URL: http://inf.susu.ac.ru/Klinachev/lc_sga_26.htm {D}",
 "GOST19701": "ГОСТ 19.701-90 (ИСО 5807-85). Единая система программной документации. Схемы алгоритмов, программ, данных и систем. Обозначения условные и правила выполнения [Текст]. – Введ. 1992-01-01.",
 "GOST28806": "ГОСТ 28806-90. Качество программных средств. Термины и определения [Текст]. – Москва : Издательство стандартов, 1990. – 12 с.",
 "PY": f"Python 3.13 Documentation [Электронный ресурс]. URL: https://docs.python.org/3.13/ {D}",
 "JS": f"JavaScript [Электронный ресурс] // MDN Web Docs. URL: https://developer.mozilla.org/ru/docs/Web/JavaScript {D}",
 "DJANGO": "old:26",
 "PW": f"Playwright для Python. Документация [Электронный ресурс]. URL: https://playwright.dev/python/docs/intro {D}",
 "LEAFLET": f"Leaflet – a JavaScript library for interactive maps [Электронный ресурс]. URL: https://leafletjs.com/ {D}",
 "TANEN": "Таненбаум, Э. Современные операционные системы [Текст] / Э. Таненбаум, Х. Бос. – 4-е изд. – Санкт-Петербург : Питер, 2015. – 1120 с.",
 "KERNEL": f"The Linux Kernel Archives [Электронный ресурс]. URL: https://www.kernel.org/ {D}",
 "DEBLTS": f"Debian Long Term Support [Электронный ресурс] // Debian Wiki. URL: https://wiki.debian.org/LTS {D}",
 "VSCODE": f"Why did we build Visual Studio Code? [Электронный ресурс]. URL: https://code.visualstudio.com/docs/editor/whyvscode {D}",
 "DATE": "old:4",
 "PGABOUT": f"PostgreSQL: About [Электронный ресурс]. URL: https://www.postgresql.org/about/ {D}",
 "PSYCOPG": f"Psycopg 3 – PostgreSQL database adapter for Python [Электронный ресурс]. URL: https://www.psycopg.org/psycopg3/docs/ {D}",
 "IMPL": f"Диаграммы реализации [Электронный ресурс] // Студопедия. URL: https://studopedia.ru/7_19215_diagrammi-realizatsii.html {D}",
 "COMP": f"Диаграмма компонентов [Электронный ресурс]. URL: https://sites.google.com/site/anisimovkhv/learning/pris/lecture/tema15/tema15_2 {D}",
 "DEPLOY": f"Диаграмма развёртывания (deployment diagram) [Электронный ресурс]. URL: http://khpi-iip.mipk.kharkiv.edu/library/case/leon/gl11/gl11.html {D}",
 "PHYS": f"Физические модели данных [Электронный ресурс]. URL: https://studfile.net/preview/2556063/page:21/ {D}",
 "DEBREQ": f"Debian GNU/Linux Installation Guide. Meeting Minimum Hardware Requirements [Электронный ресурс]. URL: https://www.debian.org/releases/bookworm/amd64/ch03s04.en.html {D}",
 "WIN11": f"Windows 11. Характеристики и системные требования [Электронный ресурс]. URL: https://www.microsoft.com/ru-ru/windows/windows-11-specifications {D}",
 "PROT": "old:31", "UI": "old:32", "CI": "old:33", "CORPUS": "old:34",
 "GOLD": "old:35", "METHODS": "old:36", "USER": "old:37",
}

ASSIGN = """ARCH SRC STRUCT ISO24765 PROTO STARUML BOOCH ZEL ZEL ZEL KGSU ITGOST ACAD SEQ SEQ DATE DATE
GOST19701 GOST28806 PY JS DJANGO PW LEAFLET TANEN TANEN DEBLTS VSCODE DATE PGABOUT PSYCOPG
IMPL COMP BOOCH BOOCH PHYS DEBREQ DEBREQ WIN11 WIN11
PROT PROT UI PROT CI CORPUS CORPUS GOLD GOLD METHODS METHODS METHODS METHODS USER USER
PROT GOLD METHODS CI+METHODS METHODS METHODS METHODS USER USER USER""".split()
FILES = ["ch02-design.md", "ch03-implementation.md", "appendix-v.md"]
STOPS = ("\n## Служебные примечания", "\n---\n")


def main(old_path: str) -> None:
    for line in Path(old_path).read_text().splitlines():
        m = re.match(r"(\d+) (.*)", line)
        if m:
            OLD[int(m.group(1))] = m.group(2)
    text = lambda k: OLD[int(REG[k][4:])] if REG[k].startswith("old:") else REG[k]
    numbers: dict[str, int] = {}
    out = [OLD[n] for n in range(1, 24)]
    for n in range(1, 24):
        numbers[f"old:{n}"] = n
    def num(key: str) -> int:
        ident = REG[key] if REG[key].startswith("old:") else key
        if ident not in numbers:
            out.append(text(key))
            numbers[ident] = len(out)
        return numbers[ident]
    it = iter(ASSIGN)
    total = 0
    for f in FILES:
        p = Path("..") / f
        s = p.read_text()
        cut = min([s.find(x) for x in STOPS if s.find(x) > 0] or [len(s)])
        body, tail = s[:cut], s[cut:]
        def repl(_: re.Match) -> str:
            nonlocal total
            total += 1
            keys = next(it).split("+")
            return "[" + ", ".join(str(num(k)) for k in keys) + "]"
        body = re.sub(r"\[\?\]", repl, body)
        p.write_text(body + tail)
    assert total == len(ASSIGN), (total, len(ASSIGN))
    lines = ["# Список использованных источников", ""] + [f"{i} {t}" for i, t in enumerate(out, 1)]
    Path("../references.md").write_text("\n\n".join(lines[:2]) + "\n".join(["", *[l + "\n" for l in lines[2:]]]))
    print("replaced", total, "sources", len(out))


if __name__ == "__main__":
    main(sys.argv[1])
