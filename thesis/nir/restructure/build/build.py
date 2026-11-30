#!/usr/bin/env python3
"""Сборка отчёта НИР из markdown-разделов на основе оформления итоговой редакции.

Запуск из thesis/nir/restructure/build: bash make.sh
Содержание статическое: страницы заголовков берутся из PDF предыдущего прохода (pages.json).
"""
import copy, json, os, re, subprocess, sys
from pathlib import Path

import docx
import docx.text.paragraph
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docxcompose.composer import Composer

HERE = Path(__file__).resolve().parent
RS = HERE.parent                      # thesis/nir/restructure
NIR = RS.parent                       # thesis/nir
TEMPLATE = NIR / "Отчёт НИР — 7 семестр (итоговая редакция).docx"
OUT = HERE / "out"
PARTS = ["ch01-intro.md", "ch02-design.md", "ch03-implementation.md", "conclusion.md",
         "references.md", "appendix-a.md", "appendix-b.md", "appendix-v.md"]
STOPS = ("\n## Служебные примечания", "\n---\n")
# Новые ссылки в столбце «Результат» задания (согласовано владельцем 30.11.2026).
ASSIGNMENT = {
    "(глава 3, приложение А)": "(подразделы 2.5, 2.6 и 3.2, приложение Б)",
    "(главы 3 и 4, приложения Б и В)": "(главы 2 и 3)",
    "(разделы 4.2 и 5.1, приложение В)": "(подраздел 3.5, приложения А и В)",
    "(главы 2 и 5, приложение Г)": "(подраздел 3.5, приложение В)",
}


def body_markdown() -> str:
    chunks = []
    for name in PARTS:
        s = (RS / name).read_text()
        cut = min([s.find(x) for x in STOPS if s.find(x) > 0] or [len(s)])
        chunks.append(s[:cut].strip())
    return "\n\n".join(chunks) + "\n"


def front_document(entries) -> docx.Document:
    d = docx.Document(str(TEMPLATE))
    body = d.element.body
    toc = next(p for p in d.paragraphs if p.style.name == "Structural" and p.text.strip() == "СОДЕРЖАНИЕ")
    el = toc._p.getnext()
    while el is not None and el.tag != qn("w:sectPr"):
        nxt = el.getnext()
        body.remove(el)
        el = nxt
    anchor = toc._p
    for level, title, page in entries:
        p = d.add_paragraph(style=f"toc {level}")
        p.add_run(f"{title}\t{page}")
        anchor.addnext(p._p)
        anchor = p._p
    hits = 0
    for t in d.tables:
        for row in t.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for old, new in ASSIGNMENT.items():
                        if old in p.text:
                            text = p.text.replace(old, new)
                            for r in p.runs[1:]:
                                r._r.getparent().remove(r._r)
                            p.runs[0].text = text
                            hits += 1
    assert hits == len(ASSIGNMENT), hits
    used = {v for el in body.iter() for k, v in el.attrib.items() if k == qn("r:embed") or k == qn("r:id")}
    for rid, rel in list(d.part.rels.items()):
        if rel.reltype.endswith("/image") and rid not in used:
            del d.part.rels[rid]
    return d


def shrink_media(path: Path, max_width: int = 1800) -> None:
    """Уменьшает PNG шире max_width внутри DOCX (печать 16 см ≈ 285 dpi)."""
    import io, zipfile
    from PIL import Image
    src = zipfile.ZipFile(path)
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename.startswith("word/media/") and item.filename.endswith(".png"):
                im = Image.open(io.BytesIO(data))
                if im.width > max_width:
                    im = im.resize((max_width, round(im.height * max_width / im.width)), Image.LANCZOS)
                    buf = io.BytesIO(); im.save(buf, "PNG", optimize=True); data = buf.getvalue()
            dst.writestr(item, data)
    src.close()
    tmp.replace(path)


def set_style(p, name):
    p.style = p.part.document.styles[name]


def no_indent(p, align=None):
    pf = p.paragraph_format
    pf.first_line_indent = 0
    pf.left_indent = 0
    if align is not None:
        p.alignment = align


def outline_body_text(p):
    ppr = p._p.get_or_add_pPr()
    lvl = OxmlElement("w:outlineLvl"); lvl.set(qn("w:val"), "9")
    ppr.append(lvl)


