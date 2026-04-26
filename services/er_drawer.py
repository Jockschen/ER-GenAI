import os
import re
import tempfile

os.environ.setdefault("MPLCONFIGDIR", os.path.join(tempfile.gettempdir(), "matplotlib"))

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
ENTITY_WIDTH = 1.86
ENTITY_HEIGHT = 0.7
ATTR_WIDTH = 1.82
ATTR_HEIGHT = 0.46
DIAMOND_WIDTH = 1.0
DIAMOND_HEIGHT = 0.44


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


def _entity_label(entity: dict) -> str:
    return _safe_label(entity["name"], entity.get("table_name", ""))


def _attribute_label(attribute: dict) -> str:
    key = attribute.get("key", "")
    base_label = _safe_label(attribute["name"], attribute.get("type", ""))
    return base_label if not key else f"{base_label} ({key})"


def _draw_entity(ax, x: float, y: float, entity: dict) -> None:
    rect = Rectangle(
        (x - ENTITY_WIDTH / 2, y - ENTITY_HEIGHT / 2),
        ENTITY_WIDTH,
        ENTITY_HEIGHT,
        linewidth=1.45,
        edgecolor="#111111",
        facecolor="#ffffff",
    )
    ax.add_patch(rect)
    _draw_text(ax, x, y, _entity_label(entity), size=11, weight="normal")


def _draw_attribute(ax, entity_x: float, entity_y: float, attr_x: float, attr_y: float, attribute: dict, side: str) -> None:
    ellipse = Ellipse(
        (attr_x, attr_y),
        width=ATTR_WIDTH,
        height=ATTR_HEIGHT,
        linewidth=1.15,
        edgecolor="#111111",
        facecolor="#ffffff",
    )
    ax.add_patch(ellipse)

    entity_anchor_x = entity_x - ENTITY_WIDTH / 2 if side == "left" else entity_x + ENTITY_WIDTH / 2
    attr_anchor_x = attr_x + ATTR_WIDTH / 2 if side == "left" else attr_x - ATTR_WIDTH / 2
    ax.plot([entity_anchor_x, attr_anchor_x], [entity_y, attr_y], color="#111111", linewidth=0.9)
    _draw_text(ax, attr_x, attr_y, _attribute_label(attribute), size=8)


def _draw_diamond(ax, x: float, y: float, label: str) -> None:
    polygon = Polygon(
        [(x, y + DIAMOND_HEIGHT), (x + DIAMOND_WIDTH / 2, y), (x, y - DIAMOND_HEIGHT), (x - DIAMOND_WIDTH / 2, y)],
        closed=True,
        linewidth=1.15,
        edgecolor="#111111",
        facecolor="#ffffff",
    )
    ax.add_patch(polygon)
    _draw_text(ax, x, y, label, size=8)


def _relation_label(relation: dict) -> str:
    return _safe_label(relation.get("relation_name", "关联"), "relation")


def _entity_order(entities: list[dict], relations: list[dict]) -> list[dict]:
    entity_by_name = {entity["name"]: entity for entity in entities}
    incoming_count = {entity["name"]: 0 for entity in entities}
    outgoing_count = {entity["name"]: 0 for entity in entities}

    for relation in relations:
        from_name = relation.get("from_entity")
        to_name = relation.get("to_entity")
        if from_name in outgoing_count:
            outgoing_count[from_name] += 1
        if to_name in incoming_count:
            incoming_count[to_name] += 1

    start_names = [name for name in entity_by_name if incoming_count[name] == 0]
    if not start_names and entities:
        start_names = [entities[0]["name"]]

    ordered_names: list[str] = []
    visited: set[str] = set()

    def visit(name: str) -> None:
        if name in visited or name not in entity_by_name:
            return
        visited.add(name)
        ordered_names.append(name)
        next_relations = [relation for relation in relations if relation.get("from_entity") == name]
        next_relations.sort(key=lambda item: item.get("to_entity", ""))
        for relation in next_relations:
            visit(relation.get("to_entity", ""))

    for name in start_names:
        visit(name)

    for entity in entities:
        visit(entity["name"])

    return [entity_by_name[name] for name in ordered_names]


