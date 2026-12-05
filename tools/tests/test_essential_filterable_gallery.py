from pathlib import Path

from foe_converter.media import MediaResolver, load_media_manifest

from foe_converter.renderers.essential_filterable_gallery import (
    _filter_value,
    _folder_label,
    _group_by_folder,
    _build_sources,
)

REAL_MANIFEST = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "foe_media_manifest.json"
)


def test_folder_labels_are_exact_and_values_are_slugged():
    assert (
        _folder_label("FOE/Camelot-Pendragon/IMG_1582.webp")
        == "Camelot-Pendragon"
    )
    assert _folder_label("FOE/Yukitomo/IMG_1563.webp") == "Yukitomo"
    assert (
        _folder_label("FOE/Pagan-harvest/IMG_1597.webp")
        == "Pagan-harvest"
    )

    assert _filter_value("Camelot-Pendragon") == "camelot-pendragon"
    assert _filter_value("Yukitomo") == "yukitomo"
    assert _filter_value("Pagan-harvest") == "pagan-harvest"


def test_group_by_folder_preserves_image_and_filter_order():
    paths = [
        "FOE/Yukitomo/IMG_1563.webp",
        "FOE/Camelot-Pendragon/IMG_1582.webp",
        "FOE/Yukitomo/IMG_1567.webp",
        "FOE/Pagan-harvest/IMG_1597.webp",
    ]

    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))
    items, filters = _group_by_folder(paths, resolver)

    assert [item.asset.canonical_path for item in items] == paths

    assert filters == [
        ("Yukitomo", "yukitomo"),
        ("Camelot-Pendragon", "camelot-pendragon"),
        ("Pagan-harvest", "pagan-harvest"),
    ]


def test_group_by_folder_rejects_unused_evidence_as_reader_filter():
    paths = [
        "FOE/Unused-evidence/IMG_1595.webp",
    ]

    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))

    try:
        _group_by_folder(paths, resolver)
    except ValueError as exc:
        assert "Reserved administrative folder" in str(exc)
        assert "FOE/Unused-evidence/IMG_1595.webp" in str(exc)
    else:
        raise AssertionError(
            "Unused-evidence must not become an automatic reader filter"
        )


def test_sources_contain_only_resolved_real_assets():
    paths = [
        "FOE/Camelot-Pendragon/IMG_1582.webp",
        "FOE/Yukitomo/IMG_1563.webp",
        "FOE/Pagan-harvest/IMG_1597.webp",
    ]

    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))
    items, _ = _group_by_folder(paths, resolver)

    sources = _build_sources(items)

    assert len(sources) == len(paths)

    assert [source["id"] for source in sources] == [
        52287,
        52269,
        52264,
    ]

    assert all(
        source["url"].startswith(
            "https://harryhilton.com/wp-content/uploads/"
        )
        for source in sources
    )

    assert not any(
        source["url"].startswith("data:image/svg+xml")
        for source in sources
    )

    assert all(source["alt"].strip() for source in sources)


def test_block_meta_and_common_styles_are_dynamic_for_generated_block():
    import json
    import re

    from foe_converter.converter import Converter

    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))

    source = """:::filterable-gallery group-by=folder
![[FOE/Camelot-Pendragon/IMG_1582.webp]]
![[FOE/Yukitomo/IMG_1563.webp]]
![[FOE/Pagan-harvest/IMG_1597.webp]]
:::
"""

    result = Converter(media_resolver=resolver).convert(source)

    match = re.search(
        r'<!-- wp:essential-blocks/image-gallery (\{.*?\}) -->',
        result.output,
        re.DOTALL,
    )

    assert match is not None

    attrs = json.loads(match.group(1))
    block_id = attrs["blockId"]

    assert "blockMeta" in attrs
    assert "commonStyles" in attrs

    assert set(attrs["blockMeta"]) == {"desktop", "tab", "mobile"}
    assert set(attrs["commonStyles"]) == {"desktop", "tab", "mobile"}

    assert all(
        block_id in attrs["blockMeta"][viewport]
        for viewport in ("desktop", "tab", "mobile")
    )

    desktop = attrs["blockMeta"]["desktop"]
    tab = attrs["blockMeta"]["tab"]
    mobile = attrs["blockMeta"]["mobile"]

    # Essential Blocks v2 Filterable Gallery metadata must contain the
    # substantive responsive rules emitted by the known-valid specimen.
    assert ".no-isotope{gap:10px}" in desktop
    assert ".enable-isotope" in desktop
    assert ".eb-img-gallery-filter-wrapper" in desktop
    assert ".eb-img-gallery-filter-item" in desktop
    assert ".eb-filterable-img-gallery" in desktop

    assert ".no-isotope{gap:10px}" in tab
    assert ".enable-isotope" in tab
    assert ".eb-filterable-img-gallery" in tab

    assert ".no-isotope{gap:10px}" in mobile
    assert ".enable-isotope" in mobile
    assert ".eb-filterable-img-gallery" in mobile


    assert all(
        block_id in attrs["commonStyles"][viewport]
        for viewport in ("desktop", "tab", "mobile")
    )

    assert "eb-image-gallery-9trkh" not in json.dumps(attrs["blockMeta"])
    assert "eb-image-gallery-9trkh" not in json.dumps(attrs["commonStyles"])


