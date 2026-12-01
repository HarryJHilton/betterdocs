from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse


class MediaManifestError(ValueError):
    """Raised when a media manifest is invalid or unsupported."""


class MediaNotFoundError(KeyError):
    """Raised when an exact canonical media path is not present."""


@dataclass(frozen=True, slots=True)
class MediaSize:
    width: int
    height: int
    url: str


@dataclass(frozen=True, slots=True)
class MediaAsset:
    attachment_id: int
    canonical_path: str
    canonical_url: str
    mime_type: str
    title: str
    alt_text: str
    caption: str | None
    width: int
    height: int
    sizes: Mapping[str, MediaSize]


@dataclass(frozen=True, slots=True)
class MediaManifest:
    schema_version: int
    site_url: str
    uploads_url: str
    media: Mapping[str, MediaAsset]


def _absolute_url(value: object, field: str) -> str:
    if not isinstance(value, str) or not value:
        raise MediaManifestError(f"{field} must be a non-empty URL")

    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise MediaManifestError(f"{field} must be an absolute HTTP(S) URL")

    return value


def _positive_int(value: object, field: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise MediaManifestError(f"{field} must be a positive integer")

    return value


def _load_size(name: str, data: object) -> MediaSize:
    if not isinstance(data, dict):
        raise MediaManifestError(f"media size {name!r} must be an object")

    return MediaSize(
        width=_positive_int(data.get("width"), f"{name}.width"),
        height=_positive_int(data.get("height"), f"{name}.height"),
        url=_absolute_url(data.get("url"), f"{name}.url"),
    )


def _load_asset(key: str, data: object) -> MediaAsset:
    if not isinstance(data, dict):
        raise MediaManifestError(f"media entry {key!r} must be an object")

    canonical_path = data.get("canonical_path")
    if not isinstance(canonical_path, str) or not canonical_path:
        raise MediaManifestError(f"media entry {key!r} has no canonical_path")

    if key != canonical_path:
        raise MediaManifestError(
            f"media key {key!r} does not match canonical_path {canonical_path!r}"
        )

    alt_text = data.get("alt_text")
    if alt_text is None:
        alt_text = ""
    if not isinstance(alt_text, str):
        raise MediaManifestError(f"media entry {key!r} has invalid alt_text")

    caption = data.get("caption")
    if caption is not None and not isinstance(caption, str):
        raise MediaManifestError(f"media entry {key!r} has an invalid caption")

    mime_type = data.get("mime_type")
    if not isinstance(mime_type, str) or not mime_type:
        raise MediaManifestError(f"media entry {key!r} has no mime_type")

    title = data.get("title")
    if not isinstance(title, str):
        raise MediaManifestError(f"media entry {key!r} has an invalid title")

    sizes_data = data.get("sizes", {})
    if not isinstance(sizes_data, dict):
        raise MediaManifestError(f"media entry {key!r} sizes must be an object")

    sizes = {
        name: _load_size(name, value)
        for name, value in sizes_data.items()
    }

    return MediaAsset(
        attachment_id=_positive_int(
            data.get("attachment_id"), f"{key}.attachment_id"
        ),
        canonical_path=canonical_path,
        canonical_url=_absolute_url(
            data.get("canonical_url"), f"{key}.canonical_url"
        ),
        mime_type=mime_type,
        title=title,
        alt_text=alt_text,
        caption=caption,
        width=_positive_int(data.get("width"), f"{key}.width"),
        height=_positive_int(data.get("height"), f"{key}.height"),
        sizes=sizes,
    )


def load_media_manifest(path: Path) -> MediaManifest:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise MediaManifestError(f"Unable to load media manifest: {exc}") from exc

    if not isinstance(raw, dict):
        raise MediaManifestError("media manifest root must be an object")

    schema_version = raw.get("schema_version")
    if schema_version != 1:
        raise MediaManifestError(
            f"Unsupported media manifest schema version: {schema_version!r}"
        )

    site = raw.get("site")
    if not isinstance(site, dict):
        raise MediaManifestError("media manifest site must be an object")

    media_data = raw.get("media")
    if not isinstance(media_data, dict):
        raise MediaManifestError("media manifest media must be an object")

    media = {
        key: _load_asset(key, value)
        for key, value in media_data.items()
    }

    return MediaManifest(
        schema_version=1,
        site_url=_absolute_url(site.get("url"), "site.url"),
        uploads_url=_absolute_url(site.get("uploads_url"), "site.uploads_url"),
        media=media,
    )


class MediaResolver:
    def __init__(self, manifest: MediaManifest):
        self.manifest = manifest

    def resolve(self, canonical_path: str) -> MediaAsset:
        try:
            return self.manifest.media[canonical_path]
        except KeyError as exc:
            raise MediaNotFoundError(canonical_path) from exc