def table_borders(tbl):
    tblPr = tbl._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single"); b.set(qn("w:sz"), "4"); b.set(qn("w:space"), "0"); b.set(qn("w:color"), "000000")
        borders.append(b)
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    tblPr.append(borders)


def format_body(d: docx.Document) -> None:
    styles = {s.name for s in d.styles}
    in_appendix = False
    for p in d.paragraphs:
        name, text = p.style.name, p.text.strip()
        if name.startswith("Heading"):
            level = int(name.split()[-1])
            if level == 1 and not re.match(r"\d+ ", text):
                upper = text.upper()
                if upper.startswith("ПРИЛОЖЕНИЕ"):
                    in_appendix = True
                    head, _, title = text.partition(". ")
                    for r in p.runs[1:]:
                        r._r.getparent().remove(r._r)
                    p.runs[0].text = head.upper()
                    p.runs[0].add_break()
                    p.runs[0].add_text(title)
                else:
                    for r in p.runs[1:]:
                        r._r.getparent().remove(r._r)
                    p.runs[0].text = upper
                set_style(p, "Structural")
            continue
        if name in ("Body Text", "First Paragraph", "Compact"):
            set_style(p, "Normal")
        if re.match(r"(Таблица|Листинг) [\dА-Я]", text) and " – " in text[:20]:
            set_style(p, "Table Caption")
            p.paragraph_format.keep_with_next = True
        elif name in ("Image Caption",) or re.match(r"Рисунок [\dА-Я.]+ – ", text) and not p._p.findall(".//" + qn("w:drawing")):
            set_style(p, "Figure Caption")
        elif p._p.findall(".//" + qn("w:drawing")):
            set_style(p, "Figure Image")
            p.paragraph_format.keep_with_next = True
        elif name == "Source Code" or p._p.find(".//" + qn("w:rStyle")) is not None and "Verbatim" in (p._p.find(".//" + qn("w:rStyle")).get(qn("w:val")) or ""):
            no_indent(p, WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.line_spacing = 1.0
            for run in p.runs:
                run.font.name = "Courier New"
                run.font.size = Pt(9)
                rpr = run._r.get_or_add_rPr()
                fonts = rpr.find(qn("w:rFonts"))
                for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                    fonts.set(qn(attr), "Courier New")
    refs = False
    for p in d.paragraphs:
        text = p.text.strip()
        if p.style.name == "Structural":
            refs = text.startswith("СПИСОК")
        elif refs and re.match(r"\d+ ", text):
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    for t in d.tables:
        if len(t.columns) >= 6:
            for row in t.rows:
                for cell in row.cells:
                    for cp in cell.paragraphs:
                        for run in cp.runs:
                            run.font.size = Pt(10)
        t.style = d.styles["Table Grid"]
        table_borders(t)
        for row in t.rows:
            for cell in row.cells:
                for cp in cell.paragraphs:
                    set_style(cp, "Table Cell") if "Table Cell" in styles else no_indent(cp, WD_ALIGN_PARAGRAPH.LEFT)


def format_formulas(d: docx.Document) -> None:
    """Памятка СТО, п. 15: формула по центру, номер по правому краю, «где» без отступа."""
    for p in d.paragraphs:
        text = p.text.strip()
        if p.style.name != "Normal" or not p.runs:
            continue
        if text.startswith("где "):
            p.paragraph_format.first_line_indent = 0
        elif re.match(r"^[^\s–]+ = ", text):
            pf = p.paragraph_format
            pf.first_line_indent = 0
            pf.left_indent = 0
            number = re.search(r",\s*\((\d+)\)$", text)
            if not number:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                continue
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            pf.tab_stops.add_tab_stop(Cm(8.5), WD_TAB_ALIGNMENT.CENTER)
            pf.tab_stops.add_tab_stop(Cm(17), WD_TAB_ALIGNMENT.RIGHT)
            last = p.runs[-1]
            assert re.search(r",\s*\(\d+\)$", last.text), text
            last.text = re.sub(r",\s*\(\d+\)$", ",", last.text)
            p.add_run(f"\t({number.group(1)})")
            p.runs[0].text = "\t" + p.runs[0].text


def dash_bullets(d: docx.Document) -> None:
    numbering = d.part.numbering_part.element
    for lvl in numbering.iter(qn("w:lvl")):
        fmt = lvl.find(qn("w:numFmt"))
        txt = lvl.find(qn("w:lvlText"))
        if fmt is not None and fmt.get(qn("w:val")) == "bullet" and txt is not None:
            txt.set(qn("w:val"), "–")
            rpr = lvl.find(qn("w:rPr"))
            if rpr is not None:
                lvl.remove(rpr)


def toc_headings(d):
    res = []
    for p in d.paragraphs:
        name = p.style.name
        if p._p.pPr is not None and p._p.pPr.find(qn("w:outlineLvl")) is not None:
            continue
        if name == "Structural":
            parts = [x.strip() for x in p.text.split("\n") if x.strip()]
            res.append((1, ". ".join(parts)))
        elif name.startswith("Heading "):
            res.append((int(name.split()[-1]), p.text.strip()))
    return res


def template_heading_ids(d: docx.Document) -> None:
    """Pandoc ставит заголовкам стили Heading1–3; в шаблоне им соответствуют стили с id 1–3.
    Ссылки на стили, которых нет в шаблоне (например, Compact у пунктов списков), удаляются."""
    ids = {s.style_id for s in d.styles}
    for el in list(d.element.body.iter(qn("w:pStyle"))):
        val = el.get(qn("w:val"))
        if val in ("Heading1", "Heading2", "Heading3") and val[-1] in ids:
            el.set(qn("w:val"), val[-1])
        elif val not in ids:
            el.getparent().remove(el)


def move_after_caption(img, cap, k, num):
    """Переносит k абзацев, стоящих после подписи cap, перед абзацем-рисунком img."""
    moved = 0
    while moved < k:
        nxt = cap.getnext()
        assert nxt is not None and nxt.tag in (qn("w:p"), qn("w:bookmarkStart"), qn("w:bookmarkEnd")), num
        if nxt.tag == qn("w:p"):
            style = nxt.find(qn("w:pPr") + "/" + qn("w:pStyle"))
            # переносится обычный текст, таблица с подписью или (для А.1) заголовок пункта с текстом
            assert not nxt.findall(".//" + qn("w:drawing")), (num, "рисунок")
            if style is not None and style.get(qn("w:val")) == "TableCaption":
                # таблица переносится вместе с подписью и считается одним абзацем
                tbl = nxt.getnext()
                assert tbl.tag == qn("w:tbl"), num
                img.addprevious(nxt)
                img.addprevious(tbl)
                moved += 1
                continue
            assert style is None or style.get(qn("w:val")) == "31" and k > 1, (num, style.get(qn("w:val")))
        img.addprevious(nxt)
        moved += nxt.tag == qn("w:p")


def apply_layout(d: docx.Document, cfg: dict) -> None:
    """Доводка вёрстки по layout.json (памятка СТО, п. 17: без пустот перед рисунками).
    move: {"N": k} – k абзацев после подписи рисунка N переносятся перед рисунком,
          {"N": [k, "M"]} или {"N": [[k1, "M1"], [k2, "M2"]]} – абзацы после подписей рисунков M
          переносятся перед рисунком N;
    scale: {"N": s} – рисунок N уменьшается до доли s (не меньше 0,85)."""
    caps = {}
    for p in d.paragraphs:
        m = re.match(r"Рисунок ([\dА-Я.]+) – ", p.text.strip())
        if m and p.style.name == "Figure Caption":
            img = p._p.getprevious()
            assert img is not None and img.findall(".//" + qn("w:drawing")), m.group(1)
            caps[m.group(1)] = (img, p._p)
    for num, spec in cfg.get("move", {}).items():
        img, _ = caps[num]
        spec = [[spec, num]] if isinstance(spec, int) else [spec] if isinstance(spec[0], int) else spec
        for k, src in spec:
            move_after_caption(img, caps[src][1], k, num)
    a_ext = "{http://schemas.openxmlformats.org/drawingml/2006/main}ext"
    for num, s in cfg.get("scale", {}).items():
        assert 0.85 <= s <= 1, (num, s)
        img, _ = caps[num]
        for el in img.iter(qn("wp:extent"), a_ext):
            for a in ("cx", "cy"):
                if el.get(a):
                    el.set(a, str(round(int(el.get(a)) * s)))


def table_number(tbl):
    prev = tbl.getprevious()
    while prev is not None and prev.tag != qn("w:p"):
        prev = prev.getprevious()
    m = re.match(r"Таблица ([\dА-Я.]+) – ", prev.xpath("string(.)").strip()) if prev is not None else None
    return m.group(1) if m else None


def mark_tables(d: docx.Document) -> None:
    """Служебная сборка (MARK=1): в первую ячейку каждой строки таблицы добавляется невидимая
    метка @@N#j@@ (1 пт, белый цвет), по которой find_breaks.py находит страницу строки."""
    for t in d.tables:
        num = table_number(t._tbl)
        if not num:
            continue
        for j, tr in enumerate(t._tbl.tr_lst):
            if j == 0:
                continue
            para = tr.tc_lst[0].findall(qn("w:p"))[-1]
            r = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
            col = OxmlElement("w:color"); col.set(qn("w:val"), "FFFFFF")
            sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "2")
            rpr.append(col); rpr.append(sz); r.append(rpr)
            tx = OxmlElement("w:t"); tx.text = f"@@{num}#{j}@@"; r.append(tx)
            para.append(r)


