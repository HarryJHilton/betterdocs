from foe_converter.cli import main


def test_cli_converts_filterable_gallery_with_media_manifest(
    tmp_path,
    monkeypatch,
):
    source = tmp_path / "gallery.md"
    destination = tmp_path / "gallery.html"

    source.write_text(
        """:::filterable-gallery group-by=folder
![[FOE/Camelot-Pendragon/IMG_1582.webp]]
![[FOE/Yukitomo/IMG_1563.webp]]
![[FOE/Pagan-harvest/IMG_1597.webp]]
:::
""",
        encoding="utf-8",
    )

    monkeypatch.setattr(
        "sys.argv",
        [
            "foe-convert",
            str(source),
            str(destination),
        ],
    )

    assert main() == 0

    output = destination.read_text(encoding="utf-8")

    assert "<!-- wp:essential-blocks/image-gallery " in output
    assert "Camelot-Pendragon" in output
    assert "Yukitomo" in output
    assert "Pagan-harvest" in output