def test_rendered_filterable_gallery_does_not_emit_duplicate_figure_markup():
    from foe_converter.converter import Converter

    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))

    source = """:::filterable-gallery group-by=folder
![[FOE/Camelot-Pendragon/IMG_1582.webp]]
![[FOE/Yukitomo/IMG_1563.webp]]
![[FOE/Pagan-harvest/IMG_1597.webp]]
:::
"""

    result = Converter(media_resolver=resolver).convert(source)

    assert "<figure>" not in result.output
    assert "</figure>" not in result.output

    assert result.output.count('class="eb-gallery-img-content') == 3


def test_filterable_gallery_serialises_essential_blocks_v2_defaults():
    import json
    import re

    from foe_converter.converter import Converter

    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))

    source = """:::filterable-gallery group-by=folder
![[FOE/Camelot-Pendragon/IMG_1582.webp]]
![[FOE/Yukitomo/IMG_1563.webp]]
![[FOE/Pagan-harvest/IMG_1597.webp]]
:::
"""

    result = Converter(media_resolver=resolver).convert(source)

    match = re.search(
        r'<!-- wp:essential-blocks/image-gallery (\{.*?\}) -->',
        result.output,
        re.DOTALL,
    )

    assert match is not None

    attrs = json.loads(match.group(1))

    expected_defaults = {
        "captionBGColor": "var(--eb-global-secondary-color)",
        "captionColor": "var(--eb-global-button-text-color)",
        "captionPaddingBottom": "5",
        "captionPaddingisLinked": False,
        "captionPaddingLeft": "10",
        "captionPaddingRight": "10",
        "captionPaddingTop": "5",
        "contentAlign": "left",
        "contentBorderShadowborderColor": "#DAE0EE",
        "contentBorderShadowRds_Bottom": "0",
        "contentBorderShadowRds_Left": "0",
        "contentBorderShadowRds_Right": "0",
        "contentBorderShadowRds_Top": "0",
        "contentMarginBottom": "0",
        "contentMarginLeft": "0",
        "contentMarginRight": "0",
        "contentMarginTop": "0",
        "contentPaddingBottom": "0",
        "contentPaddingLeft": "0",
        "contentPaddingRight": "0",
        "contentPaddingTop": "0",
        "descriptionBGColor": "",
        "filterBorderShadowBdr_Bottom": "1",
        "filterBorderShadowBdr_Left": "1",
        "filterBorderShadowBdr_Right": "1",
        "filterBorderShadowBdr_Top": "1",
        "filterBorderShadowborderColor": "#A9A9A9",
        "filterBorderShadowHborderColor": "rgba(4,4,4,1)",
        "filterBorderShadowRds_Bottom": "0",
        "filterBorderShadowRds_Left": "0",
        "filterBorderShadowRds_Right": "0",
        "filterBorderShadowRds_Top": "0",
        "filterPaddingBottom": "05",
        "filterPaddingTop": "05",
        "filterTypoFontSource": "custom",
        "filterTypoTextTransform": "uppercase",
        "filterWrapBSBdr_Bottom": "5",
        "filterWrapBSBdr_Left": "5",
        "filterWrapBSBdr_Right": "5",
        "filterWrapBSBdr_Top": "5",
        "filterWrapBSborderColor": "#EFF2F9",
        "filterWrapBSRds_Bottom": "0",
        "filterWrapBSRds_Left": "0",
        "filterWrapBSRds_Right": "0",
        "filterWrapBSRds_Top": "0",
        "filterWrapperBGColor": "",
        "iconBorderShadowborderColor": "#DAE0EE",
        "iconBorderShadowRds_Bottom": "0",
        "iconBorderShadowRds_Left": "0",
        "iconBorderShadowRds_Right": "0",
        "iconBorderShadowRds_Top": "0",
        "iconColor": "#000000",
        "imgBorderShadowRds_Bottom": "0",
        "imgBorderShadowRds_Left": "0",
        "imgBorderShadowRds_Right": "0",
        "imgBorderShadowRds_Top": "0",
        "loadmoreBtnText": "Load More",
        "overlayColor": "#525A66",
        "overlayPaddingBottom": "0",
        "overlayPaddingLeft": "0",
        "overlayPaddingRight": "0",
        "overlayPaddingTop": "0",
        "wrpMarginBottom": "",
        "wrpMarginLeft": "",
        "wrpMarginRight": "",
        "wrpMarginTop": "",
        "wrpPaddingBottom": "",
        "wrpPaddingLeft": "",
        "wrpPaddingRight": "",
        "wrpPaddingTop": ""
    }

    assert len(expected_defaults) == 70

    for key, expected_value in expected_defaults.items():
        assert key in attrs
        assert attrs[key] == expected_value


