#!/usr/bin/env python3
"""Генератор логической (рис. 31) и физической (рис. 51) моделей БД в нотации IDEF1X.

Выводит SVG в thesis/nir/diagrams/staruml/svg/ и PNG (3x, белый фон) в thesis/nir/diagrams/.
"""
from __future__ import annotations

import html
import subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SVG_DIR = ROOT / "staruml" / "svg"


@dataclass
class Entity:
    id: str
    title: str
    x: int
    y: int
    w: int
    pk: list[tuple[str, str]]      # (name, type_or_empty)
    attrs: list[tuple[str, str]]   # (name, type_or_empty)

    @property
    def row_h(self) -> int:
        return 21

    @property
    def pk_h(self) -> int:
        return len(self.pk) * self.row_h + 14

    @property
    def attr_h(self) -> int:
        return len(self.attrs) * self.row_h + 14

    @property
    def h(self) -> int:
        return self.pk_h + self.attr_h

    def anchor(self, side: str, offset: float = 0.5) -> tuple[float, float]:
        if side == "top":
            return (self.x + self.w * offset, self.y)
        if side == "bottom":
            return (self.x + self.w * offset, self.y + self.h)
        if side == "left":
            return (self.x, self.y + self.h * offset)
        if side == "right":
            return (self.x + self.w, self.y + self.h * offset)
        raise ValueError(side)


def render_idef1x(
    entities: list[Entity],
    relations: list[dict],
    width: int,
    height: int,
    show_types: bool = False,
) -> str:
    ent_map = {e.id: e for e in entities}
    lines: list[str] = [
        f'<svg version="1.1" xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        f'  <rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff"/>',
        '  <defs>',
        '    <style>',
        '      .etitle { font-family: Arial, Helvetica, sans-serif; font-size: 13.5px; font-weight: 700; fill: #111111; }',
        '      .attr { font-family: Arial, Helvetica, sans-serif; font-size: 12px; fill: #111111; }',
        '      .dtype { font-family: Arial, Helvetica, sans-serif; font-size: 11.5px; fill: #333333; }',
        '      .rlabel { font-family: Arial, Helvetica, sans-serif; font-size: 11.5px; fill: #222222; }',
        '      .card { font-family: Arial, Helvetica, sans-serif; font-size: 12px; font-weight: 700; fill: #111111; }',
        '    </style>',
        '  </defs>',
    ]

    # 1. Non-identifying dashed relationship lines (underneath boxes' borders cleanly)
    for rel in relations:
        pts: list[tuple[float, float]] = rel["points"]
        path_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        lines.append(
            f'  <path d="{path_d}" fill="none" stroke="#111111" stroke-width="1.35" stroke-dasharray="6,4"/>'
        )
        # Solid dot at the child (last) point, shifted slightly outward from box edge
        cx, cy = pts[-1]
        px, py = pts[-2]
        dx = cx - px
        dy = cy - py
        r = 4.5
        if abs(dx) >= abs(dy):
            dot_x = cx - r if dx > 0 else cx + r
            dot_y = cy
        else:
            dot_x = cx
            dot_y = cy - r if dy > 0 else cy + r
        lines.append(f'  <circle cx="{dot_x:.1f}" cy="{dot_y:.1f}" r="{r}" fill="#111111"/>')

        if rel.get("card"):
            lx, ly = rel["card_pos"]
            lines.append(f'  <text class="card" x="{lx:.1f}" y="{ly:.1f}">{html.escape(rel["card"])}</text>')

        if rel.get("label"):
            tx, ty = rel["label_pos"]
            anchor = rel.get("label_anchor", "middle")
            lines.append(
                f'  <text class="rlabel" x="{tx:.1f}" y="{ty:.1f}" text-anchor="{anchor}">{html.escape(rel["label"])}</text>'
            )

    # 2. Entities (independent sharp rectangles, title left-aligned above top edge per ERwin/IDEF1X)
    for e in entities:
        lines.append(
            f'  <text class="etitle" x="{e.x + 2:.1f}" y="{e.y - 8:.1f}" text-anchor="start">{html.escape(e.title)}</text>'
        )
        # PK compartment subtle tint
        lines.append(
            f'  <rect x="{e.x}" y="{e.y}" width="{e.w}" height="{e.pk_h}" fill="#f5f6f8" stroke="none"/>'
        )
        # Non-key compartment white fill
        lines.append(
            f'  <rect x="{e.x}" y="{e.y + e.pk_h}" width="{e.w}" height="{e.attr_h}" fill="#ffffff" stroke="none"/>'
        )
        # Outer sharp rectangle
        lines.append(
            f'  <rect x="{e.x}" y="{e.y}" width="{e.w}" height="{e.h}" fill="none" stroke="#111111" stroke-width="1.5"/>'
        )
        # Horizontal PK / non-key divider
        div_y = e.y + e.pk_h
        lines.append(
            f'  <line x1="{e.x}" y1="{div_y}" x2="{e.x + e.w}" y2="{div_y}" stroke="#111111" stroke-width="1.2"/>'
        )

        # PK attributes
        for idx, (name, dtype) in enumerate(e.pk):
            ty = e.y + 19 + idx * e.row_h
            lines.append(
                f'  <text class="attr" x="{e.x + 10}" y="{ty}">{html.escape(name)}</text>'
            )
            if show_types and dtype:
                lines.append(
                    f'  <text class="dtype" x="{e.x + e.w - 10}" y="{ty}" text-anchor="end">{html.escape(dtype)}</text>'
                )

        # Non-key attributes
        for idx, (name, dtype) in enumerate(e.attrs):
            ty = div_y + 19 + idx * e.row_h
            lines.append(
                f'  <text class="attr" x="{e.x + 10}" y="{ty}">{html.escape(name)}</text>'
            )
            if show_types and dtype:
                lines.append(
                    f'  <text class="dtype" x="{e.x + e.w - 10}" y="{ty}" text-anchor="end">{html.escape(dtype)}</text>'
                )

    lines.append("</svg>")
    return "\n".join(lines) + "\n"


