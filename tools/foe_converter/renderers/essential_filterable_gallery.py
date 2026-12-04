from __future__ import annotations

import hashlib
import html
import json
import re
from dataclasses import dataclass
from pathlib import PurePosixPath

from ..media import MediaAsset, MediaResolver
from ..model import Node


_IMAGE_RE = re.compile(r"^!\[\[([^\]]+)\]\]$")


@dataclass(frozen=True, slots=True)
class GalleryItem:
    asset: MediaAsset
    filter_label: str
    filter_value: str
    
def _group_by_folder(
    paths: list[str],
    media_resolver: MediaResolver,
) -> tuple[list[GalleryItem], list[tuple[str, str]]]:
    items: list[GalleryItem] = []
    filters: list[tuple[str, str]] = []
    seen_filters: set[str] = set()

    for path in paths:
        asset = media_resolver.resolve(path)
        label = _folder_label(asset.canonical_path)

        if label == "Unused-evidence":
            raise ValueError(
                "Reserved administrative folder cannot be used "
                f"as an automatic reader filter: {asset.canonical_path}"
            )

        value = _filter_value(label)

        items.append(
            GalleryItem(
                asset=asset,
                filter_label=label,
                filter_value=value,
            )
        )

        if label not in seen_filters:
            filters.append((label, value))
            seen_filters.add(label)

    return items, filters   

def _build_sources(items: list[GalleryItem]) -> list[dict[str, object]]:
    sources: list[dict[str, object]] = []

    for item in items:
        asset = item.asset

        if asset.canonical_url.startswith("data:image/svg+xml"):
            raise ValueError(
                f"Placeholder image is not allowed: {asset.canonical_path}"
            )

        if not asset.alt_text.strip():
            raise ValueError(
                f"Filterable Gallery image has no alt text: "
                f"{asset.canonical_path}"
                
            )

        filter_data = [
            {
                "value": item.filter_value,
                "label": item.filter_label,
            }
        ]
       
        sources.append(
            {
                "caption": asset.caption or "",
                "id": asset.attachment_id,
                "alt": asset.alt_text,
                "content": "",
                "customLink": "",
                "openNewTab": False,
                "isValidUrl": True,
                "sizes": None,
                "url": asset.canonical_url,
                "filter": json.dumps(
                    filter_data,
                    ensure_ascii=False,
                    separators=(",", ":"),
                ),
            }
        )

    return sources

def _block_id(
    items: list[GalleryItem],
    filters: list[tuple[str, str]],
) -> str:
    seed_parts = [
        *(f"filter:{label}:{value}" for label, value in filters),
        *(
            f"image:{item.asset.canonical_path}:{item.filter_value}"
            for item in items
        ),
    ]
    seed = "|".join(seed_parts)

    return (
        "eb-image-gallery-"
        + hashlib.sha1(seed.encode("utf-8")).hexdigest()[:5]
    )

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
                    f"Filterable Gallery contains unsupported content: {line}"
                )

            paths.append(match.group(1))

    if not paths:
        raise ValueError("Filterable Gallery requires at least one image")

    return paths


def _folder_label(canonical_path: str) -> str:
    return PurePosixPath(canonical_path).parent.name


def _filter_value(label: str) -> str:
    value = re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")
    if not value:
        raise ValueError(f"Invalid Filterable Gallery filter label: {label!r}")
    return value

def render_essential_filterable_gallery(
    node: Node,
    media_resolver: MediaResolver | None,
) -> str:
    if media_resolver is None:
        raise ValueError("Filterable Gallery requires a media resolver")

    if node.argument != "group-by=folder":
        raise ValueError(
            f"Unsupported Filterable Gallery mode: {node.argument!r}"
        )

    paths = _image_paths(node)
    items, filters = _group_by_folder(paths, media_resolver)
    sources = _build_sources(items)

    block_id = _block_id(items, filters)

    filter_items = [
        {"value": value, "label": label}
        for label, value in filters
    ]

    attributes = {
        "blockId": block_id,
        "sources": sources,
        "enableFilter": True,
        "filterItems": filter_items,
        "defaultFilter": "*",
        "enableIsotope": True,
        "version": "v2",
    }

    attrs_json = json.dumps(
        attributes,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    filter_html = [
        (
            f'<li class="eb-img-gallery-filter-item" '
            f'data-filter="*" data-id="{block_id}">All</li>'
        )
    ]

    for label, value in filters:
        filter_html.append(
            f'<li class="eb-img-gallery-filter-item" '
            f'data-filter=".eb-filter-img-{html.escape(value)}" '
            f'data-id="{block_id}">{html.escape(label)}</li>'
        )

    image_html = []

    for index, item in enumerate(items):
        url = html.escape(item.asset.canonical_url, quote=True)
        alt = html.escape(item.asset.alt_text, quote=True)
        value = html.escape(item.filter_value, quote=True)

        image_html.append(
            f'<a href="{url}" rel="noopener" '
            f'data-fslightbox="gallery" data-type="image" '
            f'class="eb-gallery-img-content  eb-filter-img-{value}">'
            f'<span class="eb-gallery-link-wrapper">'
            f'<img class="eb-gallery-img" src="{url}" '
            f'image-index="{index}" alt="{alt}"/>'
            f'<span class="eb-img-gallery-content center bottom"></span>'
            f'</span></a>'
        )

    return (
        f'<!-- wp:essential-blocks/image-gallery {attrs_json} -->\n'
        f'<div class="wp-block-essential-blocks-image-gallery  '
        f'root-{block_id}">'
        f'<div class="eb-parent-wrapper eb-parent-{block_id} ">'
        f'<ul class="eb-img-gallery-filter-wrapper '
        f'filter-wrapper-{block_id} default" data-id="{block_id}">'
        f'{"".join(filter_html)}</ul>'
        f'<div class="eb-gallery-img-wrapper {block_id} default v2 grid '
        f'null enable-isotope eb-filterable-img-gallery  '
        f'overlay-bottom caption-style-0  " '
        f'data-id="{block_id}" data-default-filter="*" '
        f'data-searchfilter="false">'
        f'{"".join(image_html)}'
        f'</div>'
        f'</div>'
        f'</div>\n'
        f'<!-- /wp:essential-blocks/image-gallery -->'
    )
    