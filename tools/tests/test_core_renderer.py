from foe_converter.renderers.core import render_markdown, resolve_wikilinks


def test_core_gutenberg_blocks():
    output = render_markdown([
        "## Heading",
        "",
        "A **strong** paragraph.",
        "",
        "- one",
        "- two",
    ])
    assert '<!-- wp:heading {"level":2} -->' in output
    assert "<strong>strong</strong>" in output
    assert "<!-- wp:list -->" in output
    assert '<pre class="foe-source-placeholder">' not in output



def test_bom_prefixed_h1_renders_as_heading():
    output = render_markdown([
        "\ufeff# Updated Building Management System: A Practical User Guide",
    ])

    assert '<!-- wp:heading {"level":1} -->' in output
    assert "<h1>Updated Building Management System: A Practical User Guide</h1>" in output
    assert "\ufeff" not in output
    assert "<p># Updated Building Management System" not in output

def test_wikilink_uses_betterdocs_mapping():
    output = resolve_wikilinks(
        "See [[Great Buildings Prestige|Prestige guide]].",
        {"Great Buildings Prestige": "great-buildings-prestige"},
    )
    assert "[Prestige guide](https://harryhilton.com/docs/great-buildings-prestige/)" in output


def test_unmapped_wikilink_remains_a_link():
    output = resolve_wikilinks("See [[Camelot Set]].")
    assert "[Camelot Set](https://harryhilton.com/docs/camelot-set/)" in output


def test_obsidian_callout_becomes_custom_html_block():
    output = render_markdown([
        "> [!IMPORTANT]",
        "> **Available** does not mean use it.",
    ])
    assert "<!-- wp:html -->" in output
    assert "guide-callout-important" in output
    assert "<strong>Available</strong>" in output


def test_unknown_callout_safely_falls_back_to_note():
    output = render_markdown(["> [!CUSTOM]", "> Content"])
    assert "guide-callout-note" in output
    assert "Content" in output
def test_markdown_table_becomes_gutenberg_table():
    output = render_markdown([
        "| Building | Status |",
        "|---|---|",
        "| Camelot | Available |",
        "| Pendragon | Future |",
    ])

    assert "<!-- wp:table -->" in output
    assert '<figure class="wp-block-table">' in output
    assert "<table>" in output
    assert "<thead>" in output
    assert "<tbody>" in output
    assert "<th>Building</th>" in output
    assert "<td>Camelot</td>" in output
    assert "</figure>" in output
    assert "<!-- /wp:table -->" in output


def test_obsidian_image_becomes_core_image_block():
    from pathlib import Path

    from foe_converter.media import MediaResolver, load_media_manifest

    manifest_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "foe_media_manifest.json"
    )
    resolver = MediaResolver(load_media_manifest(manifest_path))

    output = render_markdown(
        ["![[FOE/Camelot-Pendragon/IMG_1574.webp]]"],
        media_resolver=resolver,
    )

    assert "<!-- wp:image" in output
    assert 'class="wp-block-image' in output
    assert "wp-image-52295" in output

    assert (
        'src="https://harryhilton.com/wp-content/uploads/'
        'FOE/Camelot-Pendragon/IMG_1574.webp"'
    ) in output

    assert (
        'alt="Building Management screen for Ascended Sword in the Lake, '
        'showing required upgrade items and matching items in inventory."'
    ) in output