def row_props(tr, header=False):
    trpr = tr.get_or_add_trPr()
    for tag in ("w:cantSplit",) + (("w:tblHeader",) if header else ()):
        if trpr.find(qn(tag)) is None:
            trpr.append(OxmlElement(tag))


def split_tables(d: docx.Document, splits: dict, keep=()) -> None:
    """«Продолжение таблицы N» (пример №4, с. 44): таблица делится перед строками из splits[N],
    над каждой частью ставится надпись, шапка повторяется. Таблицы из keep не делятся."""
    for t in d.tables:
        tbl = t._tbl
        num = table_number(tbl)
        for k, tr in enumerate(tbl.tr_lst):
            row_props(tr, header=k == 0)
            if num in keep and k < len(tbl.tr_lst) - 1:
                for para in tr.iter(qn("w:p")):
                    docx.text.paragraph.Paragraph(para, None).paragraph_format.keep_with_next = True
        if num not in splits:
            continue
        rows = list(tbl.tr_lst)
        cuts = sorted(splits[num])
        assert all(0 < c < len(rows) for c in cuts), (num, cuts)
        anchor = tbl
        for i, start in enumerate(cuts):
            end = cuts[i + 1] if i + 1 < len(cuts) else len(rows)
            part = copy.deepcopy(tbl)
            for tr in part.tr_lst[1:]:
                part.remove(tr)
            for tr in rows[start:end]:
                part.append(tr)
            cap = d.add_paragraph(f"Продолжение таблицы {num}", style="Table Caption")._p
            cap.get_or_add_pPr()
            cap_p = docx.text.paragraph.Paragraph(cap, None)
            cap_p.paragraph_format.keep_with_next = True
            anchor.addnext(cap)
            cap.addnext(part)
            anchor = part


