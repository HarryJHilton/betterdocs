from __future__ import annotations

import html
import re
from collections.abc import Mapping
from urllib.parse import quote

from markdown_it import MarkdownIt
from ..media import MediaResolver

_WIKILINK_RE = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")
_IMAGE_EMBED_RE = re.compile(r"^!\[\[([^\]]+)\]\]$")
_CALLOUT_RE = re.compile(r"^>\s*\[!([A-Za-z]+)\](?:\s+(.+))?\s*$")
_SUPPORTED_CALLOUTS = {"NOTE", "TIP", "IMPORTANT", "WARNING", "EXAMPLE"}


def _slugify(value: str) -> str:
    value = value.strip().lower().replace("&", " and ")
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-")


def resolve_wikilinks(
    source: str,
    slug_map: Mapping[str, str] | None = None,
    docs_base_url: str = "https://harryhilton.com/docs/",
) -> str:
    """Convert Obsidian wikilinks to ordinary Markdown links.

    ``slug_map`` preserves known BetterDocs destinations. Unmapped targets use a
    deterministic slug below ``docs_base_url`` so links are never reduced to
    display text.
    """
    mapping = {key.casefold(): value for key, value in (slug_map or {}).items()}

    def replace(match: re.Match[str]) -> str:
        target = match.group(1).strip()
        label = (match.group(2) or target).strip()
        mapped = mapping.get(target.casefold())
        if mapped:
            href = mapped if mapped.startswith(("http://", "https://", "/")) else docs_base_url.rstrip("/") + "/" + mapped.strip("/") + "/"
        else:
            href = docs_base_url.rstrip("/") + "/" + quote(_slugify(target)) + "/"
        return f"[{label}]({href})"

    return _WIKILINK_RE.sub(replace, source)

def _render_image_embed(
    source: str,
    media_resolver: MediaResolver | None,
) -> str | None:
    match = _IMAGE_EMBED_RE.fullmatch(source.strip())
    if not match or media_resolver is None:
        return None

    asset = media_resolver.resolve(match.group(1))

    body = (
        '<figure class="wp-block-image">'
        f'<img src="{html.escape(asset.canonical_url, quote=True)}" '
        f'alt="{html.escape(asset.alt_text, quote=True)}" '
        f'class="wp-image-{asset.attachment_id}"/>'
        '</figure>'
    )

    return _gutenberg_block(
        "image",
        body,
        f'{{"id":{asset.attachment_id}}}',
    )

def _render_inline(markdown: MarkdownIt, text: str) -> str:
    return markdown.renderInline(text).strip()


def _gutenberg_block(name: str, body: str, attributes: str = "") -> str:
    opener = f"<!-- wp:{name}{(' ' + attributes) if attributes else ''} -->"
    return f"{opener}\n{body}\n<!-- /wp:{name} -->"


def _render_callout(markdown: MarkdownIt, callout_type: str, title: str, body_lines: list[str]) -> str:
    original_type = callout_type.upper()
    safe_type = original_type if original_type in _SUPPORTED_CALLOUTS else "NOTE"
    visible_label = title.strip() if title else safe_type.title()
    body_source = "\n".join(body_lines).strip()
    body_html = markdown.render(body_source).strip() if body_source else ""
    content = (
        f'<aside class="guide-callout guide-callout-{safe_type.lower()}" '
        f'data-callout-type="{safe_type.lower()}">\n'
        f'  <p class="guide-callout-label">{html.escape(visible_label)}</p>\n'
        f'  <div class="guide-callout-content">{body_html}</div>\n'
        f'</aside>'
    )
    return _gutenberg_block("html", content)


def _split_callouts(lines: list[str]) -> list[tuple[str, object]]:
    """Return normal Markdown and Obsidian callouts in source order."""
    chunks: list[tuple[str, object]] = []
    normal: list[str] = []
    index = 0

    def flush() -> None:
        if normal:
            chunks.append(("markdown", normal.copy()))
            normal.clear()

    while index < len(lines):
        match = _CALLOUT_RE.match(lines[index])
        if not match:
            normal.append(lines[index])
            index += 1
            continue
        flush()
        kind, title = match.group(1), match.group(2) or ""
        index += 1
        body: list[str] = []
        while index < len(lines):
            line = lines[index]
            if line.startswith(">"):
                body.append(re.sub(r"^> ?", "", line))
                index += 1
                continue
            if not line.strip():
                # Blank line ends a callout unless another quoted line follows.
                if index + 1 < len(lines) and lines[index + 1].startswith(">"):
                    body.append("")
                    index += 1
                    continue
            break
        chunks.append(("callout", (kind, title, body)))
    flush()
    return chunks


