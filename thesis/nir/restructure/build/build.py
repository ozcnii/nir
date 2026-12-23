#!/usr/bin/env python3
"""Сборка отчёта НИР из markdown-разделов по шаблону Ш_4_7_25 и требованиям СТО.

Запуск из thesis/nir/restructure/build: bash make.sh
Архивный файл «Отчёт НИР — 7 семестр (итоговая редакция).docx» используется только как
--reference-doc (поля 30/10/20/20, колонтитулы и стили основного текста) и не изменяется.
"""
import copy
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import docx
import docx.text.paragraph
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docxcompose.composer import Composer

HERE = Path(__file__).resolve().parent
RS = HERE.parent                      # thesis/nir/restructure
NIR = RS.parent                       # thesis/nir
TEMPLATE = NIR / "Отчёт НИР — 7 семестр (итоговая редакция).docx"
OUT = HERE / "out"
PARTS = [
    "ch01-intro.md",
    "ch02-design.md",
    "ch03-implementation.md",
    "conclusion.md",
    "references.md",
    "appendix-a.md",
    "appendix-b.md",
    "appendix-v.md",
]
STOPS = ("\n## Служебные примечания", "\n---\n")

ASSIGNMENT_TOC_TITLE = (
    "Задания по практике для выполнения определенных видов работ, связанных с будущей "
    "профессиональной деятельностью (сбор и анализ данных и материалов, проведение исследований)"
)

# 5 строк таблицы задания по официальному шаблону Ш_4_7_25 (обновлён 21.12.2026):
# все 5 компетенций и 15 индикаторов ОПК-1..ОПК-6.
ASSIGNMENT_ROWS = [
    (
        [
            "ОПК-1. Способен применять фундаментальные знания, полученные в области математических и (или) естественных наук, и использовать их в профессиональной деятельности.",
            "ОПК-1.1. Использует основные положения и концепции в области математических и естественных наук, базовые теории коммуникации; знает основную терминологию.",
            "ОПК-1.2. Осуществляет первичный сбор и анализ материала, интерпретирует различные математические объекты.",
            "ОПК-1.3. Применяет опыт работы с решением стандартных математических задач и применяет его в профессиональной деятельности.",
        ],
        "Задание 1. Провести анализ предметной области рынка онлайн-объявлений о недвижимости и существующих систем-аналогов, сформулировать постановку задачи и требования к разрабатываемой системе.",
        "Определены понятия, сущности, связи и бизнес-правила предметной области, сопоставлены пять систем-аналогов и сформулированы требования к системе (глава 1).",
    ),
    (
        [
            "ОПК-3. Способен к разработке алгоритмических и программных решений в области системного и прикладного программирования, математических, информационных и имитационных моделей, созданию информационных ресурсов глобальных сетей, образовательного контента, прикладных баз данных, тестов и средств тестирования систем и средств на соответствие стандартам и исходным требованиям.",
            "ОПК-3.1. Понимает методы теории алгоритмов, методы системного и прикладного программирования, основные положения и концепции в области математических, информационных и имитационных моделей.",
            "ОПК-3.2. Соотносит знания в области программирования, интерпретирует прочитанное, определяет и создает информационные ресурсы глобальных сетей, образовательного контента, средств тестирования систем.",
            "ОПК-3.3. Имеет практический опыт применения разработки программного обеспечения.",
        ],
        "Задание 2. Разработать алгоритмы сбора, нормализации, сопоставления, отбора и анализа объявлений, выбрать программные средства и реализовать программные модули, базу данных и тесты системы.",
        "Разработаны схемы алгоритмов обработки данных, выбраны программные средства и реализованы сбор, сопоставление, хранение, выборки, интерфейс и автоматические тесты (подразделы 2.5, 2.6, 3.1–3.3 и 3.5.1, приложение Б).",
    ),
    (
        [
            "ОПК-4. Способен участвовать в разработке технической документации программных продуктов и комплексов с использованием стандартов, норм и правил, а также в управлении проектами создания информационных систем на стадиях жизненного цикла.",
            "ОПК-4.1. Использует принципы сбора и анализа информации, создания информационных систем на стадиях жизненного цикла.",
            "ОПК-4.2. Осуществляет управление проектами информационных систем.",
            "ОПК-4.3. Демонстрирует практический опыт анализа и интерпретации информационных систем.",
        ],
        "Задание 3. Спроектировать архитектуру, структурную схему, прототип интерфейса, диаграммы UML и логическую модель базы данных, подготовить проектную и эксплуатационную документацию системы.",
        "Обоснована двухзвенная архитектура, построены структурная схема, прототипы экранов, диаграммы UML, логическая и физическая модели БД в нотации IDEF1X, составлено руководство пользователя (подразделы 2.1–2.4, 3.2–3.3, приложение А).",
    ),
    (
        [
            "ОПК-5. Способен инсталлировать и сопровождать программное обеспечение информационных систем и баз данных, в том числе отечественного происхождения, с учетом информационной безопасности.",
            "ОПК-5.1. Понимает методику установки и администрирования информационных систем и баз данных. Знаком с содержанием Единого реестра российских программ.",
            "ОПК-5.2. Реализует техническое сопровождение информационных систем и баз данных.",
            "ОПК-5.3. Использует практические навыки установки и инсталляции программных комплексов, применения основ сетевых технологий.",
        ],
        "Задание 4. Выбрать и обосновать комплекс технических средств, рассчитать объём памяти и настроить развёртывание, запуск и администрирование локального стенда системы.",
        "Выбраны технические средства, рассчитан объём памяти, проверены контейнеризованный запуск, корректная остановка сбора и функции администратора (подразделы 3.4 и 3.5.1, приложение А).",
    ),
    (
        [
            "ОПК-6. Способен понимать принципы работы современных информационных технологий и использовать их для решения задач профессиональной деятельности.",
            "ОПК-6.1. Понимает основные положения, концепции и современные методы обработки и хранения данных.",
            "ОПК-6.2. Осуществляет первичный сбор и анализ данных для организации информационных процессов.",
            "ОПК-6.3. Обладает практическим опытом применения современных информационных технологий для решения задач профессиональной деятельности.",
        ],
        "Задание 5. Выполнить сбор и обработку данных объявлений с нескольких площадок, провести исследование качества сопоставления объявлений и пользовательскую проверку времени поиска.",
        "Подготовлена выборка объявлений с трёх площадок, проведены исследование качества сопоставления тремя методами и пользовательская проверка времени поиска (подразделы 3.5.2 и 3.5.3, приложение В).",
    ),
]


