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