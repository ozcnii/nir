#!/usr/bin/env python3
"""Номера страниц заголовков по PDF: python3 pages.py out/report.pdf out/headings.json > pages.json"""
import json, re, subprocess, sys

pdf, heads = sys.argv[1], json.load(open(sys.argv[2]))
n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
norm = lambda s: re.sub(r"[\s ]+", "", s)
texts = [norm(subprocess.run(["pdftotext", "-f", str(i), "-l", str(i), pdf, "-"], capture_output=True, text=True).stdout)
         for i in range(1, n + 1)]
# начало основной части: страница с «ВВЕДЕНИЕ» после содержания
page = next(i for i, t in enumerate(texts) if i > 2 and t.startswith("ВВЕДЕНИЕ"))
res = {}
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