def body_markdown() -> str:
    chunks = []
    for name in PARTS:
        s = (RS / name).read_text(encoding="utf-8")
        cut = min([s.find(x) for x in STOPS if s.find(x) > 0] or [len(s)])
        chunks.append(s[:cut].strip())
    return "\n\n".join(chunks) + "\n"


def set_run_tnr(run, size_pt=14, bold=False, italic=False):
    run.bold = bold
    run.italic = italic
    run.font.name = "Times New Roman"
    run.font.size = Pt(size_pt)
    rpr = run._r.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(attr), "Times New Roman")


def add_front_para(
    d: docx.Document,
    text: str,
    *,
    align=WD_ALIGN_PARAGRAPH.LEFT,
    size_pt: float = 14,
    line_spacing: float = 1.15,
    space_before: float = 0,
    space_after: float = 0,
    first_line_cm: float = 0,
    page_break_before: bool = False,
    keep_with_next: bool = False,
):
    p = d.add_paragraph(style="Normal")
    p.alignment = align
    pf = p.paragraph_format
    pf.left_indent = Cm(0)
    pf.first_line_indent = Cm(first_line_cm)
    pf.line_spacing = line_spacing
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.page_break_before = page_break_before
    pf.keep_with_next = keep_with_next
    if text:
        for i, part in enumerate(text.split("\n")):
            if i > 0:
                p.runs[-1].add_break()
            r = p.add_run(part)
            set_run_tnr(r, size_pt=size_pt, bold=False, italic=False)
    return p


def set_cell_width(cell, width_cm: float) -> None:
    cell.width = Cm(width_cm)
    tcPr = cell._tc.get_or_add_tcPr()
    tcW = tcPr.find(qn("w:tcW"))
    if tcW is None:
        tcW = OxmlElement("w:tcW")
        tcPr.append(tcW)
    tcW.set(qn("w:w"), str(int(round(width_cm * 567))))
    tcW.set(qn("w:type"), "dxa")


