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


ESSENTIAL_BLOCKS_V2_DEFAULTS = {'captionBGColor': 'var(--eb-global-secondary-color)', 'captionColor': 'var(--eb-global-button-text-color)', 'captionPaddingBottom': '5', 'captionPaddingisLinked': False, 'captionPaddingLeft': '10', 'captionPaddingRight': '10', 'captionPaddingTop': '5', 'contentAlign': 'left', 'contentBorderShadowborderColor': '#DAE0EE', 'contentBorderShadowRds_Bottom': '0', 'contentBorderShadowRds_Left': '0', 'contentBorderShadowRds_Right': '0', 'contentBorderShadowRds_Top': '0', 'contentMarginBottom': '0', 'contentMarginLeft': '0', 'contentMarginRight': '0', 'contentMarginTop': '0', 'contentPaddingBottom': '0', 'contentPaddingLeft': '0', 'contentPaddingRight': '0', 'contentPaddingTop': '0', 'descriptionBGColor': '', 'filterBorderShadowBdr_Bottom': '1', 'filterBorderShadowBdr_Left': '1', 'filterBorderShadowBdr_Right': '1', 'filterBorderShadowBdr_Top': '1', 'filterBorderShadowborderColor': '#A9A9A9', 'filterBorderShadowHborderColor': 'rgba(4,4,4,1)', 'filterBorderShadowRds_Bottom': '0', 'filterBorderShadowRds_Left': '0', 'filterBorderShadowRds_Right': '0', 'filterBorderShadowRds_Top': '0', 'filterPaddingBottom': '05', 'filterPaddingTop': '05', 'filterTypoFontSource': 'custom', 'filterTypoTextTransform': 'uppercase', 'filterWrapBSBdr_Bottom': '5', 'filterWrapBSBdr_Left': '5', 'filterWrapBSBdr_Right': '5', 'filterWrapBSBdr_Top': '5', 'filterWrapBSborderColor': '#EFF2F9', 'filterWrapBSRds_Bottom': '0', 'filterWrapBSRds_Left': '0', 'filterWrapBSRds_Right': '0', 'filterWrapBSRds_Top': '0', 'filterWrapperBGColor': '', 'iconBorderShadowborderColor': '#DAE0EE', 'iconBorderShadowRds_Bottom': '0', 'iconBorderShadowRds_Left': '0', 'iconBorderShadowRds_Right': '0', 'iconBorderShadowRds_Top': '0', 'iconColor': '#000000', 'imgBorderShadowRds_Bottom': '0', 'imgBorderShadowRds_Left': '0', 'imgBorderShadowRds_Right': '0', 'imgBorderShadowRds_Top': '0', 'loadmoreBtnText': 'Load More', 'overlayColor': '#525A66', 'overlayPaddingBottom': '0', 'overlayPaddingLeft': '0', 'overlayPaddingRight': '0', 'overlayPaddingTop': '0', 'wrpMarginBottom': '', 'wrpMarginLeft': '', 'wrpMarginRight': '', 'wrpMarginTop': '', 'wrpPaddingBottom': '', 'wrpPaddingLeft': '', 'wrpPaddingRight': '', 'wrpPaddingTop': ''}


