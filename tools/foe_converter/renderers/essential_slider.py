from __future__ import annotations

import base64
import hashlib
import html
import json
import re

from ..media import MediaAsset, MediaResolver
from ..model import Node


_IMAGE_RE = re.compile(r"^!\[\[([^\]]+)\]\]$")

_SLIDER_SETTINGS = {
    "arrows": True,
    "adaptiveHeight": True,
    "autoplay": True,
    "autoplaySpeed": 5000,
    "dots": True,
    "fade": False,
    "infinite": True,
    "pauseOnHover": True,
    "slidesToShow": 1,
    "speed": 3000,
    "vertical": False,
    "currentSlide": 0,
    "rtl": False,
    "responsive": [
        {
            "breakpoint": 1025,
            "settings": {"slidesToShow": 1},
        },
        {
            "breakpoint": 767,
            "settings": {"slidesToShow": 1},
        },
    ],
}


def _block_id(paths: list[str]) -> str:
    seed = "|".join(paths)
    return "eb-slider-" + hashlib.sha1(seed.encode("utf-8")).hexdigest()[:5]

def _block_meta(block_id: str) -> dict[str, str]:
    base = f".eb-slider-wrapper.{block_id}"

    desktop = (
        f"{base}{{"
        "padding-top:0px;"
        "padding-right:0px;"
        "padding-left:0px;"
        "padding-bottom:30px;"
        "transition:border 0.5s,border-radius 0.5s,"
        "box-shadow 0.5s,background 0.5s"
        "}"
        f"{base} .slick-slide > *{{padding:5px}}"
        f"{base} .slick-slider .eb-slider-item{{min-height:400px}}"
        f"{base} .slick-slider .eb-slider-item img:not(.slick-loading)"
        "{height:400px}"
    )

    rtl = (
        f'[dir="rtl"] {base} .slick-prev{{left:auto}}'
        f'[dir="rtl"] {base} .slick-next{{right:auto}}'
    )

    return {
        "desktop": desktop,
        "tab": rtl,
        "mobile": rtl,
    }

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
                    f"Slider contains unsupported content: {line}"
                )

            paths.append(match.group(1))

    if not paths:
        raise ValueError("Slider requires at least one image")

    return paths

def _resolve_images(
    node: Node,
    media_resolver: MediaResolver | None,
) -> list[MediaAsset]:
    if media_resolver is None:
        raise ValueError("Slider requires a media resolver")

    return [
        media_resolver.resolve(path)
        for path in _image_paths(node)
    ]
    
def _slide_data(asset: MediaAsset, index: int) -> dict[str, object]:
    return {
        "url": asset.canonical_url,
        "alt": asset.alt_text,
        "id": index,
        "imageId": asset.attachment_id,
        "caption": asset.caption or "",
        "title": f"Slider {index + 1}",
        "subtitle": "Essential Blocks Slider Subtitle",
        "showButton": True,
        "buttonText": "See More",
        "buttonUrl": "",
        "openNewTab": False,
        "isValidUrl": True,
        "showSecondButton": False,
        "secondButtonText": "See More",
        "secondButtonUrl": "",
        "secondButtonOpenNewTab": False,
        "enableContentLink": False,
        "contentLink": "",
        "contentOpenNewTab": False,
        "isValidContentUrl": True,
    }
    
def render_essential_slider(
    node: Node,
    media_resolver: MediaResolver | None,
) -> str:
    assets = _resolve_images(node, media_resolver)
    paths = [asset.canonical_path for asset in assets]
    block_id = _block_id(paths)

    images = [
        _slide_data(asset, index)
        for index, asset in enumerate(assets)
    ]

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
        "blockMeta": _block_meta(block_id),
        "images": images,
        "adaptiveHeight": True,
        "autoplaySpeed": 5000,
        "speed": 3000,
        "showLightbox": True,
        "version": "v4",
        "commonStyles": common_styles,
    }

    settings_json = json.dumps(
        _SLIDER_SETTINGS,
        ensure_ascii=False,
        separators=(",", ":"),
    )
    settings_b64 = base64.b64encode(
        settings_json.encode("utf-8")
    ).decode("ascii")

    slide_html = "".join(
        (
            f'<div class="eb-slider-item content-1" '
            f'data-src="{html.escape(asset.canonical_url, quote=True)}">'
            "<div>"
            f'<img class="eb-slider-image" '
            f'data-lazy="{html.escape(asset.canonical_url, quote=True)}" '
            f'alt="{html.escape(asset.alt_text, quote=True)}"/>'
            "</div>"
            "</div>"
        )
        for asset in assets
    )

    body = (
        f'<div class="wp-block-essential-blocks-slider  root-{block_id}">'
        f'<div class="eb-parent-wrapper eb-parent-{block_id} ">'
        f'<div class="eb-slider-wrapper {block_id} default-slider" '
        f'data-blockid="{block_id}" '
        'data-version="v4" '
        f'data-settings="{settings_b64}" '
        'data-arrownexticon="fas fa-arrow-alt-circle-right" '
        'data-arrowprevicon="fas fa-arrow-alt-circle-left" '
        'data-lightbox="true">'
        '<div class="eb-slider-init eb-slider-type-image">'
        f"{slide_html}"
        "</div>"
        "</div>"
        "</div>"
        "</div>"
    )

    attrs_json = json.dumps(
        attrs,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    return (
        f"<!-- wp:essential-blocks/slider {attrs_json} -->\n"
        f"{body}\n"
        "<!-- /wp:essential-blocks/slider -->"
    )