def test_filterable_gallery_preserves_specimen_attribute_order():
    import json
    import re

    from foe_converter.converter import Converter

    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))

    source = """:::filterable-gallery group-by=folder
![[FOE/Camelot-Pendragon/IMG_1582.webp]]
![[FOE/Yukitomo/IMG_1563.webp]]
![[FOE/Pagan-harvest/IMG_1597.webp]]
:::
"""

    result = Converter(media_resolver=resolver).convert(source)

    match = re.search(
        r'<!-- wp:essential-blocks/image-gallery (\{.*?\}) -->',
        result.output,
        re.DOTALL,
    )

    assert match is not None

    attrs = json.loads(match.group(1))

    expected_order = ['blockId', 'blockMeta', 'sources', 'captionColor', 'captionBGColor', 'overlayColor', 'enableFilter', 'filterItems', 'defaultFilter', 'enableIsotope', 'descriptionBGColor', 'iconColor', 'contentAlign', 'filterWrapperBGColor', 'version', 'filterTypoFontSource', 'filterTypoTextTransform', 'wrpMarginTop', 'wrpMarginRight', 'wrpMarginBottom', 'wrpMarginLeft', 'wrpPaddingTop', 'wrpPaddingRight', 'wrpPaddingBottom', 'wrpPaddingLeft', 'captionPaddingisLinked', 'captionPaddingTop', 'captionPaddingRight', 'captionPaddingBottom', 'captionPaddingLeft', 'imgBorderShadowRds_Top', 'imgBorderShadowRds_Right', 'imgBorderShadowRds_Bottom', 'imgBorderShadowRds_Left', 'filterPaddingTop', 'filterPaddingBottom', 'filterWrapBSborderColor', 'filterWrapBSBdr_Top', 'filterWrapBSBdr_Right', 'filterWrapBSBdr_Bottom', 'filterWrapBSBdr_Left', 'filterWrapBSRds_Top', 'filterWrapBSRds_Right', 'filterWrapBSRds_Bottom', 'filterWrapBSRds_Left', 'filterBorderShadowborderColor', 'filterBorderShadowBdr_Top', 'filterBorderShadowBdr_Right', 'filterBorderShadowBdr_Bottom', 'filterBorderShadowBdr_Left', 'filterBorderShadowHborderColor', 'filterBorderShadowRds_Top', 'filterBorderShadowRds_Right', 'filterBorderShadowRds_Bottom', 'filterBorderShadowRds_Left', 'overlayPaddingTop', 'overlayPaddingRight', 'overlayPaddingBottom', 'overlayPaddingLeft', 'contentMarginTop', 'contentMarginRight', 'contentMarginBottom', 'contentMarginLeft', 'contentPaddingTop', 'contentPaddingRight', 'contentPaddingBottom', 'contentPaddingLeft', 'contentBorderShadowborderColor', 'contentBorderShadowRds_Top', 'contentBorderShadowRds_Right', 'contentBorderShadowRds_Bottom', 'contentBorderShadowRds_Left', 'iconBorderShadowborderColor', 'iconBorderShadowRds_Top', 'iconBorderShadowRds_Right', 'iconBorderShadowRds_Bottom', 'iconBorderShadowRds_Left', 'loadmoreBtnText', 'commonStyles']

    assert len(expected_order) == 79
    assert list(attrs.keys()) == expected_order


def test_filterable_gallery_emits_default_not_found_markup():
    from foe_converter.converter import Converter

    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))

    source = """:::filterable-gallery group-by=folder
![[FOE/Camelot-Pendragon/IMG_1582.webp]]
![[FOE/Yukitomo/IMG_1563.webp]]
![[FOE/Pagan-harvest/IMG_1597.webp]]
:::
"""

    result = Converter(media_resolver=resolver).convert(source)

    assert '<div id="eb-img-gallery-not-found">' in result.output
    assert '<svg width="72" height="73"' in result.output
    assert 'viewBox="0 0 72 73"' in result.output
    assert 'fill-rule="evenodd"' in result.output
    assert 'clip-rule="evenodd"' in result.output
    assert '<p>Image Not Found! Try Again</p>' in result.output

    gallery_end = result.output.index(
        '</div><div id="eb-img-gallery-not-found">'
    )
    block_end = result.output.index(
        '<!-- /wp:essential-blocks/image-gallery -->'
    )

    assert gallery_end < block_end
