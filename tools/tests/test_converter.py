from pathlib import Path

from foe_converter import Converter
from foe_converter.media import MediaResolver, load_media_manifest


REAL_MANIFEST = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "foe_media_manifest.json"
)


def test_converter_creates_columns():
    source = """:::functions
:::function CITY
## City
Text
:::
:::function INVENTORY
## Inventory
Text
:::
:::
"""
    result = Converter().convert(source)
    assert not result.has_errors
    assert "wp:columns" in result.output
    assert "guide-function-label" in result.output


def test_mermaid_routes_become_lightboxes_and_script_is_emitted_once():
    source = """:::functions
:::function CITY
## City
```mermaid
flowchart TD
CITY --> BUILD
```
:::
:::function INVENTORY
## Inventory
```mermaid
flowchart TD
INVENTORY --> HAMMER
```
:::
:::
"""
    result = Converter().convert(source)
    assert not result.has_errors
    assert result.output.count('class="guide-route ') == 2
    assert 'guide-route-city' in result.output
    assert 'guide-route-inventory' in result.output
    assert result.output.count('<script>') == 1
    assert 'language-mermaid' not in result.output
    assert 'Enlarge City route' in result.output
    assert 'Enlarge Inventory route' in result.output


def _block_events(output: str):
    import re

    pattern = re.compile(r"<!--\s*(/?)wp:([a-z0-9-]+)(?:\s+\{.*?\})?\s*(/?)-->")
    return [(bool(match.group(1)), match.group(2), bool(match.group(3))) for match in pattern.finditer(output)]


def _assert_balanced_blocks(output: str):
    stack: list[str] = []
    for is_close, name, is_self_closing in _block_events(output):
        if is_self_closing:
            continue
        if is_close:
            assert stack, f"Unexpected closing block: {name}"
            assert stack.pop() == name, f"Mismatched closing block: {name}"
        else:
            stack.append(name)
    assert stack == [], f"Unclosed blocks: {stack}"


def test_semantic_components_use_balanced_gutenberg_blocks():
    source = """:::functions
:::function CITY
## City
Text
```mermaid
flowchart TD
CITY --> BUILD
```
> [!NOTE]
> City note.
:::
:::function INVENTORY
## Inventory
Text
:::
:::

:::decision
## Decide
- **USE NOW** - act now.
- **KEEP** - retain it.
:::

:::progression
:::step Building Management
### Identify
Text
:::
:::step Decision
### Decide
Text
:::
:::
"""
    result = Converter().convert(source)
    assert not result.has_errors
    _assert_balanced_blocks(result.output)
    assert '<!-- wp:column {"className":"guide-function"} -->' in result.output
    assert '<!-- wp:group {"tagName":"section","className":"guide-decision"' in result.output
    assert '<!-- wp:essential-blocks/timeline ' in result.output
    assert result.output.count('class="eb-timeline-item"') == 2


def test_plain_semantic_wrappers_do_not_contain_gutenberg_blocks():
    source = """:::decision
## Decide
Text
:::
:::progression
:::step One
### First
Text
:::
:::step Two
### Second
Text
:::
:::
"""
    result = Converter().convert(source)
    assert not result.has_errors
    assert '<section class="guide-decision">' not in result.output
    assert '<section class="guide-progression"' not in result.output
    assert '<article class="guide-progression-step">' not in result.output
    assert '<section class="wp-block-group guide-decision">' in result.output
    assert '<!-- wp:essential-blocks/timeline ' in result.output
    assert '<div class="wp-block-essential-blocks-timeline root-' in result.output


def test_function_and_step_labels_are_core_paragraph_blocks():
    source = """:::functions
:::function BUILDING MANAGEMENT
## Building Management
Text
:::
:::function CITY
## City
Text
:::
:::
:::progression
:::step Inventory
### Compare
Text
:::
:::step Decision
### Decide
Text
:::
:::
"""
    result = Converter().convert(source)
    assert not result.has_errors
    assert '<!-- wp:paragraph {"className":"guide-function-label"} -->' in result.output
    assert '"date":"Inventory"' in result.output