def main() -> None:
    OUT.mkdir(exist_ok=True)
    md = OUT / "body.md"
    md.write_text(body_markdown())
    raw = OUT / "body-raw.docx"
    subprocess.run(["pandoc", str(md), "-f", "markdown+subscript", "--resource-path", str(RS),
                    "--reference-doc", str(TEMPLATE), "--syntax-highlighting=none", "-o", str(raw)], check=True)
    body = docx.Document(str(raw))
    format_body(body)
    format_formulas(body)
    dash_bullets(body)
    template_heading_ids(body)
    layout = HERE / "layout.json"
    cfg = json.loads(layout.read_text()) if layout.exists() else {}
    apply_layout(body, cfg)
    if os.environ.get("MARK") == "1":
        mark_tables(body)
    split_tables(body, cfg.get("split", {}), cfg.get("keep", []))
    body.save(str(OUT / "body.docx"))
    pages = json.loads(Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else {}
    entries = [(lvl, t, pages.get(t, 0)) for lvl, t in toc_headings(body)]
    (OUT / "headings.json").write_text(json.dumps(toc_headings(body), ensure_ascii=False, indent=1))
    front = front_document(entries)
    composer = Composer(front)
    composer.append(docx.Document(str(OUT / "body.docx")))
    composer.save(str(OUT / "report.docx"))
    shrink_media(OUT / "report.docx")
    print("built", OUT / "report.docx")


if __name__ == "__main__":
    main()
