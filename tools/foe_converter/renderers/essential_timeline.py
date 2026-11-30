from __future__ import annotations

import hashlib
import html
import json
import re
from dataclasses import dataclass

from markdown_it import MarkdownIt

from ..model import Node

_HEADING = re.compile(r"^\s*#{1,6}\s+(.+?)\s*$")
_MD = MarkdownIt("commonmark", {"html": False, "linkify": True})


@dataclass(frozen=True, slots=True)
class TimelineStep:
    label: str
    title: str
    rich_content: str
    plain_content: str
    icon: str


def _step_data(node: Node, index: int) -> TimelineStep:
    lines: list[str] = []
    for child in node.children:
        if child.kind == "markdown":
            lines.extend(child.lines)
    while lines and not lines[0].strip():
        lines.pop(0)
    title = f"Step {index}"
    if lines:
        match = _HEADING.match(lines[0])
        if match:
            title = match.group(1).strip()
            lines = lines[1:]
    source = "\n".join(lines).strip()
    rich = _MD.render(source).strip() if source else "<p></p>"
    plain = re.sub(r"\s+", " ", _MD.renderInline(source)).strip()
    icons = (
        "far fa-calendar",
        "fas fa-route",
        "fas fa-note-sticky",
        "far fa-address-book",
        "fas fa-check",
    )
    return TimelineStep(node.argument.strip(), title, rich, plain, icons[(index - 1) % len(icons)])


def _block_id(steps: list[TimelineStep]) -> str:
    seed = "|".join(f"{s.label}:{s.title}:{s.plain_content}" for s in steps)
    return "eb-timeline-" + hashlib.sha1(seed.encode("utf-8")).hexdigest()[:5]


def _block_meta(block_id: str) -> dict[str, str]:
    base = f".eb-timeline-wrapper.{block_id}"
    desktop = (
        f"{base}{{transition:background 0.5s,border 0.5s,border-radius 0.5s,box-shadow 0.5s}}"
        f"{base} .eb-timeline-item{{margin-bottom:30px}}"
        f"{base}.left-layout .eb-timeline-item .eb-timeline-item-content{{margin-left:50px;flex:0 0 calc(75% - 50px)}}"
        f"{base} .eb-timeline-item-content .eb-timeline-content{{background-color:rgba(248,248,248,1);padding:30px;border-width:1px;border-color:rgba(232,232,232,1);border-style:solid;border-radius:8px;text-align:left}}"
        f"{base} .eb-timeline-title{{font-size:24px;font-weight:600;margin:0 0 10px;color:var(--eb-global-heading-color)}}"
        f"{base} .eb-timeline-excerpt{{font-size:16px;margin:0 0 10px;color:var(--eb-global-text-color)}}"
        f"{base}::before{{background-color:#cf2e2e;width:1px}}"
        f"{base}.eb-timeline-line-style-three::before{{border-color:#cf2e2e;border-width:1px}}"
        f"{base} .eb-timeline-progress-fill{{background-color:#00d084}}"
        f"{base} .eb-timeline-dot{{width:20px;height:20px;background-color:#fff;border:1px solid #000;border-radius:50px}}"
        f"{base} .eb-timeline-dot .eb-timeline-dot-inner .eb-timeline-dot-icon{{font-size:14px;color:#000;border:1px solid #000;border-radius:50px}}"
        f"{base}.left-layout .eb-timeline-item .eb-timeline-date-section{{padding-right:40px;flex:0 0 calc(25% - 40px)}}"
        f"{base} .eb-timeline-item .eb-timeline-date-section .eb-timeline-date{{font-size:16px;font-weight:500;margin-bottom:10px;color:#000}}"
    )
    tab = (
        f"{base} .eb-timeline-item{{margin-bottom:40px}}"
        f"{base}.left-layout .eb-timeline-item .eb-timeline-item-content{{margin-left:60px;flex:0 0 calc(75% - 60px)}}"
    )
    mobile = (
        f"{base} .eb-timeline-item{{margin-bottom:40px}}"
        f"{base}.left-layout .eb-timeline-item .eb-timeline-item-content{{margin-left:70px;width:calc(100% - 70px)}}"
        f"{base} .eb-timeline-item >.eb-timeline-date-section{{display:none}}"
        f"{base} .eb-timeline-item-content .eb-timeline-date-section{{display:flex;min-height:auto;margin-bottom:20px}}"
    )
    return {"desktop": desktop, "tab": tab, "mobile": mobile}


