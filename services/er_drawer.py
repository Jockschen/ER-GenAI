import math
import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Ellipse, Polygon, Rectangle


CJK_FONT_CANDIDATES = [
    "SimHei",
    "Microsoft YaHei",
    "Noto Sans CJK SC",
    "Noto Sans CJK JP",
    "Source Han Sans SC",
    "WenQuanYi Micro Hei",
    "Arial Unicode MS",
]
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
_HAS_CJK_FONT = False


def _setup_chinese_font() -> bool:
    available_fonts = {font.name for font in font_manager.fontManager.ttflist}
    selected_fonts = [font for font in CJK_FONT_CANDIDATES if font in available_fonts]
    has_cjk_font = bool(selected_fonts)
    plt.rcParams["font.sans-serif"] = selected_fonts + ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    return has_cjk_font


def _contains_cjk(text: str) -> bool:
    return bool(CJK_RE.search(text or ""))


def _safe_label(label: str, fallback: str) -> str:
    if _HAS_CJK_FONT or not _contains_cjk(label):
        return label
    return fallback or label


def _draw_text(ax, x: float, y: float, text: str, size: int = 9, weight: str = "normal") -> None:
    ax.text(x, y, text, ha="center", va="center", fontsize=size, fontweight=weight, wrap=True)


def _draw_entity(ax, x: float, y: float, entity: dict) -> None:
    rect = Rectangle((x - 1.1, y - 0.35), 2.2, 0.7, linewidth=1.8, edgecolor="#1f4e79", facecolor="#d9edf7")
    ax.add_patch(rect)
    label = _safe_label(entity["name"], entity.get("table_name", ""))
    _draw_text(ax, x, y, label, size=11, weight="bold")


def _draw_attribute(ax, entity_x: float, entity_y: float, attr_x: float, attr_y: float, attribute: dict) -> None:
    key = attribute.get("key", "")
    base_label = _safe_label(attribute["name"], attribute.get("type", ""))
    label = base_label if not key else f"{base_label} ({key})"
    ellipse = Ellipse((attr_x, attr_y), width=2.1, height=0.55, linewidth=1.2, edgecolor="#666", facecolor="#fff7d6")
    ax.add_patch(ellipse)
    ax.plot([entity_x, attr_x], [entity_y, attr_y], color="#888", linewidth=0.9)
    _draw_text(ax, attr_x, attr_y, label, size=8)


def _draw_relation(ax, start: tuple[float, float], end: tuple[float, float], relation: dict) -> None:
    sx, sy = start
    ex, ey = end
    mx = (sx + ex) / 2
    my = (sy + ey) / 2
    diamond_w = 1.2
    diamond_h = 0.55
    polygon = Polygon(
        [(mx, my + diamond_h), (mx + diamond_w, my), (mx, my - diamond_h), (mx - diamond_w, my)],
        closed=True,
        linewidth=1.4,
        edgecolor="#7b3f00",
        facecolor="#f8d7a8",
    )
    ax.add_patch(polygon)
    ax.plot([sx, mx - diamond_w], [sy, my], color="#555", linewidth=1.2)
    ax.plot([mx + diamond_w, ex], [my, ey], color="#555", linewidth=1.2)
    relation_label = _safe_label(relation.get("relation_name", "关联"), "relation")
    _draw_text(ax, mx, my, relation_label, size=8)
    ax.text((sx + mx) / 2, sy + 0.18, relation["cardinality_from"], fontsize=9, ha="center", va="bottom")
    ax.text((ex + mx) / 2, ey + 0.18, relation["cardinality_to"], fontsize=9, ha="center", va="bottom")


def render_er_diagram(er_data: dict, save_path: str) -> str:
    """Render ER JSON with a fixed Matplotlib template and save it as PNG."""

    global _HAS_CJK_FONT
    _HAS_CJK_FONT = _setup_chinese_font()
    entities = er_data.get("entities", [])
    relations = er_data.get("relations", [])
    if not entities:
        raise ValueError("没有可绘制的实体。")

    entity_count = len(entities)
    height = max(6, entity_count * 3.2)
    width = 12
    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")

    center_x = width / 2
    top_margin = 1.2
    vertical_gap = (height - 2 * top_margin) / max(entity_count - 1, 1)
    positions: dict[str, tuple[float, float]] = {}

    for index, entity in enumerate(entities):
        y = height - top_margin - index * vertical_gap
        positions[entity["name"]] = (center_x, y)
        _draw_entity(ax, center_x, y, entity)

        attributes = entity.get("attributes", [])
        left_attrs = attributes[::2]
        right_attrs = attributes[1::2]
        attr_spacing = 0.72

        for attr_index, attribute in enumerate(left_attrs):
            offset = (attr_index - (len(left_attrs) - 1) / 2) * attr_spacing
            _draw_attribute(ax, center_x - 1.1, y, center_x - 4.0, y + offset, attribute)

        for attr_index, attribute in enumerate(right_attrs):
            offset = (attr_index - (len(right_attrs) - 1) / 2) * attr_spacing
            _draw_attribute(ax, center_x + 1.1, y, center_x + 4.0, y + offset, attribute)

    for relation_index, relation in enumerate(relations):
        from_pos = positions.get(relation["from_entity"])
        to_pos = positions.get(relation["to_entity"])
        if not from_pos or not to_pos:
            continue
        if math.isclose(from_pos[1], to_pos[1]):
            continue
        _draw_relation(ax, from_pos, to_pos, relation)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    fig.savefig(save_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return save_path
