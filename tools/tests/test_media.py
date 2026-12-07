import json
from pathlib import Path

import pytest

from foe_converter.media import (
    MediaManifestError,
    MediaNotFoundError,
    MediaResolver,
    load_media_manifest,
)


REAL_MANIFEST = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "foe_media_manifest.json"
)


def _manifest():
    return {
        "schema_version": 1,
        "site": {
            "url": "https://harryhilton.com",
            "uploads_url": "https://harryhilton.com/wp-content/uploads",
        },
        "media": {
            "FOE/Camelot-Pendragon/IMG_1574.webp": {
                "attachment_id": 52295,
                "canonical_path": "FOE/Camelot-Pendragon/IMG_1574.webp",
                "canonical_url": (
                    "https://harryhilton.com/wp-content/uploads/"
                    "FOE/Camelot-Pendragon/IMG_1574.webp"
                ),
                "mime_type": "image/webp",
                "title": "IMG_1574",
                "alt_text": "Example FoE screenshot.",
                "caption": None,
                "width": 2388,
                "height": 1668,
                "sizes": {
                    "medium": {
                        "width": 300,
                        "height": 210,
                        "url": (
                            "https://harryhilton.com/wp-content/uploads/"
                            "FOE/Camelot-Pendragon/IMG_1574-300x210.webp"
                        ),
                    }
                },
            }
        },
    }


def test_load_and_resolve_exact_path(tmp_path):
    path = tmp_path / "media.json"
    path.write_text(json.dumps(_manifest()), encoding="utf-8")

    manifest = load_media_manifest(path)
    asset = MediaResolver(manifest).resolve(
        "FOE/Camelot-Pendragon/IMG_1574.webp"
    )

    assert asset.attachment_id == 52295
    assert asset.alt_text == "Example FoE screenshot."
    assert asset.sizes["medium"].width == 300


def test_resolver_does_not_fuzzy_match(tmp_path):
    path = tmp_path / "media.json"
    path.write_text(json.dumps(_manifest()), encoding="utf-8")

    resolver = MediaResolver(load_media_manifest(path))

    with pytest.raises(MediaNotFoundError):
        resolver.resolve("IMG_1574.webp")


def test_rejects_mismatched_canonical_path(tmp_path):
    data = _manifest()
    data["media"]["FOE/Camelot-Pendragon/IMG_1574.webp"][
        "canonical_path"
    ] = "FOE/Other/IMG_1574.webp"

    path = tmp_path / "media.json"
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(MediaManifestError):
        load_media_manifest(path)


def test_real_foe_manifest():
    manifest = load_media_manifest(REAL_MANIFEST)

    assert manifest.schema_version == 1
    assert manifest.site_url == "https://harryhilton.com"
    assert manifest.uploads_url == "https://harryhilton.com/wp-content/uploads"
    assert manifest.media

    for canonical_path, asset in manifest.media.items():
        assert canonical_path == asset.canonical_path
        assert asset.attachment_id > 0
        assert asset.canonical_url
        assert asset.canonical_url.startswith(manifest.uploads_url + "/")



def test_real_foe_manifest_resolves_known_asset():
    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))

    asset = resolver.resolve(
        "FOE/Camelot-Pendragon/IMG_1574.webp"
    )

    assert asset.attachment_id == 52295
    assert asset.canonical_path == (
        "FOE/Camelot-Pendragon/IMG_1574.webp"
    )
    assert asset.canonical_url == (
        "https://harryhilton.com/wp-content/uploads/"
        "FOE/Camelot-Pendragon/IMG_1574.webp"
    )
    assert asset.alt_text == (
        "Building Management screen for Ascended Sword in the Lake, "
        "showing required upgrade items and matching items in inventory."
    )
    assert asset.width == 2388
    assert asset.height == 1668


def test_real_foe_manifest_sizes_are_valid():
    manifest = load_media_manifest(REAL_MANIFEST)

    for asset in manifest.media.values():
        for size in asset.sizes.values():
            assert size.width > 0
            assert size.height > 0
            assert size.url.startswith("https://")


def test_same_filename_in_different_folders_stays_distinct():
    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))

    interface = resolver.resolve(
        "FOE/Interface/IMG_1595.webp"
    )
    unused = resolver.resolve(
        "FOE/Unused-evidence/IMG_1595.webp"
    )

    assert interface.attachment_id != unused.attachment_id
    assert interface.canonical_path != unused.canonical_path