def build_logical() -> tuple[str, Path, Path]:
    reg = Entity(
        "reg", "Регион", 24, 42, 200,
        pk=[("Ид региона", "")],
        attrs=[("Название (AK1)", "")],
    )
    pt = Entity(
        "pt", "Вид жилья", 716, 42, 200,
        pk=[("Ид вида жилья", "")],
        attrs=[("Название (AK1)", "")],
    )
    prop = Entity(
        "prop", "Объект недвижимости", 335, 76, 270,
        pk=[("Ид объекта", "")],
        attrs=[
            ("Ид региона (FK)", ""),
            ("Ид вида жилья (FK)", ""),
            ("Адрес", ""),
            ("Широта", ""),
            ("Долгота", ""),
            ("Площадь", ""),
            ("Число комнат", ""),
            ("Этаж", ""),
            ("Этажность", ""),
            ("Площадь участка", ""),
        ],
    )
    ad = Entity(
        "ad", "Объявление", 320, 420, 300,
        pk=[("Ид объявления", "")],
        attrs=[
            ("Ид объекта (FK)", ""),
            ("Код источника (FK) (AK1)", ""),
            ("Идентификатор на площадке (AK1)", ""),
            ("Адрес публикации", ""),
            ("Вид сделки", ""),
            ("Сегмент рынка", ""),
            ("Описание", ""),
            ("Признак активности", ""),
            ("Время наблюдения", ""),
            ("Фотографии", ""),
            ("Время наблюдения фотографий", ""),
        ],
    )
    src = Entity(
        "src", "Источник", 24, 498, 200,
        pk=[("Код источника", "")],
        attrs=[("Признак включения", "")],
    )
    ph = Entity(
        "ph", "Наблюдение цены", 716, 474, 200,
        pk=[("Ид наблюдения", "")],
        attrs=[
            ("Ид объявления (FK) (AK1)", ""),
            ("Время наблюдения (AK1)", ""),
            ("Цена", ""),
            ("Вид цены", ""),
        ],
    )

    entities = [reg, pt, prop, ad, src, ph]

    # Clean orthogonal non-identifying relationships
    r1_start = reg.anchor("bottom", 0.5)
    r1_end = (prop.x, prop.y + 72)
    r2_start = pt.anchor("bottom", 0.5)
    r2_end = (prop.x + prop.w, prop.y + 72)
    rel3_x = ad.x + 205
    r3_start = (rel3_x, prop.y + prop.h)
    r3_end = (rel3_x, ad.y)
    r4_start = src.anchor("right", 0.5)
    r4_end = (ad.x, r4_start[1])
    r5_start = (ad.x + ad.w, ph.y + ph.h * 0.5)
    r5_end = ph.anchor("left", 0.5)

    relations = [
        {
            "points": [r1_start, (r1_start[0], r1_end[1]), r1_end],
            "label": "содержит",
            "label_pos": ((r1_start[0] + r1_end[0]) / 2 - 4, r1_end[1] - 8),
        },
        {
            "points": [r2_start, (r2_start[0], r2_end[1]), r2_end],
            "label": "классифицирует",
            "label_pos": ((r2_start[0] + r2_end[0]) / 2 + 4, r2_end[1] - 8),
        },
        {
            "points": [r3_start, r3_end],
            "card": "P",
            "card_pos": (r3_end[0] + 10, r3_end[1] - 10),
            "label": "описывается",
            "label_pos": (r3_start[0] + 10, (r3_start[1] + r3_end[1]) / 2 - 6),
            "label_anchor": "start",
        },
        {
            "points": [r4_start, r4_end],
            "label": "публикует",
            "label_pos": ((r4_start[0] + r4_end[0]) / 2 - 3, r4_start[1] - 9),
        },
        {
            "points": [r5_start, r5_end],
            "label": "фиксирует",
            "label_pos": ((r5_start[0] + r5_end[0]) / 2 - 3, r5_start[1] - 9),
        },
    ]

    svg = render_idef1x(entities, relations, width=940, height=726, show_types=False)
    return svg, SVG_DIR / "umlE8_logical_model.svg", ROOT / "umlE8_logical_model.png"