def _render_tokens(markdown: MarkdownIt, source: str) -> str:
    tokens = markdown.parse(source)
    output: list[str] = []
    index = 0

    while index < len(tokens):
        token = tokens[index]
        if token.type == "heading_open":
            level = int(token.tag[1])
            inline = tokens[index + 1]
            body = f"<{token.tag}>{markdown.renderer.render([inline], markdown.options, {})}</{token.tag}>"
            output.append(_gutenberg_block("heading", body, f'{{"level":{level}}}'))
            index += 3
            continue
        if token.type == "paragraph_open":
            inline = tokens[index + 1]
            body = f'<p>{markdown.renderer.render([inline], markdown.options, {})}</p>'
            output.append(_gutenberg_block("paragraph", body))
            index += 3
            continue
        if token.type in {"bullet_list_open", "ordered_list_open"}:
            close_type = token.type.replace("_open", "_close")
            end = index + 1
            depth = 1
            while end < len(tokens):
                if tokens[end].type == token.type:
                    depth += 1
                elif tokens[end].type == close_type:
                    depth -= 1
                    if depth == 0:
                        break
                end += 1
            html_list = markdown.renderer.render(tokens[index : end + 1], markdown.options, {}).strip()
            output.append(_gutenberg_block("list", html_list, '{"ordered":true}' if token.type == "ordered_list_open" else ""))
            index = end + 1
            continue
        if token.type == "table_open":
            end = index + 1
            depth = 1
            while end < len(tokens):
                if tokens[end].type == "table_open":
                    depth += 1
                elif tokens[end].type == "table_close":
                    depth -= 1
                    if depth == 0:
                        break
                end += 1

            table_html = markdown.renderer.render(
                tokens[index : end + 1],
                markdown.options,
                {},
            ).strip()

            body = (
                '<figure class="wp-block-table">\n'
                f"{table_html}\n"
                "</figure>"
            )
            output.append(_gutenberg_block("table", body))
            index = end + 1
            continue
        if token.type == "fence":
            language = (token.info or "").strip().split()[0] if token.info else ""
            escaped = html.escape(token.content.rstrip("\n"))
            classes = f' class="language-{html.escape(language)}"' if language else ""
            body = f'<pre class="wp-block-code"><code{classes}>{escaped}</code></pre>'
            output.append(_gutenberg_block("code", body))
            index += 1
            continue
        if token.type == "hr":
            output.append(_gutenberg_block("separator", '<hr class="wp-block-separator has-alpha-channel-opacity"/>'))
            index += 1
            continue
        if token.type == "html_block":
            output.append(_gutenberg_block("html", token.content.rstrip()))
            index += 1
            continue
        if token.type in {"blockquote_open"}:
            end = index + 1
            depth = 1
            while end < len(tokens):
                if tokens[end].type == "blockquote_open":
                    depth += 1
                elif tokens[end].type == "blockquote_close":
                    depth -= 1
                    if depth == 0:
                        break
                end += 1
            quote_html = markdown.renderer.render(tokens[index : end + 1], markdown.options, {}).strip()
            output.append(_gutenberg_block("quote", f'<blockquote class="wp-block-quote">{quote_html}</blockquote>'))
            index = end + 1
            continue
        index += 1

    return "\n".join(output)


def render_markdown(
    lines: list[str],
    *,
    slug_map: Mapping[str, str] | None = None,
    docs_base_url: str = "https://harryhilton.com/docs/",
    media_resolver: MediaResolver | None = None,
) -> str:
    source = "\n".join(lines).strip("\n")
    source = source.removeprefix("\ufeff")
    if not source.strip():
        return ""
    
    image_block = _render_image_embed(source, media_resolver)
    if image_block is not None:
        return image_block

    markdown = MarkdownIt("commonmark", {"html": True, "linkify": True}).enable("table")
    source = resolve_wikilinks(source, slug_map=slug_map, docs_base_url=docs_base_url)
    rendered: list[str] = []
    for kind, value in _split_callouts(source.splitlines()):
        if kind == "callout":
            callout_type, title, body = value  # type: ignore[misc]
            rendered.append(_render_callout(markdown, callout_type, title, body))
        else:
            rendered.append(_render_tokens(markdown, "\n".join(value)))  # type: ignore[arg-type]
    return "\n".join(part for part in rendered if part)


# Temporary compatibility alias retained while callers move to render_markdown.
render_markdown_placeholder = render_markdown
