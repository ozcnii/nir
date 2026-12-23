#!/usr/bin/env python3
"""Номера страниц заголовков по PDF: python3 pages.py out/report.pdf out/headings.json > pages.json"""
import json
import re
import subprocess
import sys

ASSIGNMENT_TOC_TITLE = (
    "Задания по практике для выполнения определенных видов работ, связанных с будущей "
    "профессиональной деятельностью (сбор и анализ данных и материалов, проведение исследований)"
)

pdf, heads = sys.argv[1], json.load(open(sys.argv[2], encoding="utf-8"))
n = int(
    re.search(
        r"Pages:\s+(\d+)",
        subprocess.run(["pdfinfo", pdf], capture_output=True, text=True, check=True).stdout,
    ).group(1)
)
norm = lambda s: re.sub(r"[\s\u00a0]+", "", s)
texts = [
    norm(subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), pdf, "-"], capture_output=True, text=True, check=True).stdout)
    for i in range(1, n + 1)
]

res: dict[str, int] = {}

# 1. Страница «Задания по практике» (после Содержания, содержит приказ по университету)
assign_idx = next(
    (i for i, t in enumerate(texts) if i >= 1 and "Заданияпопрактикедлявыполнения" in t and "приказомпоуниверситету" in t),
    None,
)
if assign_idx is not None:
    res[ASSIGNMENT_TOC_TITLE] = assign_idx + 1
    search_from = assign_idx + 1
else:
    search_from = 2

# 2. Начало основной части: страница с «ВВЕДЕНИЕ» после задания и содержания
page = next(i for i, t in enumerate(texts) if i >= search_from and t.startswith("ВВЕДЕНИЕ"))

for level, title in heads:
    key = norm(title)
    if title.startswith("ПРИЛОЖЕНИЕ"):
        key = norm(title.split(". ")[0])
    key = key[:40]
    for i in range(page, n):
        if key in texts[i]:
            page = i
            res[title] = i + 1
            break
    else:
        print("NOT FOUND", title, file=sys.stderr)

print(json.dumps(res, ensure_ascii=False, indent=1))
