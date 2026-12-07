from __future__ import annotations

import hashlib
import html
import json
import re

from ..media import MediaAsset, MediaResolver
from ..model import Node


_IMAGE_RE = re.compile(r"^!\[\[([^\]]+)\]\]$")


def _block_id(paths: list[str]) -> str:
    seed = "|".join(paths)
    return "eb-image-comparison-" + hashlib.sha1(
        seed.encode("utf-8")
    ).hexdigest()[:5]


def _image_paths(node: Node) -> list[str]:
    paths: list[str] = []

    for child in node.children:
        if child.kind != "markdown":
            continue

        for line in child.lines:
            if not line.strip():
                continue

            match = _IMAGE_RE.fullmatch(line.strip())
            if not match:
                raise ValueError(
                    f"Image comparison contains unsupported content: {line}"
                )

            paths.append(match.group(1))

    if len(paths) != 2:
        raise ValueError(
            f"Image comparison requires exactly two images; found {len(paths)}"
        )

    return paths


def _resolve_images(
    node: Node,
    media_resolver: MediaResolver | None,
) -> list[MediaAsset]:
    if media_resolver is None:
        raise ValueError("Image comparison requires a media resolver")

    return [
        media_resolver.resolve(path)
        for path in _image_paths(node)
    ]


def render_essential_image_comparison(
    node: Node,
    media_resolver: MediaResolver | None,
) -> str:
    left, right = _resolve_images(node, media_resolver)
    block_id = _block_id(
        [left.canonical_path, right.canonical_path]
    )

    block_meta = {
        "desktop": (
            ".eb-image-comparison-align-center{"
            "margin-right:auto !important;"
            "margin-left:auto !important}"
            ".eb-image-comparison-align-right{"
            "margin-left:auto !important}"
            f".eb-image-comparison-wrapper.{block_id}"
            "{margin-top:28px;margin-bottom:28px}"
        ),
        "tab": "",
        "mobile": "",
    }

    common_styles = {
        "desktop": (
            f".eb-parent-{block_id}{{display:block}}"
            f".root-{block_id}{{position:relative}}"
        ),
        "tab": f".eb-parent-{block_id}{{display:block}}",
        "mobile": f".eb-parent-{block_id}{{display:block}}",
    }

    attrs = {
        "blockId": block_id,
        "blockMeta": block_meta,
        "leftImageAlt": "",
        "leftImageId": left.attachment_id,
        "leftImageCaption": "",
        "rightImageAlt": "",
        "rightImageId": right.attachment_id,
        "rightImageCaption": "",
        "hover": True,
        "commonStyles": common_styles,
    }

    left_url = html.escape(left.canonical_url, quote=True)
    right_url = html.escape(right.canonical_url, quote=True)

    body = (
        f'<div class="wp-block-essential-blocks-image-comparison  '
        f'root-{block_id}">'
        f'<div class="eb-parent-wrapper eb-parent-{block_id} ">'
        f'<div class="eb-image-comparison-wrapper {block_id} '
        f'eb-image-comparison-align-center eb-label-horizontal-center" '
        f'data-left-image="{left_url}" '
        f'data-right-image="{right_url}" '
        'data-vertical-mode="false" '
        'data-hover="true" '
        'data-show-label="false" '
        'data-slider-position="50" '
        'data-line-width="4" '
        'data-handle="false">'
        '<div data-testid="container">'
        f'<img alt="Left Image" src="{left_url}" '
        'data-testid="left-image"/>'
        f'<img alt="Right Image" src="{right_url}" '
        'data-testid="right-image"/>'
        '</div>'
        '</div>'
        '</div>'
        '</div>'
    )

    attrs_json = json.dumps(
        attrs,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    return (
        f"<!-- wp:essential-blocks/image-comparison {attrs_json} -->\n"
        f"{body}\n"
        "<!-- /wp:essential-blocks/image-comparison -->"
    )