ESSENTIAL_BLOCKS_NOT_FOUND_HTML = '<div id="eb-img-gallery-not-found"><svg width="72" height="73" viewBox="0 0 72 73" fill="none" xmlns="http://www.w3.org/2000/svg"><rect x="1.64053" y="1.82071" width="68.7189" height="68.7189" rx="14.3595" fill="url(#paint0_linear_2906_31)"></rect><rect x="1.64053" y="1.82071" width="68.7189" height="68.7189" rx="14.3595" stroke="white" stroke-width="3.28107"></rect><path d="M49.3953 27.2499C49.3953 29.716 47.3962 31.7151 44.9302 31.7151C42.4642 31.7151 40.4651 29.716 40.4651 27.2499C40.4651 24.7839 42.4642 22.7848 44.9302 22.7848C47.3962 22.7848 49.3953 24.7839 49.3953 27.2499Z" fill="white"></path><path fill-rule="evenodd" clip-rule="evenodd" d="M35.8719 12.1802H36.1281C41.2817 12.1801 45.3205 12.1801 48.4717 12.6038C51.6972 13.0374 54.2423 13.9424 56.2401 15.9401C58.2378 17.9378 59.1427 20.483 59.5764 23.7084C60 26.8597 60 30.8985 60 36.0521V36.2492C60 40.5107 60 43.9992 59.7686 46.8396C59.536 49.694 59.0594 52.0792 57.9927 54.0601C57.5222 54.9339 56.944 55.7163 56.2401 56.4202C54.2423 58.418 51.6972 59.3229 48.4717 59.7566C45.3205 60.1802 41.2817 60.1802 36.1281 60.1802H35.8719C30.7183 60.1802 26.6795 60.1802 23.5283 59.7566C20.3028 59.3229 17.7576 58.418 15.7599 56.4202C13.9889 54.6492 13.0743 52.4449 12.5879 49.7104C12.1102 47.0243 12.0228 43.6823 12.0046 39.5323C12 38.4767 12 37.3603 12 36.1824V36.0521C12 30.8985 12 26.8597 12.4236 23.7084C12.8573 20.483 13.7622 17.9378 15.7599 15.9401C17.7576 13.9424 20.3028 13.0374 23.5283 12.6038C26.6795 12.1801 30.7183 12.1801 35.8719 12.1802ZM23.9745 15.9228C21.1204 16.3065 19.3997 17.0363 18.1279 18.3081C16.8561 19.5799 16.1263 21.3006 15.7426 24.1547C15.3524 27.057 15.3488 30.8707 15.3488 36.1802C15.3488 36.8288 15.3488 37.456 15.3496 38.0633L17.5847 36.1076C19.6192 34.3275 22.6854 34.4296 24.5969 36.3411L34.174 45.9182C35.7083 47.4525 38.1235 47.6617 39.8987 46.4141L40.5644 45.9462C43.119 44.1509 46.5752 44.3589 48.8961 46.4476L55.2152 52.1348C55.8513 50.799 56.229 49.0438 56.4308 46.5676C56.6499 43.8786 56.6512 40.5244 56.6512 36.1802C56.6512 30.8707 56.6476 27.057 56.2574 24.1547C55.8737 21.3006 55.1439 19.5799 53.8721 18.3081C52.6003 17.0363 50.8796 16.3065 48.0255 15.9228C45.1232 15.5326 41.3095 15.529 36 15.529C30.6905 15.529 26.8768 15.5326 23.9745 15.9228Z" fill="white"></path><defs><linearGradient id="paint0_linear_2906_31" x1="50.8401" y1="5.70096" x2="36" y2="72.1802" gradientUnits="userSpaceOnUse"><stop stop-color="#D8E1ED"></stop><stop offset="1" stop-color="#C0CAD8"></stop></linearGradient></defs></svg><p>Image Not Found! Try Again</p></div>'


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

    block_meta_template = {"desktop":".eb-gallery-img-wrapper.{block_id}{transition:background 0.5s,border 0.5s,border-radius 0.5s,box-shadow 0.5s}.eb-gallery-img-wrapper.{block_id}.no-isotope{gap:10px}.eb-gallery-img-wrapper.{block_id}.grid{display:flex;flex-wrap:wrap;justify-content:flex-start;min-width:1px}.eb-gallery-img-wrapper.{block_id}.grid .eb-gallery-img-content{width:calc((100% / 3) - 6.666666666666667px);box-sizing:border-box;min-width:1px}.eb-gallery-img-wrapper.{block_id}.masonry .eb-gallery-img-content{margin-bottom:10px}.eb-gallery-img-wrapper.{block_id}.grid .eb-gallery-img-content img{height:300px;width:100%}.eb-gallery-img-wrapper.{block_id}:not(.pro-preset-5) .eb-gallery-img-content img{border-radius:0px;transition:border 0.5s,border-radius 0.5s,box-shadow 0.5s}.eb-gallery-img-wrapper.{block_id} .eb-gallery-img-content .eb-gallery-img-caption{color:var(--eb-global-button-text-color);background-color:var(--eb-global-secondary-color);padding-top:5px;padding-right:10px;padding-left:10px;padding-bottom:5px;font-size:13px;text-align:center}.eb-gallery-img-wrapper.{block_id}.caption-style-2 .eb-gallery-link-wrapper:after{background-color:#525A66}.eb-gallery-img-wrapper.{block_id} .eb-gallery-img-content .eb-img-gallery-content{background:var(--eb-global-secondary-color)}.eb-gallery-img-wrapper.{block_id}.enable-isotope .grid-sizer,.eb-gallery-img-wrapper.{block_id}.enable-isotope .eb-gallery-img-content{margin:calc(10px / 2);width:calc(100% / 3 - 10px)}.eb-gallery-img-wrapper.{block_id}.enable-isotope .eb-gallery-img-content.wide{margin:calc(10px / 2);width:calc(100% *2/ 3 - 10px)}.eb-gallery-img-wrapper.{block_id} .eb-gallery-img-content .eb-gallery-img-description{color:var(--eb-global-button-text-color);margin-top:0px;margin-right:0px;margin-left:0px;margin-bottom:0px;padding-top:5px;padding-right:10px;padding-left:10px;padding-bottom:5px;font-size:13px;text-align:center}.eb-gallery-img-wrapper.{block_id} .eb-gallery-img-content .eb-img-gallery-action{color:#000000;background-color:#ffffff;width:40px;height:40px;line-height:40px;border-radius:0px;transition:border 0.5s,border-radius 0.5s,box-shadow 0.5s}.eb-gallery-img-wrapper.{block_id} .eb-gallery-img-content .eb-img-gallery-action:hover{color:#2673FF}.eb-gallery-img-wrapper.{block_id} .eb-gallery-link-wrapper:before,.eb-gallery-img-wrapper.{block_id}.preset-3 .eb-gallery-link-wrapper .eb-img-gallery-overlay{background-color:#525A66}.eb-gallery-img-wrapper.{block_id} .eb-gallery-link-wrapper .eb-img-gallery-overlay{padding:0px}.eb-gallery-img-wrapper.{block_id}.preset-3 .eb-gallery-link-wrapper .eb-img-gallery-overlay,.eb-gallery-img-wrapper.{block_id}.preset-3 .eb-gallery-link-wrapper .eb-gallery-img-container{border-radius:0px 0px 0px 0px}.eb-gallery-img-wrapper.{block_id}.preset-3 .eb-gallery-link-wrapper .eb-img-gallery-actions{border-radius:0px 0;background:#fff}.eb-gallery-img-wrapper.{block_id}.preset-3 .eb-gallery-link-wrapper .eb-img-gallery-actions::before{top:calc(-0px * 2);height:calc(0px * 2);width:0px;border-bottom-right-radius:0px;box-shadow:0px 0px 0 0 #fff}.eb-gallery-img-wrapper.{block_id}.preset-3 .eb-gallery-link-wrapper .eb-img-gallery-actions::after{bottom:0;left:calc(-0px * 2);width:calc(0px * 2);height:0px;border-bottom-right-radius:0px;box-shadow:0px 0px 0 0 #fff}.eb-parent-{block_id} .eb-img-gallery-filter-wrapper{border-radius:0px;transition:border 0.5s,border-radius 0.5s,box-shadow 0.5s}.eb-parent-{block_id} .eb-img-gallery-filter-wrapper.preset-4 .is-checked:after{background-color:var(--eb-global-button-text-color)}.eb-parent-{block_id} .eb-img-gallery-filter-item{margin-top:0px;margin-right:5px;margin-left:5px;margin-bottom:0px;padding-top:05px;padding-right:10px;padding-left:10px;padding-bottom:05px;font-size:16px;text-transform:uppercase;border-radius:0px;transition:border 0.5s,border-radius 0.5s,box-shadow 0.5s;color:var(--eb-global-text-color);background-color:var(--eb-global-tertiary-color)}.eb-parent-{block_id} .eb-img-gallery-filter-item:hover{color:var(--eb-global-button-text-color);background-color:var(--eb-global-primary-color)}.eb-parent-{block_id} .eb-img-gallery-filter-item.is-checked{color:var(--eb-global-button-text-color);background-color:var(--eb-global-primary-color)}.eb-gallery-img-wrapper.{block_id}.eb-filterable-img-gallery .eb-gallery-img-content{margin:calc(10px / 2);width:calc(99.99% / 3 - 10px)}.eb-parent.{block_id} .eb-button-inner-wrapper{display:flex;flex-direction:row;align-items:center;justify-content:center}.eb-parent.{block_id} .eb-button-loadmore.eb-img-gallery-loadmore,.eb-parent-{block_id} .eb-button-loadmore.eb-img-gallery-loadmore,.eb-parent.{block_id} .eb-button-anchor.eb-img-gallery-loadmore{background-color:var(--eb-global-button-background-color);border-top-left-radius:0px;border-top-right-radius:0px;border-bottom-left-radius:0px;border-bottom-right-radius:0px;font-size:16px;text-transform:uppercase;padding:14px;color:var(--eb-global-button-text-color);transition:all 0.3s,background 0.5s,border 0.5s,border-radius 0.5s,box-shadow 0.5s}.eb-parent.{block_id} .eb-button-anchor.eb-img-gallery-loadmore:hover,.eb-parent-{block_id} .eb-button-loadmore.eb-img-gallery-loadmore:hover,.eb-parent.{block_id} .eb-button-loadmore.eb-img-gallery-loadmore:hover{background-color:var(--eb-global-tertiary-color);border-top-left-radius:0px;border-top-right-radius:0px;border-bottom-left-radius:0px;border-bottom-right-radius:0px;color:var(--eb-global-button-text-color)}.eb-parent-{block_id} #eb-img-gallery-not-found{font-size:14px;color:var(--eb-global-text-color)}","tab":".eb-gallery-img-wrapper.{block_id}.no-isotope{gap:10px}.eb-gallery-img-wrapper.{block_id}.grid .eb-gallery-img-content{width:calc((100% / 2) - 5px)}.eb-gallery-img-wrapper.{block_id}.masonry .eb-gallery-img-content{margin-bottom:10px}.eb-gallery-img-wrapper.{block_id}.enable-isotope .grid-sizer,.eb-gallery-img-wrapper.{block_id}.enable-isotope .eb-gallery-img-content{margin:calc(10px / 2);width:calc(100% / 2 - 10px)}.eb-gallery-img-wrapper.{block_id}.enable-isotope .eb-gallery-img-content.wide{margin:calc(10px / 2);width:calc(100% *2/ 2 - 10px)}.eb-gallery-img-wrapper.{block_id}.preset-3 .eb-gallery-link-wrapper .eb-img-gallery-actions::before{top:calc(-0px * 2);height:calc(0px * 2)}.eb-gallery-img-wrapper.{block_id}.preset-3 .eb-gallery-link-wrapper .eb-img-gallery-actions::after{bottom:0;left:calc(-0px * 2);width:calc(0px * 2)}.eb-gallery-img-wrapper.{block_id}.eb-filterable-img-gallery .eb-gallery-img-content{margin:calc(10px / 2);width:calc(95% / 2 - 10px)}","mobile":".eb-gallery-img-wrapper.{block_id}.no-isotope{gap:10px}.eb-gallery-img-wrapper.{block_id}.grid .eb-gallery-img-content{width:calc((100% / 1) - 0px)}.eb-gallery-img-wrapper.{block_id}.masonry .eb-gallery-img-content{margin-bottom:10px}.eb-gallery-img-wrapper.{block_id}.enable-isotope .grid-sizer,.eb-gallery-img-wrapper.{block_id}.enable-isotope .eb-gallery-img-content{margin:calc(10px / 2);width:calc(100% / 1 - 10px)}.eb-gallery-img-wrapper.{block_id}.enable-isotope .eb-gallery-img-content.wide{margin:calc(10px / 2);width:calc(100% *2/ 2 - 10px)}.eb-gallery-img-wrapper.{block_id}.preset-3 .eb-gallery-link-wrapper .eb-img-gallery-actions::before{top:calc(-0px * 2);height:calc(0px * 2)}.eb-gallery-img-wrapper.{block_id}.preset-3 .eb-gallery-link-wrapper .eb-img-gallery-actions::after{bottom:0;left:calc(-0px * 2);width:calc(0px * 2)}.eb-gallery-img-wrapper.{block_id}.eb-filterable-img-gallery .eb-gallery-img-content{margin:calc(10px / 2);width:calc(99.99% / 1 - 10px)}"}

    block_meta = {
        viewport: css.replace("{block_id}", block_id)
        for viewport, css in block_meta_template.items()
    }

    common_styles = {
        "desktop": (
            f".eb-parent-{block_id}{{display:block}}"
            f".root-{block_id}{{position:relative}}"
        ),
        "tab": f".eb-parent-{block_id}{{display:block}}",
        "mobile": f".eb-parent-{block_id}{{display:block}}",
    }

    filter_items = [
        {"value": value, "label": label}
        for label, value in filters
    ]

    attributes = {
        **ESSENTIAL_BLOCKS_V2_DEFAULTS,
        "blockId": block_id,
        "sources": sources,
        "enableFilter": True,
        "filterItems": filter_items,
        "defaultFilter": "*",
        "enableIsotope": True,
        "version": "v2",
        "blockMeta": block_meta,
        "commonStyles": common_styles,
    }

    attribute_order = ['blockId', 'blockMeta', 'sources', 'captionColor', 'captionBGColor', 'overlayColor', 'enableFilter', 'filterItems', 'defaultFilter', 'enableIsotope', 'descriptionBGColor', 'iconColor', 'contentAlign', 'filterWrapperBGColor', 'version', 'filterTypoFontSource', 'filterTypoTextTransform', 'wrpMarginTop', 'wrpMarginRight', 'wrpMarginBottom', 'wrpMarginLeft', 'wrpPaddingTop', 'wrpPaddingRight', 'wrpPaddingBottom', 'wrpPaddingLeft', 'captionPaddingisLinked', 'captionPaddingTop', 'captionPaddingRight', 'captionPaddingBottom', 'captionPaddingLeft', 'imgBorderShadowRds_Top', 'imgBorderShadowRds_Right', 'imgBorderShadowRds_Bottom', 'imgBorderShadowRds_Left', 'filterPaddingTop', 'filterPaddingBottom', 'filterWrapBSborderColor', 'filterWrapBSBdr_Top', 'filterWrapBSBdr_Right', 'filterWrapBSBdr_Bottom', 'filterWrapBSBdr_Left', 'filterWrapBSRds_Top', 'filterWrapBSRds_Right', 'filterWrapBSRds_Bottom', 'filterWrapBSRds_Left', 'filterBorderShadowborderColor', 'filterBorderShadowBdr_Top', 'filterBorderShadowBdr_Right', 'filterBorderShadowBdr_Bottom', 'filterBorderShadowBdr_Left', 'filterBorderShadowHborderColor', 'filterBorderShadowRds_Top', 'filterBorderShadowRds_Right', 'filterBorderShadowRds_Bottom', 'filterBorderShadowRds_Left', 'overlayPaddingTop', 'overlayPaddingRight', 'overlayPaddingBottom', 'overlayPaddingLeft', 'contentMarginTop', 'contentMarginRight', 'contentMarginBottom', 'contentMarginLeft', 'contentPaddingTop', 'contentPaddingRight', 'contentPaddingBottom', 'contentPaddingLeft', 'contentBorderShadowborderColor', 'contentBorderShadowRds_Top', 'contentBorderShadowRds_Right', 'contentBorderShadowRds_Bottom', 'contentBorderShadowRds_Left', 'iconBorderShadowborderColor', 'iconBorderShadowRds_Top', 'iconBorderShadowRds_Right', 'iconBorderShadowRds_Bottom', 'iconBorderShadowRds_Left', 'loadmoreBtnText', 'commonStyles']

    if set(attributes) != set(attribute_order):
        missing = set(attribute_order) - set(attributes)
        extra = set(attributes) - set(attribute_order)
        raise ValueError(
            "Filterable Gallery attribute-order mismatch: "
            f"missing={sorted(missing)!r}, extra={sorted(extra)!r}"
        )

    attributes = {
        key: attributes[key]
        for key in attribute_order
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
        f'{ESSENTIAL_BLOCKS_NOT_FOUND_HTML}'
        f'</div>'
        f'</div>\n'
        f'<!-- /wp:essential-blocks/image-gallery -->'
    )

