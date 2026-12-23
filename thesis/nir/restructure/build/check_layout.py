#!/usr/bin/env python3
"""Проверка вёрстки PDF: python check_layout.py out/report.pdf [out/marked.pdf]
– «Продолжение таблицы N» должно открывать страницу;
– заголовок пункта не должен быть последней строкой страницы;
– пустоты больше 6 см перед рисунком;
– со вторым файлом (сборка MARK=1) сверяется, что разбивка на страницы совпадает."""
import re, sys
import pymupdf

CM = 28.35


def lines(pg):
    H = pg.rect.height
    res = []
    for b in pg.get_text("dict")["blocks"]:
        for l in b.get("lines", []):
            t = re.sub(r"@@[^@]*@@", "", "".join(s["text"] for s in l["spans"])).strip()
            if t and not (l["bbox"][1] > H - 60 and t.isdigit()):
                res.append((l["bbox"][1], l["bbox"][3], t))
    return sorted(res)


doc = pymupdf.open(sys.argv[1])
problems = 0
pages = [lines(p) for p in doc]
for i, ls in enumerate(pages):
    for k, (_, _, t) in enumerate(ls):
        if t.startswith("Продолжение таблицы") and k != 0:
            print(f"с. {i+1}: «{t}» не в начале страницы"); problems += 1
    if ls and "...." not in ls[-1][2] and (
        re.match(r"^(\d+\.)+\d* [А-ЯЁ]|^[А-В]\.\d+(\.\d+)? [А-ЯЁ]|^Расчёт объёма ", ls[-1][2])
    ) and len(ls[-1][2]) < 90:
        print(f"с. {i+1}: заголовок внизу страницы: {ls[-1][2]}"); problems += 1
    imgs = doc[i + 1].get_image_info() if i + 1 < len(doc) else []
    nxt = pages[i + 1] if i + 1 < len(pages) else []
    if ls and imgs and (not nxt or min(x["bbox"][1] for x in imgs) <= nxt[0][0]):
        gap = (doc[i].rect.height - 56.7 - ls[-1][1]) / CM
        if gap > 6:
            print(f"с. {i+1}: пустота {gap:.1f} см перед рисунком"); problems += 1
if len(sys.argv) > 2:
    other = pymupdf.open(sys.argv[2])
    norm = lambda pg: re.sub(r"@@[^@]*@@", "", re.sub(r"\s+", "", pg.get_text()))
    if len(other) != len(doc):
        print(f"число страниц отличается: {len(doc)} и {len(other)}"); problems += 1
    for i, (a, b) in enumerate(zip(doc, other)):
        if norm(a) != norm(b):
            print(f"с. {i+1}: разбивка отличается от сборки с метками"); problems += 1
            break
print("замечаний нет" if not problems else f"замечаний: {problems}")