def _timeline_item(step: TimelineStep, index: int) -> str:
    label = html.escape(step.label)
    title = html.escape(step.title)
    icon = html.escape(step.icon)
    return (
        f'<div class="eb-timeline-item" data-index="{index}">'
        f'<div class="eb-timeline-date-section"><div class="eb-timeline-date">{label}</div></div>'
        '<div class="eb-timeline-dot"><div class="eb-timeline-dot-inner">'
        f'<span class="eb-timeline-dot-icon">{index + 1}</span>'
        '<i icon="fas fa-check" class="fas fa-check eb-timeline-dot-icon eb-timeline-complete-icon"></i>'
        '</div></div>'
        '<div class="eb-timeline-item-content"><div class="eb-timeline-content">'
        f'<div class="eb-timeline-date-section"><div class="eb-timeline-date">{label}</div></div>'
        f'<div class="eb-timeline-icon"><i icon="{icon}" class="{icon} "></i></div>'
        f'<h2 class="eb-timeline-title">{title}</h2>'
        f'<div class="eb-timeline-excerpt">{step.rich_content}</div>'
        '</div></div></div>'
    )


def render_essential_timeline(node: Node) -> str:
    steps = [_step_data(child, i) for i, child in enumerate((c for c in node.children if c.kind == "step"), 1)]
    if len(steps) < 2:
        raise ValueError("A progression requires at least two steps")
    block_id = _block_id(steps)
    timelines = []
    for step in steps:
        timelines.append({
            "itemMediaType": "icon",
            "icon": step.icon,
            "title": step.title,
            "content": step.plain_content,
            "richContent": step.rich_content,
            "iconColor": "",
            "showReadMore": False,
            "readmoreText": "",
            "link": "",
            "linkOpenNewTab": "false",
            "iconBackgroundColor": "",
            "date": step.label,
            "subheading": "",
            "timelineImage": "",
            "timelineImageId": None,
            "timelineImageAlt": "",
            "timelineImageTitle": "",
        })
    attrs = {
        "blockId": block_id,
        "blockMeta": _block_meta(block_id),
        "timelines": timelines,
        "timelineLineStyle": "three",
        "columnBackgroundColor": "rgba(248,248,248,1)",
        "itemIconColor": "rgba(0,0,0,1)",
        "connectorColor": "#cf2e2e",
        "timelineIconColor": "#000000",
        "timelineIconBgColor": "",
        "enableLabels": False,
        "timelineLabels": [],
        "progressLineColor": "#00d084",
        "timelineIconCompleteColor": "#000000",
        "timelineCompleteIcon": "fas fa-check",
        "bulletColor": "#fff",
        "bulletCompleteColor": "#fff",
        "bulletCompleteBorderColor": "",
        "TABcardGapRange": 40,
        "MOBcardGapRange": 40,
        "titleFontSource": "custom",
        "contentFontSource": "custom",
        "metaFontSource": "custom",
        "labelFontSource": "custom",
        "columnPaddingisLinked": True,
        "columnPaddingTop": "30",
        "columnPaddingRight": "30",
        "columnPaddingBottom": "30",
        "columnPaddingLeft": "30",
        "columnBorderShadowborderColor": "rgba(232,232,232,1)",
        "columnBorderShadowborderStyle": "solid",
        "columnBorderShadowRds_Top": "8",
        "columnBorderShadowRds_Right": "8",
        "columnBorderShadowRds_Bottom": "8",
        "columnBorderShadowRds_Left": "8",
        "bulletBorderShadowborderColor": "#000000",
        "iconSizeRange": 14,
        "bulletSizeRange": 20,
        "lineCardGapRange": 50,
        "TABlineCardGapRange": 60,
        "MOBlineCardGapRange": 70,
        "itemIconPaddingLeft": "20",
        "metadata": {
            "categories": ["essential-blocks", "essential-blocks-timeline"],
            "patternName": "essential-blocks/timeline-preset-3",
            "name": "Timeline - Preset 3",
        },
        "commonStyles": {
            "desktop": f".eb-parent-{block_id}{{display:block}}.root-{block_id}{{position:relative}}",
            "tab": f".eb-parent-{block_id}{{display:block}}",
            "mobile": f".eb-parent-{block_id}{{display:block}}",
        },
    }
    attrs_json = json.dumps(attrs, ensure_ascii=False, separators=(",", ":"))
    items = "".join(_timeline_item(step, i) for i, step in enumerate(steps))
    body = (
        f'<div class="wp-block-essential-blocks-timeline root-{block_id}">'
        f'<div class="eb-parent-wrapper eb-parent-{block_id} ">'
        f'<div class="eb-timeline-wrapper {block_id} left-layout layout-preset-1 eb-timeline-line-style-three " '
        f'data-id="{block_id}" data-connector-color="#cf2e2e" data-progress-color="#00d084" data-connector-width="1">'
        '<div class="eb-timeline-progress-line"><div class="eb-timeline-progress-fill"></div></div><div></div>'
        f'{items}</div></div></div>'
    )
    return f'<!-- wp:essential-blocks/timeline {attrs_json} -->\n{body}\n<!-- /wp:essential-blocks/timeline -->'
