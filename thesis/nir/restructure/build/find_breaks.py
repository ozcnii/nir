#!/usr/bin/env python3
"""Строки таблиц, начинающие новую страницу: python find_breaks.py out/report.pdf (сборка с MARK=1).
Печатает {"N": [индексы строк]} для раздела split в layout.json."""
import json, re, sys
import pymupdf

doc = pymupdf.open(sys.argv[1])
pages = {}
for i, pg in enumerate(doc):
    for m in re.finditer(r"@@([\dА-Я.]+)#(\d+)@@", pg.get_text().replace("\n", "")):
        pages[(m.group(1), int(m.group(2)))] = i
res = {}
for (num, j), p in sorted(pages.items(), key=lambda x: (x[0][0], x[0][1])):
    prev = pages.get((num, j - 1))
    if prev is not None and p != prev:
        res.setdefault(num, []).append(j)
print(json.dumps(res, ensure_ascii=False))