def set_table_widths(tbl, widths_cm: list[float]) -> None:
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is None:
        tblW = OxmlElement("w:tblW")
        tblPr.append(tblW)
    tblW.set(qn("w:w"), str(int(round(sum(widths_cm) * 567))))
    tblW.set(qn("w:type"), "dxa")
    tblGrid = tbl._tbl.tblGrid
    if tblGrid is not None:
        for gc in list(tblGrid):
            tblGrid.remove(gc)
        for w in widths_cm:
            gc = OxmlElement("w:gridCol")
            gc.set(qn("w:w"), str(int(round(w * 567))))
            tblGrid.append(gc)
    for row in tbl.rows:
        for cell, w in zip(row.cells, widths_cm):
            set_cell_width(cell, w)


def toc_display_title(raw_title: str) -> str:
    """Регистр структурных заголовков в содержании по Памятке СТО с. 9."""
    mapping = {
        "ВВЕДЕНИЕ": "Введение",
        "ЗАКЛЮЧЕНИЕ": "Заключение",
        "СПИСОК ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ": "Список использованных источников",
    }
    if raw_title in mapping:
        return mapping[raw_title]
    m = re.match(r"^ПРИЛОЖЕНИЕ ([А-ЯЁ])\. (.+)$", raw_title)
    if m:
        return f"Приложение {m.group(1)}. {m.group(2)}"
    return raw_title


def configure_styles(d: docx.Document) -> None:
    """Единые стили СТО (Normal строго 0 пт до/после; отступы только у заголовков и элементов)."""
    normal = d.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)
    normal.font.bold = False
    normal.font.italic = False
    npf = normal.paragraph_format
    npf.space_before = Pt(0)
    npf.space_after = Pt(0)
    npf.line_spacing = 1.5
    npf.first_line_indent = Cm(1.25)
    npf.left_indent = Cm(0)

    for sname, before, after, keep in (
        ("Heading 1", 0, 12, True),
        ("Heading 2", 12, 6, True),
        ("Heading 3", 12, 6, True),
        ("Structural", 0, 12, True),
        ("Table Caption", 12, 0, True),
        ("Figure Image", 12, 0, True),
        ("Figure Caption", 0, 12, False),
    ):
        if sname in [s.name for s in d.styles]:
            st = d.styles[sname]
            st.font.name = "Times New Roman"
            st.font.size = Pt(14)
            st.font.bold = False
            st.font.italic = False
            pf = st.paragraph_format
            pf.space_before = Pt(before)
            pf.space_after = Pt(after)
            pf.keep_with_next = keep


