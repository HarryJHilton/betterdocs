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