def _draw_attributes(ax, entity: dict, x: float, y: float) -> None:
    attributes = entity.get("attributes", [])
    left_attrs = attributes[::2]
    right_attrs = attributes[1::2]
    attr_spacing = 0.58
    left_x = x - 3.0
    right_x = x + 3.0

    for attr_index, attribute in enumerate(left_attrs):
        offset = (attr_index - (len(left_attrs) - 1) / 2) * attr_spacing
        _draw_attribute(ax, x, y, left_x, y + offset, attribute, "left")

    for attr_index, attribute in enumerate(right_attrs):
        offset = (attr_index - (len(right_attrs) - 1) / 2) * attr_spacing
        _draw_attribute(ax, x, y, right_x, y + offset, attribute, "right")


def _draw_vertical_relation(
    ax,
    from_pos: tuple[float, float],
    to_pos: tuple[float, float],
    relation: dict,
    relation_offset: float,
) -> None:
    sx, sy = from_pos
    ex, ey = to_pos
    diamond_x = (sx + ex) / 2 + relation_offset
    diamond_y = (sy + ey) / 2

    _draw_diamond(ax, diamond_x, diamond_y, _relation_label(relation))

    upper_y = max(sy, ey)
    lower_y = min(sy, ey)
    upper_x = sx if sy > ey else ex
    lower_x = ex if sy > ey else sx

    upper_anchor_y = upper_y - ENTITY_HEIGHT / 2
    lower_anchor_y = lower_y + ENTITY_HEIGHT / 2

    ax.plot([upper_x, diamond_x], [upper_anchor_y, diamond_y + DIAMOND_HEIGHT], color="#111111", linewidth=1.05)
    ax.plot([diamond_x, lower_x], [diamond_y - DIAMOND_HEIGHT, lower_anchor_y], color="#111111", linewidth=1.05)

    from_cardinality = relation.get("cardinality_from", "")
    to_cardinality = relation.get("cardinality_to", "")
    label_box = {"facecolor": "#ffffff", "edgecolor": "none", "pad": 0.7}

    if sy > ey:
        from_label_y = upper_anchor_y - 0.22
        to_label_y = lower_anchor_y + 0.22
    else:
        from_label_y = lower_anchor_y + 0.22
        to_label_y = upper_anchor_y - 0.22

    ax.text(sx + 0.17, from_label_y, from_cardinality, fontsize=9, ha="center", va="center", bbox=label_box)
    ax.text(ex + 0.17, to_label_y, to_cardinality, fontsize=9, ha="center", va="center", bbox=label_box)


def render_er_diagram(er_data: dict, save_path: str) -> str:
    """Render a vertical Chen-style ER diagram and save it as PNG."""

    global _HAS_CJK_FONT
    _HAS_CJK_FONT = _setup_chinese_font()
    entities = er_data.get("entities", [])
    relations = er_data.get("relations", [])
    if not entities:
        raise ValueError("没有可绘制的实体。")

    ordered_entities = _entity_order(entities, relations)
    entity_count = len(ordered_entities)
    vertical_gap = 2.95
    top_margin = 1.25
    bottom_margin = 1.25
    height = max(7, top_margin + bottom_margin + (entity_count - 1) * vertical_gap)
    width = 8.8

    fig, ax = plt.subplots(figsize=(width, height))
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")

    center_x = width / 2
    positions: dict[str, tuple[float, float]] = {}
    for index, entity in enumerate(ordered_entities):
        y = height - top_margin - index * vertical_gap
        positions[entity["name"]] = (center_x, y)
        _draw_entity(ax, center_x, y, entity)
        _draw_attributes(ax, entity, center_x, y)

    relation_pair_count: dict[tuple[str, str], int] = {}
    for relation in relations:
        from_name = relation.get("from_entity")
        to_name = relation.get("to_entity")
        from_pos = positions.get(from_name)
        to_pos = positions.get(to_name)
        if not from_pos or not to_pos:
            continue

        pair_key = tuple(sorted((from_name, to_name)))
        pair_index = relation_pair_count.get(pair_key, 0)
        relation_pair_count[pair_key] = pair_index + 1
        offset = (pair_index - 0.5) * 0.9 if pair_index else 0
        _draw_vertical_relation(ax, from_pos, to_pos, relation, offset)

    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    fig.savefig(save_path, dpi=300, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    return save_path