def front_document(entries: list[tuple[int, str, int]], assign_page: int) -> docx.Document:
    """Формирует фронт-часть в порядке Ш_4_7_25 (Титульник → Содержание → Задания по практике)
    на базе стилей, полей (30/10/20/20 мм) и колонтитулов reference-doc без его изменения."""
    d = docx.Document(str(TEMPLATE))
    configure_styles(d)
    body = d.element.body
    for el in list(body):
        if el.tag != qn("w:sectPr"):
            body.remove(el)
    # Удаляем неиспользуемые изображения из reference-doc
    for rid, rel in list(d.part.rels.items()):
        if rel.reltype.endswith("/image"):
            del d.part.rels[rid]

    # === СТРАНИЦА 1: ТИТУЛЬНЫЙ ЛИСТ (по Ш_4_7_25, очищено от опечаток, Ж/К и жёлтой заливки) ===
    add_front_para(
        d,
        "МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ\nРОССИЙСКОЙ ФЕДЕРАЦИИ",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=12,
        line_spacing=1.15,
    )
    add_front_para(
        d,
        "федеральное государственное автономное образовательное учреждение высшего образования\n"
        "«Самарский национальный исследовательский университет имени академика С.П. Королева»\n"
        "(Самарский университет)",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=12,
        line_spacing=1.15,
        space_before=4,
    )
    add_front_para(
        d,
        "Институт информатики и кибернетики",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=14,
        line_spacing=1.15,
        space_before=14,
    )
    add_front_para(
        d,
        "Кафедра программных систем",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=14,
        line_spacing=1.15,
        space_before=4,
    )

    add_front_para(
        d,
        "ОТЧЕТ ПО ПРАКТИКЕ",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=14,
        line_spacing=1.15,
        space_before=36,
        space_after=14,
    )

    add_front_para(d, "Вид практики: производственная", align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=14, line_spacing=1.15)
    add_front_para(d, "(учебная, производственная)", align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=10, line_spacing=1.0, space_after=6)

    add_front_para(d, "Тип практики: научно-исследовательская работа", align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=14, line_spacing=1.15)
    add_front_para(d, "(в соответствии с ОПОП ВО)", align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=10, line_spacing=1.0, space_after=6)

    add_front_para(d, "Сроки прохождения практики: с 01.10.2026 по 30.12.2026", align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=14, line_spacing=1.15)
    add_front_para(d, "(в соответствии с календарным учебным графиком)", align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=10, line_spacing=1.0, space_after=6)

    add_front_para(
        d,
        "по направлению подготовки 02.03.02\n«Фундаментальная информатика и информационные технологии»",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=14,
        line_spacing=1.15,
        space_before=4,
    )
    add_front_para(d, "(уровень бакалавриата)", align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=12, line_spacing=1.15, space_after=4)
    add_front_para(
        d,
        "направленность (профиль) «Информационные технологии»",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=14,
        line_spacing=1.15,
        space_after=36,
    )

    add_front_para(
        d,
        "Обучающийся группы № 6403-020302D _______________________ Е.А. Фокин",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        size_pt=14,
        line_spacing=1.15,
        space_after=14,
    )
    add_front_para(
        d,
        "Руководитель практики,\nдоцент каф. ПС, к.т.н., доцент _____________________ Д.А. Попова-Коварцева",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        size_pt=14,
        line_spacing=1.15,
        space_after=18,
    )
    add_front_para(d, "Дата сдачи 30.12.2026", align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=14, line_spacing=1.15, space_after=6)
    add_front_para(d, "Дата защиты 30.12.2026", align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=14, line_spacing=1.15, space_after=6)
    add_front_para(d, "Оценка ___________________", align=WD_ALIGN_PARAGRAPH.LEFT, size_pt=14, line_spacing=1.15, space_after=48)

    add_front_para(d, "Самара 2026", align=WD_ALIGN_PARAGRAPH.CENTER, size_pt=14, line_spacing=1.15)

    # === СТРАНИЦА 2+: СОДЕРЖАНИЕ (порядок Ш_4_7_25) ===
    toc_h = d.add_paragraph(style="Structural")
    r_toc = toc_h.add_run("СОДЕРЖАНИЕ")
    set_run_tnr(r_toc, size_pt=14)
    toc_h.paragraph_format.page_break_before = True

    p_asgn_toc = d.add_paragraph(style="toc 1")
    r_at = p_asgn_toc.add_run(f"{ASSIGNMENT_TOC_TITLE}\t{assign_page}")
    set_run_tnr(r_at, size_pt=14)

    for level, raw_title, page in entries:
        p = d.add_paragraph(style=f"toc {level}")
        r = p.add_run(f"{toc_display_title(raw_title)}\t{page}")
        set_run_tnr(r, size_pt=14)

    # === ЗАДАНИЯ ПО ПРАКТИКЕ (по Ш_4_7_25: приказ № 489-ПР, 5 компетенций, 15 индикаторов) ===
    add_front_para(
        d,
        "МИНИСТЕРСТВО НАУКИ И ВЫСШЕГО ОБРАЗОВАНИЯ\nРОССИЙСКОЙ ФЕДЕРАЦИИ",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=12,
        line_spacing=1.15,
        page_break_before=True,
    )
    add_front_para(
        d,
        "федеральное государственное автономное образовательное учреждение высшего образования\n"
        "«Самарский национальный исследовательский университет имени академика С.П. Королева»\n"
        "(Самарский университет)",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=12,
        line_spacing=1.15,
        space_before=4,
    )
    add_front_para(
        d,
        "Институт информатики и кибернетики",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=14,
        line_spacing=1.15,
        space_before=8,
    )
    add_front_para(
        d,
        "Кафедра программных систем",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=14,
        line_spacing=1.15,
        space_before=2,
        space_after=10,
    )
    add_front_para(
        d,
        "Задания по практике для выполнения определенных видов работ, связанных с будущей "
        "профессиональной деятельностью \n(сбор и анализ данных и материалов, проведение исследований)",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=14,
        line_spacing=1.15,
        space_after=10,
    )
    add_front_para(
        d,
        "Обучающемуся Фокину Евгению Андреевичу группы 6403-020302D",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        size_pt=14,
        line_spacing=1.15,
        space_after=4,
    )
    add_front_para(
        d,
        "Направлен на практику приказом по университету от 30.09.2026 г. № 489-ПР на кафедру программных систем",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        size_pt=14,
        line_spacing=1.15,
    )
    add_front_para(
        d,
        "(наименование профильной организации или структурного подразделения университета)",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=10,
        line_spacing=1.0,
        space_after=6,
    )
    add_front_para(
        d,
        "Тема: разработка системы сбора и анализа объявлений о недвижимости на основе данных из нескольких источников.",
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        size_pt=14,
        line_spacing=1.15,
        space_after=8,
    )

    tbl = d.add_table(rows=1 + len(ASSIGNMENT_ROWS), cols=3)
    tbl.style = d.styles["Table Grid"]
    table_borders(tbl)
    headers = [
        "Планируемые результаты освоения образовательной программы (компетенции/индикаторы)",
        "Выполнение определенных видов работ, связанных с будущей профессиональной деятельностью (сбор и анализ данных и материалов, проведение исследований)",
        "Результаты практики",
    ]
    for col_i, htxt in enumerate(headers):
        cell = tbl.rows[0].cells[col_i]
        p = cell.paragraphs[0]
        p.style = d.styles["Table Cell"]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.05
        r = p.add_run(htxt)
        set_run_tnr(r, size_pt=10)
    row_props(tbl.rows[0]._tr, header=True)

    for r_idx, (comp_lines, task_txt, res_txt) in enumerate(ASSIGNMENT_ROWS, start=1):
        row = tbl.rows[r_idx]
        row_props(row._tr, header=False)
        # Колонка 0: компетенция и все её индикаторы
        c0 = row.cells[0]
        for li, line in enumerate(comp_lines):
            p = c0.paragraphs[0] if li == 0 else c0.add_paragraph()
            p.style = d.styles["Table Cell"]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            r = p.add_run(line)
            set_run_tnr(r, size_pt=9.5)
        # Колонки 1 и 2: задание и результат
        for col_i, txt in ((1, task_txt), (2, res_txt)):
            c = row.cells[col_i]
            p = c.paragraphs[0]
            p.style = d.styles["Table Cell"]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(txt)
            set_run_tnr(r, size_pt=10)

    set_table_widths(tbl, [8.6, 4.4, 4.0])

    # Подписи под таблицей задания (с отступом после таблицы)
    add_front_para(
        d,
        "Дата выдачи задания 01.10.2026.",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        size_pt=14,
        line_spacing=1.15,
        space_before=12,
        space_after=4,
        keep_with_next=True,
    )
    add_front_para(
        d,
        "Срок представления на кафедру отчета о практике 30.12.2026.",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        size_pt=14,
        line_spacing=1.15,
        space_after=10,
        keep_with_next=True,
    )
    add_front_para(
        d,
        "Руководитель практики,\nдоцент каф. ПС, к.т.н., доцент _____________________ Д.А. Попова-Коварцева",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        size_pt=14,
        line_spacing=1.15,
        keep_with_next=True,
    )
    add_front_para(
        d,
        "(подпись)",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=10,
        line_spacing=1.0,
        space_after=10,
        keep_with_next=True,
    )
    add_front_para(
        d,
        "Задание принял к исполнению\nобучающийся группы № 6403-020302D _______________________ Е.А. Фокин",
        align=WD_ALIGN_PARAGRAPH.LEFT,
        size_pt=14,
        line_spacing=1.15,
        keep_with_next=True,
    )
    add_front_para(
        d,
        "(подпись)",
        align=WD_ALIGN_PARAGRAPH.CENTER,
        size_pt=10,
        line_spacing=1.0,
    )

    return d


