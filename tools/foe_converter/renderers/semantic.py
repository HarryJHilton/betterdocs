from __future__ import annotations

from html import escape
import re

from ..model import Node
from ..media import MediaResolver
from .core import render_markdown
from .mermaid_lightbox import LIGHTBOX_SCRIPT, MermaidRoute, render_mermaid_lightbox
from .essential_timeline import render_essential_timeline
from .essential_slider import render_essential_slider
from .essential_image_comparison import render_essential_image_comparison
from .essential_filterable_gallery import render_essential_filterable_gallery

_MERMAID_FENCE = re.compile(r"```mermaid\s*\n(.*?)\n```", re.IGNORECASE | re.DOTALL)

_DECISION_ITEM = re.compile(r"^\s*[-*+]\s+\*\*(.+?)\*\*\s*[–—-]\s*(.+?)\s*$")


def _decision_choices(lines: list[str]) -> tuple[list[str], list[tuple[str, str]], list[str]]:
    before: list[str] = []
    choices: list[tuple[str, str]] = []
    after: list[str] = []
    in_choices = False
    for line in lines:
        match = _DECISION_ITEM.match(line)
        if match:
            in_choices = True
            choices.append((match.group(1).strip(), match.group(2).strip()))
        elif in_choices:
            after.append(line)
        else:
            before.append(line)
    return before, choices, after


def _decision_card(title: str, description: str) -> str:
    body = "\n".join((
        _paragraph(title, "guide-decision-title"),
        _paragraph(description, "guide-decision-description"),
    ))
    card = _group(body, "guide-decision-choice", tag_name="article")
    return (
        '<!-- wp:column {"className":"guide-decision-column"} -->\n'
        '<div class="wp-block-column guide-decision-column">\n'
        f'{card}\n'
        '</div>\n'
        '<!-- /wp:column -->'
    )


def _render_decision(node: Node) -> str:
    # Decision source is intentionally simple: introductory Markdown, one bold-led
    # list of choices, then optional callouts or closing Markdown.
    if len(node.children) != 1 or node.children[0].kind != "markdown":
        return _group(_render_children(node), "guide-decision", tag_name="section")
    before, choices, after = _decision_choices(node.children[0].lines)
    if not choices:
        return _group(_render_children(node), "guide-decision", tag_name="section")
    cards = "\n".join(_decision_card(title, text) for title, text in choices)
    columns = (
        '<!-- wp:columns {"className":"guide-decision-choices"} -->\n'
        '<div class="wp-block-columns guide-decision-choices">\n'
        f'{cards}\n'
        '</div>\n'
        '<!-- /wp:columns -->'
    )
    body = "\n".join(part for part in (render_markdown(before), columns, render_markdown(after)) if part)
    return _group(body, "guide-decision", tag_name="section")


def _render_progression_step(node: Node, number: int) -> str:
    label = node.argument.strip()
    marker = _paragraph(str(number), "guide-progression-marker")
    label_block = _paragraph(label, "guide-step-label")
    content = _render_children(node)
    inner = _group("\n".join((label_block, content)), "guide-progression-step-content", tag_name="div")
    return _group("\n".join((marker, inner)), "guide-progression-step", tag_name="article")


def _render_progression(node: Node) -> str:
    parts: list[str] = []
    step_number = 0
    for child in node.children:
        if child.kind == "step":
            step_number += 1
            parts.append(_render_progression_step(child, step_number))
        else:
            parts.append(render_node(child))
    return _group("\n".join(part for part in parts if part), "guide-progression guide-progression-path", tag_name="section")


def _custom_html(value: str) -> str:
    return f'<!-- wp:html -->\n{value}\n<!-- /wp:html -->'


def _paragraph(value: str, class_name: str) -> str:
    return (
        f'<!-- wp:paragraph {{"className":"{class_name}"}} -->\n'
        f'<p class="{class_name}">{escape(value)}</p>\n'
        '<!-- /wp:paragraph -->'
    )


def _group(body: str, class_name: str, tag_name: str = "div") -> str:
    attrs = f'{{"tagName":"{tag_name}","className":"{class_name}","layout":{{"type":"constrained"}}}}'
    return (
        f'<!-- wp:group {attrs} -->\n'
        f'<{tag_name} class="wp-block-group {class_name}">\n'
        f'{body}\n'
        f'</{tag_name}>\n'
        '<!-- /wp:group -->'
    )


def _render_markdown_with_routes(lines: list[str], route_name: str | None = None) -> str:
    source = "\n".join(lines)
    if not route_name or not _MERMAID_FENCE.search(source):
        return render_markdown(lines)

    output: list[str] = []
    start = 0
    for match in _MERMAID_FENCE.finditer(source):
        before = source[start:match.start()].strip("\n")
        if before:
            output.append(render_markdown(before.splitlines()))
        mermaid_source = match.group(1).strip()
        route = MermaidRoute(route_name.title(), mermaid_source, route_name)
        output.append(_custom_html(render_mermaid_lightbox(route)))
        start = match.end()
    after = source[start:].strip("\n")
    if after:
        output.append(render_markdown(after.splitlines()))
    return "\n".join(part for part in output if part)


def _render_children(
    node: Node,
    route_name: str | None = None,
    media_resolver: MediaResolver | None = None,
) -> str:
    parts = [
        render_node(
            child,
            route_name=route_name,
            media_resolver=media_resolver,
        )
        for child in node.children
    ]
    return "\n".join(part for part in parts if part)


def render_node(
    node: Node,
    route_name: str | None = None,
    media_resolver: MediaResolver | None = None,
) -> str:
    if node.kind == "document":
        body = _render_children(node, media_resolver=media_resolver)
        if 'class="guide-route ' in body:
            body += "\n" + _custom_html(f"<script>{LIGHTBOX_SCRIPT}</script>")
        return body

    if node.kind == "markdown":
        return _render_markdown_with_routes(node.lines, route_name=route_name)

    if node.kind == "functions":
        return (
            '<!-- wp:columns {"className":"guide-functions"} -->\n'
            '<div class="wp-block-columns guide-functions">\n'
            f'{_render_children(node, media_resolver=media_resolver)}\n'
            '</div>\n'
            '<!-- /wp:columns -->'
        )

    if node.kind == "function":
        label = node.argument.strip()
        route_key = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
        body = "\n".join(
            part
            for part in (
                _paragraph(label, "guide-function-label"),
                _render_children(
                    node,
                    route_name=route_key,
                    media_resolver=media_resolver,
                ),
            )
            if part
        )
        return (
            '<!-- wp:column {"className":"guide-function"} -->\n'
            '<div class="wp-block-column guide-function">\n'
            f'{body}\n'
            '</div>\n'
            '<!-- /wp:column -->'
        )

    if node.kind == "decision":
        return _render_decision(node)

    if node.kind == "slider":
        return render_essential_slider(node, media_resolver)

    if node.kind == "image-comparison":
        return render_essential_image_comparison(node, media_resolver)
    
    if node.kind == "filterable-gallery":
        return render_essential_filterable_gallery(node, media_resolver)    
    
    if node.kind == "progression":
        return render_essential_timeline(node)

    if node.kind == "step":
        # A step should normally be rendered by its owning progression so its
        # deterministic marker can be assigned. This fallback keeps isolated
        # diagnostic rendering safe.
        return _render_progression_step(node, 1)

    raise ValueError(f"Unsupported node kind: {node.kind}")