def build_physical() -> tuple[str, Path, Path]:
    reg = Entity(
        "reg", "regions", 24, 42, 210,
        pk=[("id", "bigint")],
        attrs=[("name (AK1)", "text")],
    )
    pt = Entity(
        "pt", "property_types", 736, 42, 210,
        pk=[("id", "bigint")],
        attrs=[("name (AK1)", "text")],
    )
    prop = Entity(
        "prop", "properties", 333, 76, 304,
        pk=[("id", "bigint")],
        attrs=[
            ("region_id (FK)", "bigint"),
            ("property_type_id (FK)", "bigint"),
            ("address", "text"),
            ("latitude", "numeric(10,7)"),
            ("longitude", "numeric(10,7)"),
            ("area_m2", "numeric(12,2)"),
            ("rooms", "smallint"),
            ("floor", "smallint"),
            ("floors_total", "smallint"),
            ("land_area_m2", "numeric(14,2)"),
        ],
    )
    ad = Entity(
        "ad", "ads", 320, 420, 330,
        pk=[("id", "bigint")],
        attrs=[
            ("property_id (FK)", "bigint"),
            ("source_code (FK) (AK1)", "text"),
            ("external_id (AK1)", "text"),
            ("url", "text"),
            ("deal_type", "text"),
            ("market_segment", "text"),
            ("description", "text"),
            ("is_active", "boolean"),
            ("observed_at", "timestamptz"),
            ("photos", "jsonb"),
            ("photos_observed_at", "timestamptz"),
        ],
    )
    src = Entity(
        "src", "sources", 24, 498, 210,
        pk=[("code", "text")],
        attrs=[("enabled", "boolean")],
    )
    ph = Entity(
        "ph", "price_history", 736, 474, 210,
        pk=[("id", "bigint")],
        attrs=[
            ("ad_id (FK) (AK1)", "bigint"),
            ("observed_at (AK1)", "timestamptz"),
            ("price_rub", "numeric(16,2)"),
            ("price_kind", "text"),
        ],
    )

    entities = [reg, pt, prop, ad, src, ph]

    r1_start = reg.anchor("bottom", 0.5)
    r1_end = (prop.x, prop.y + 72)
    r2_start = pt.anchor("bottom", 0.5)
    r2_end = (prop.x + prop.w, prop.y + 72)
    rel3_x = ad.x + 215
    r3_start = (rel3_x, prop.y + prop.h)
    r3_end = (rel3_x, ad.y)
    r4_start = src.anchor("right", 0.5)
    r4_end = (ad.x, r4_start[1])
    r5_start = (ad.x + ad.w, ph.y + ph.h * 0.5)
    r5_end = ph.anchor("left", 0.5)

    relations = [
        {
            "points": [r1_start, (r1_start[0], r1_end[1]), r1_end],
            "label": "содержит",
            "label_pos": ((r1_start[0] + r1_end[0]) / 2 - 4, r1_end[1] - 8),
        },
        {
            "points": [r2_start, (r2_start[0], r2_end[1]), r2_end],
            "label": "классифицирует",
            "label_pos": ((r2_start[0] + r2_end[0]) / 2 + 4, r2_end[1] - 8),
        },
        {
            "points": [r3_start, r3_end],
            "card": "P",
            "card_pos": (r3_end[0] + 10, r3_end[1] - 10),
            "label": "описывается",
            "label_pos": (r3_start[0] + 10, (r3_start[1] + r3_end[1]) / 2 - 6),
            "label_anchor": "start",
        },
        {
            "points": [r4_start, r4_end],
            "label": "публикует",
            "label_pos": ((r4_start[0] + r4_end[0]) / 2 - 3, r4_start[1] - 9),
        },
        {
            "points": [r5_start, r5_end],
            "label": "фиксирует",
            "label_pos": ((r5_start[0] + r5_end[0]) / 2 - 3, r5_start[1] - 9),
        },
    ]

    svg = render_idef1x(entities, relations, width=970, height=726, show_types=True)
    return svg, SVG_DIR / "umlE12_physical_model.svg", ROOT / "umlE12_physical_model.png"


def main() -> None:
    for fn in (build_logical, build_physical):
        svg, svg_path, png_path = fn()
        svg_path.write_text(svg, encoding="utf-8")
        subprocess.run(
            ["rsvg-convert", "-z", "3", "-b", "white", str(svg_path), "-o", str(png_path)],
            check=True,
        )
        print(f"Generated {svg_path.name} -> {png_path.name}")


if __name__ == "__main__":
    main()