def shrink_media(path: Path, max_width: int = 1800) -> None:
    """Уменьшает PNG шире max_width внутри DOCX (печать 16 см ≈ 285 dpi)."""
    import io
    import zipfile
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
                    buf = io.BytesIO()
                    im.save(buf, "PNG", optimize=True)
                    data = buf.getvalue()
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


def table_borders(tbl):
    tblPr = tbl._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), "000000")
        borders.append(b)
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    tblPr.append(borders)


def format_lists(d: docx.Document) -> None:
    """Памятка СТО, п. 10 (с. 4–5): все списки оформляются как обычные абзацы
    с абзацным отступом 1,25 см (без висячего отступа и таб-разрыва).
    2-й уровень многоуровневого списка: маркер «-» с отступом первой строки 1,75 см."""
    num_fmt_map: dict[tuple[str, str], str] = {}
    if d.part.numbering_part is not None:
        num_root = d.part.numbering_part.element
        abs_fmts: dict[str, dict[str, str]] = {}
        for abs_el in num_root.findall(qn("w:abstractNum")):
            aid = abs_el.get(qn("w:abstractNumId"))
            lvls = {}
            for lvl in abs_el.findall(qn("w:lvl")):
                ilvl = lvl.get(qn("w:ilvl"))
                fmt = lvl.find(qn("w:numFmt"))
                lvls[ilvl] = fmt.get(qn("w:val")) if fmt is not None else "bullet"
            abs_fmts[aid] = lvls
        for num_el in num_root.findall(qn("w:num")):
            nid = num_el.get(qn("w:numId"))
            aref = num_el.find(qn("w:abstractNumId"))
            if aref is not None:
                aid = aref.get(qn("w:val"))
                for ilvl, fmt in abs_fmts.get(aid, {}).items():
                    num_fmt_map[(nid, ilvl)] = fmt

    counters: dict[tuple[str, str], int] = {}
    for p in d.paragraphs:
        pPr = p._p.pPr
        if pPr is None:
            continue
        numPr = pPr.find(qn("w:numPr"))
        if numPr is None:
            continue
        ilvl_el = numPr.find(qn("w:ilvl"))
        numId_el = numPr.find(qn("w:numId"))
        ilvl = ilvl_el.get(qn("w:val")) if ilvl_el is not None else "0"
        numId = numId_el.get(qn("w:val")) if numId_el is not None else "0"
        fmt = num_fmt_map.get((numId, ilvl), "bullet")

        if fmt == "bullet":
            prefix = "-\u00a0" if int(ilvl) >= 1 else "–\u00a0"
        else:
            key = (numId, ilvl)
            counters[key] = counters.get(key, 0) + 1
            prefix = f"{counters[key]})\u00a0"

        # Убираем <w:numPr>, приводим абзац к обычному Normal с красной строкой 1,25 см (1,75 см для 2-го ур.)
        pPr.remove(numPr)
        set_style(p, "Normal")
        pf = p.paragraph_format
        pf.left_indent = Cm(0)
        pf.first_line_indent = Cm(1.75 if int(ilvl) >= 1 else 1.25)
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

        if p.runs:
            p.runs[0].text = prefix + p.runs[0].text
        else:
            r = p.add_run(prefix)
            set_run_tnr(r, size_pt=14)