def test_decision_renders_four_compact_choices_without_list_markup():
    source = """:::decision
## What do I want to do?
Intro.
- **USE NOW** – act now.
- **KEEP** – retain it.
- **UNDECIDED** – wait.
- **SAVE FOR FUTURE** – retain for later.
> [!IMPORTANT]
> Decide deliberately.
:::
"""
    result = Converter().convert(source)
    assert not result.has_errors
    assert result.output.count('guide-decision-choice') >= 8  # attributes + elements
    assert 'guide-decision-choices' in result.output
    for label in ('USE NOW', 'KEEP', 'UNDECIDED', 'SAVE FOR FUTURE'):
        assert label in result.output
    assert '<!-- wp:list' not in result.output
    assert 'guide-callout-important' in result.output


def test_progression_renders_ordered_path_with_labels_titles_and_markers():
    source = """:::progression
## Progression Path
:::step Building Management
### Identify the opportunity
Text.
:::
:::step Decision
### Decide what to do
Text.
:::
:::
"""
    result = Converter().convert(source)
    assert not result.has_errors
    assert '<!-- wp:essential-blocks/timeline ' in result.output
    assert result.output.count('class="eb-timeline-item"') == 2
    assert '<span class="eb-timeline-dot-icon">1</span>' in result.output
    assert '<span class="eb-timeline-dot-icon">2</span>' in result.output
    assert 'Building Management' in result.output
    assert 'Identify the opportunity' in result.output
    assert 'Decision' in result.output
    assert 'Decide what to do' in result.output
    _assert_balanced_blocks(result.output)


def test_slider_renders_essential_blocks_image_slider():
    source = """:::slider
![[FOE/Yukitomo/IMG_1561.webp]]
![[FOE/Yukitomo/IMG_1562.webp]]
:::
"""

    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))
    result = Converter(media_resolver=resolver).convert(source)

    assert not result.has_errors
    assert "<!-- wp:essential-blocks/slider " in result.output
    assert '"autoplaySpeed":5000' in result.output
    assert '"speed":3000' in result.output
    assert "eb-slider-type-image" in result.output
    assert "IMG_1561.webp" in result.output
    assert "IMG_1562.webp" in result.output
    assert '"showLightbox":true' in result.output
    assert 'data-lightbox="true"' in result.output


def test_image_comparison_resolves_real_pair_2_media():
    source = """:::image-comparison
![[FOE/Building-Management/IMG_1632.webp]]
![[FOE/Building-Management/S0002.webp]]
:::
"""

    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))
    result = Converter(media_resolver=resolver).convert(source)

    assert not result.has_errors
    assert "<!-- wp:essential-blocks/image-comparison " in result.output
    assert '"leftImageId":52386' in result.output
    assert '"rightImageId":52385' in result.output
    assert "FOE/Building-Management/IMG_1632.webp" in result.output
    assert "FOE/Building-Management/S0002.webp" in result.output
    assert 'data-vertical-mode="false"' in result.output
    assert 'data-hover="true"' in result.output
    assert 'data-show-label="false"' in result.output
    assert 'data-slider-position="50"' in result.output
    assert 'data-line-width="4"' in result.output
    assert 'data-handle="false"' in result.output
    assert "<!-- /wp:essential-blocks/image-comparison -->" in result.output


def test_decision_precedes_progression_and_components_are_separate_groups():
    source = """:::decision
## Decide
- **USE NOW** - act now.
- **KEEP** - retain it.
:::
:::progression
## Progression Path
:::step One
### First
Text.
:::
:::step Two
### Second
Text.
:::
:::
"""
    result = Converter().convert(source)
    assert not result.has_errors
    assert result.output.index('guide-decision') < result.output.index('wp:essential-blocks/timeline')
    _assert_balanced_blocks(result.output)


def test_filterable_gallery_groups_images_by_parent_folder():
    resolver = MediaResolver(load_media_manifest(REAL_MANIFEST))

    source = """:::filterable-gallery group-by=folder
![[FOE/Camelot-Pendragon/IMG_1582.webp]]
![[FOE/Yukitomo/IMG_1563.webp]]
![[FOE/Pagan-harvest/IMG_1597.webp]]
:::
"""

    result = Converter(media_resolver=resolver).convert(source)

    assert not result.has_errors
    assert "<!-- wp:essential-blocks/image-gallery " in result.output
    assert "Camelot-Pendragon" in result.output
    assert "Yukitomo" in result.output
    assert "Pagan-harvest" in result.output
    assert "<figure>" not in result.output
    assert result.output.count(
        'class="eb-gallery-img-content'
    ) == 3