def format_body(d: docx.Document) -> None:
    configure_styles(d)
    styles = {s.name for s in d.styles}
    for p in d.paragraphs:
        name, text = p.style.name, p.text.strip()
        if name.startswith("Heading"):
            level = int(name.split()[-1])
            if level == 1 and not re.match(r"\d+ ", text):
                upper = text.upper()
                if upper.startswith("ПРИЛОЖЕНИЕ"):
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
            for run in p.runs:
                run.bold = False
                run.italic = False
            continue
        if name in ("Body Text", "First Paragraph", "Compact"):
            set_style(p, "Normal")
        if re.match(r"^Расчёт объёма ", text) and len(text) < 60:
            p.paragraph_format.keep_with_next = True
        if re.match(r"(Таблица|Листинг) [\dА-Я]", text) and " – " in text[:20]:
            set_style(p, "Table Caption")
            p.paragraph_format.keep_with_next = True
        elif name in ("Image Caption",) or (
            re.match(r"Рисунок [\dА-Я.]+ – ", text) and not p._p.findall(".//" + qn("w:drawing"))
        ):
            set_style(p, "Figure Caption")
        elif p._p.findall(".//" + qn("w:drawing")):
            set_style(p, "Figure Image")
            p.paragraph_format.keep_with_next = True
        elif name == "Source Code":
            no_indent(p, WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.line_spacing = 1.0
            for run in p.runs:
                run.bold = False
                run.italic = False
                run.font.name = "Courier New"
                run.font.size = Pt(9)
                rpr = run._r.get_or_add_rPr()
                fonts = rpr.find(qn("w:rFonts"))
                if fonts is None:
                    fonts = OxmlElement("w:rFonts")
                    rpr.insert(0, fonts)
                for attr in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
                    fonts.set(qn(attr), "Courier New")
            continue

        # Убираем случайные Ж/К в обычных абзацах, подписях и заголовках (СТО п. 3)
        for run in p.runs:
            run.bold = False
            run.italic = False

    # Списки по СТО п. 10 (как обычные абзацы 1,25 см без висячего отступа)
    format_lists(d)

    # Список использованных источников остаётся выровненным по ширине (Normal, СТО п. 4 и с. 7)
    for t in d.tables:
        if len(t.columns) >= 6:
            for row in t.rows:
                for cell in row.cells:
                    for cp in cell.paragraphs:
                        for run in cp.runs:
                            run.font.size = Pt(10)
        t.style = d.styles["Table Grid"]
        table_borders(t)
        for row_idx, row in enumerate(t.rows):
            for cell in row.cells:
                for cp in cell.paragraphs:
                    if "Table Cell" in styles:
                        set_style(cp, "Table Cell")
                    else:
                        no_indent(cp, WD_ALIGN_PARAGRAPH.LEFT)
                    # Памятка СТО п. 4: текст в шапке таблицы – по ЦЕНТРУ
                    if row_idx == 0:
                        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in cp.runs:
                        run.bold = False
                        run.italic = False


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


def toc_headings(d: docx.Document):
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
    """Приводит styleId заголовков Pandoc к styleId reference-doc и удаляет несуществующие стили."""
    ids = {s.style_id for s in d.styles}
    hmap = {"Heading1": "1", "Heading2": "21", "Heading3": "31"}
    for el in list(d.element.body.iter(qn("w:pStyle"))):
        val = el.get(qn("w:val"))
        if val in hmap and hmap[val] in ids:
            el.set(qn("w:val"), hmap[val])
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
            assert not nxt.findall(".//" + qn("w:drawing")), (num, "рисунок")
            if style is not None and style.get(qn("w:val")) == "TableCaption":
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
    """Доводка вёрстки по layout.json (памятка СТО, п. 17: без пустот перед рисунками)."""
    caps = {}
    for p in d.paragraphs:
        m = re.match(r"Рисунок ([\dА-Я.]+) – ", p.text.strip())
        if m and p.style.name == "Figure Caption":
            img = p._p.getprevious()
            assert img is not None and img.findall(".//" + qn("w:drawing")), m.group(1)
            caps[m.group(1)] = (img, p._p)
    for num, spec in cfg.get("move", {}).items():
        if num not in caps:
            continue
        img, _ = caps[num]
        spec = [[spec, num]] if isinstance(spec, int) else [spec] if isinstance(spec[0], int) else spec
        for k, src in spec:
            move_after_caption(img, caps[src][1], k, num)
    a_ext = "{http://schemas.openxmlformats.org/drawingml/2006/main}ext"
    for num, s in cfg.get("scale", {}).items():
        if num not in caps:
            continue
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
    """Служебная сборка (MARK=1): невидимая метка @@N#j@@ в каждой строке таблицы."""
    for t in d.tables:
        num = table_number(t._tbl)
        if not num:
            continue
        for j, tr in enumerate(t._tbl.tr_lst):
            if j == 0:
                continue
            para = tr.tc_lst[0].findall(qn("w:p"))[-1]
            r = OxmlElement("w:r")
            rpr = OxmlElement("w:rPr")
            col = OxmlElement("w:color")
            col.set(qn("w:val"), "FFFFFF")
            sz = OxmlElement("w:sz")
            sz.set(qn("w:val"), "2")
            rpr.append(col)
            rpr.append(sz)
            r.append(rpr)
            tx = OxmlElement("w:t")
            tx.text = f"@@{num}#{j}@@"
            r.append(tx)
            para.append(r)


def row_props(tr, header=False):
    trpr = tr.get_or_add_trPr()
    for tag in ("w:cantSplit",) + (("w:tblHeader",) if header else ()):
        if trpr.find(qn(tag)) is None:
            trpr.append(OxmlElement(tag))


def split_tables(d: docx.Document, splits: dict, keep=()) -> None:
    """«Продолжение таблицы N» (пример №4, с. 44): таблица делится перед строками из splits[N]."""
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
            cap_p = docx.text.paragraph.Paragraph(cap, None)
            cap_p.paragraph_format.space_before = Pt(0)
            cap_p.paragraph_format.space_after = Pt(0)
            cap_p.paragraph_format.keep_with_next = True
            anchor.addnext(cap)
            cap.addnext(part)
            anchor = part


def add_table_after_spacers(d: docx.Document) -> None:
    """Добавляет отступ после каждой завершённой таблицы (строго после apply_layout и split_tables).

    Исключает случаи перед «Продолжение таблицы N», перед принудительным разрывом страницы
    (Heading 1 / Structural) и в конце документа, чтобы пустая строка не переносилась в верх страницы.
    """
    body = d.element.body
    tbls = [el for el in list(body) if el.tag == qn("w:tbl")]
    for tbl in tbls:
        nxt = tbl.getnext()
        while nxt is not None and nxt.tag in (qn("w:bookmarkStart"), qn("w:bookmarkEnd")):
            nxt = nxt.getnext()
        if nxt is None or nxt.tag == qn("w:sectPr"):
            continue
        if nxt.tag == qn("w:p"):
            txt = "".join(t.text or "" for t in nxt.iter(qn("w:t"))).strip()
            st_el = nxt.find(qn("w:pPr") + "/" + qn("w:pStyle"))
            st_val = st_el.get(qn("w:val")) if st_el is not None else ""
            # Не вставляем пустой абзац перед продолжением таблицы или новой главой/разделом
            if txt.startswith("Продолжение таблицы") or st_val in ("1", "Structural"):
                continue
            # Если сразу идёт следующая таблица / заголовок подраздела / рисунок, у них уже есть space_before=12pt
            if st_val in ("TableCaption", "21", "31", "FigureImage"):
                continue
        # Обычный текст сразу после таблицы: вставляем компактный пустой абзац-разделитель (~12 пт)
        sp_p = OxmlElement("w:p")
        pPr = OxmlElement("w:pPr")
        sp = OxmlElement("w:spacing")
        sp.set(qn("w:before"), "0")
        sp.set(qn("w:after"), "0")
        sp.set(qn("w:line"), "240")
        sp.set(qn("w:lineRule"), "auto")
        pPr.append(sp)
        rPr = OxmlElement("w:rPr")
        sz = OxmlElement("w:sz")
        sz.set(qn("w:val"), "20")  # 10 pt
        szCs = OxmlElement("w:szCs")
        szCs.set(qn("w:val"), "20")
        rPr.append(sz)
        rPr.append(szCs)
        pPr.append(rPr)
        sp_p.append(pPr)
        tbl.addnext(sp_p)


def main() -> None:
    OUT.mkdir(exist_ok=True)
    md = OUT / "body.md"
    md.write_text(body_markdown(), encoding="utf-8")
    raw = OUT / "body-raw.docx"
    subprocess.run(
        [
            "pandoc",
            str(md),
            "-f",
            "markdown+subscript",
            "--resource-path",
            str(RS),
            "--reference-doc",
            str(TEMPLATE),
            "--syntax-highlighting=none",
            "-o",
            str(raw),
        ],
        check=True,
    )
    body = docx.Document(str(raw))
    format_body(body)
    format_formulas(body)
    template_heading_ids(body)
    layout = HERE / "layout.json"
    cfg = json.loads(layout.read_text(encoding="utf-8")) if layout.exists() else {}
    apply_layout(body, cfg)
    if os.environ.get("MARK") == "1":
        mark_tables(body)
    split_tables(body, cfg.get("split", {}), cfg.get("keep", []))
    add_table_after_spacers(body)
    body.save(str(OUT / "body.docx"))

    pages_arg = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    pages = json.loads(pages_arg.read_text(encoding="utf-8")) if pages_arg and pages_arg.exists() else {}
    assign_page = pages.get(ASSIGNMENT_TOC_TITLE, 0)
    entries = [(lvl, t, pages.get(t, 0)) for lvl, t in toc_headings(body)]
    if os.environ.get("STRICT_TOC") == "1":
        zeros = [t for _, t, p in entries if not isinstance(p, int) or p <= 0]
        if not isinstance(assign_page, int) or assign_page <= 0:
            zeros.insert(0, ASSIGNMENT_TOC_TITLE)
        if zeros:
            raise SystemExit(f"Ошибка содержания: нулевые номера страниц для {len(zeros)} пунктов ({zeros[:5]})")
    (OUT / "headings.json").write_text(
        json.dumps(toc_headings(body), ensure_ascii=False, indent=1),
        encoding="utf-8",
    )
    out_docx = Path(os.environ.get("OUT_DOCX", str(OUT / "report.docx")))
    out_docx.parent.mkdir(parents=True, exist_ok=True)
    front = front_document(entries, assign_page)
    composer = Composer(front)
    composer.append(docx.Document(str(OUT / "body.docx")))
    composer.save(str(out_docx))
    shrink_media(out_docx)
    print("built", out_docx)


if __name__ == "__main__":
    main()
