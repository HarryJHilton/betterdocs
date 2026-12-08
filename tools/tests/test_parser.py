from foe_converter.parser import parse_document
from foe_converter.validation import validate


def test_valid_functions_and_progression():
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
:::progression
:::step First
### One
Text
:::
:::step Second
### Two
Text
:::
:::
"""
    root, diagnostics = parse_document(source)
    diagnostics.extend(validate(root))
    assert diagnostics == []


def test_function_outside_functions_is_error():
    root, diagnostics = parse_document(":::function CITY\n## City\n:::\n")
    diagnostics.extend(validate(root))
    assert any(item.level == "error" for item in diagnostics)

def test_slider_container_is_parsed():
    source = """:::slider
![[FOE/Yukitomo/IMG_1561.webp]]
![[FOE/Yukitomo/IMG_1562.webp]]
:::"""

    root, diagnostics = parse_document(source)

    assert diagnostics == []
    assert len(root.children) == 1

    slider = root.children[0]
    assert slider.kind == "slider"
    assert slider.children[0].lines == [
        "![[FOE/Yukitomo/IMG_1561.webp]]",
        "![[FOE/Yukitomo/IMG_1562.webp]]",
    ]
    
def test_filterable_gallery_group_by_folder_is_parsed():
    source = """:::filterable-gallery group-by=folder
![[FOE/Camelot-Pendragon/IMG_1582.webp]]
![[FOE/Yukitomo/IMG_1563.webp]]
![[FOE/Pagan-harvest/IMG_1597.webp]]
:::"""

    root, diagnostics = parse_document(source)

    assert diagnostics == []
    assert len(root.children) == 1

    gallery = root.children[0]
    assert gallery.kind == "filterable-gallery"
    assert gallery.argument == "group-by=folder"
    assert gallery.children[0].lines == [
        "![[FOE/Camelot-Pendragon/IMG_1582.webp]]",
        "![[FOE/Yukitomo/IMG_1563.webp]]",
        "![[FOE/Pagan-harvest/IMG_1597.webp]]",
    ]

def test_hotspot_outside_image_hotspots_is_error():
    source = """:::hotspot x=15 y=33 marker=text text="A"
## TEST

Tooltip text.
:::"""

    root, diagnostics = parse_document(source)
    diagnostics.extend(validate(root))

    assert any(
        item.level == "error"
        and item.message == "hotspot must be inside image-hotspots"
        for item in diagnostics
    )


def test_image_hotspots_requires_at_least_one_hotspot():
    source = """:::image-hotspots
![[FOE/Interface/IMG_1559.webp]]
:::"""

    root, diagnostics = parse_document(source)
    diagnostics.extend(validate(root))

    assert any(
        item.level == "error"
        and item.message == "image-hotspots requires at least one hotspot"
        for item in diagnostics
    )


def test_hotspot_requires_valid_coordinates():
    source = """:::image-hotspots
![[FOE/Interface/IMG_1559.webp]]

:::hotspot x=101 y=-1 marker=text text="A"
## TEST

Tooltip text.
:::
:::"""

    root, diagnostics = parse_document(source)
    diagnostics.extend(validate(root))

    messages = [item.message for item in diagnostics if item.level == "error"]

    assert "hotspot x must be between 0 and 100" in messages
    assert "hotspot y must be between 0 and 100" in messages


def test_hotspot_icon_marker_requires_icon():
    source = """:::image-hotspots
![[FOE/Interface/IMG_1559.webp]]

:::hotspot x=15 y=33 marker=icon
## TEST

Tooltip text.
:::
:::"""

    root, diagnostics = parse_document(source)
    diagnostics.extend(validate(root))

    assert any(
        item.level == "error"
        and item.message == "icon hotspot requires icon"
        for item in diagnostics
    )


def test_hotspot_text_marker_requires_text():
    source = """:::image-hotspots
![[FOE/Interface/IMG_1559.webp]]

:::hotspot x=15 y=33 marker=text
## TEST

Tooltip text.
:::
:::"""

    root, diagnostics = parse_document(source)
    diagnostics.extend(validate(root))

    assert any(
        item.level == "error"
        and item.message == "text hotspot requires text"
        for item in diagnostics
    )


def test_hotspot_rejects_unknown_marker_type():
    source = """:::image-hotspots
![[FOE/Interface/IMG_1559.webp]]

:::hotspot x=15 y=33 marker=dot
## TEST

Tooltip text.
:::
:::"""

    root, diagnostics = parse_document(source)
    diagnostics.extend(validate(root))

    assert any(
        item.level == "error"
        and item.message == "unsupported hotspot marker type: dot"
        for item in diagnostics
    )


def test_hotspot_requires_heading_and_tooltip_content():
    source = """:::image-hotspots
![[FOE/Interface/IMG_1559.webp]]

:::hotspot x=15 y=33 marker=text text="A"
:::
:::"""

    root, diagnostics = parse_document(source)
    diagnostics.extend(validate(root))

    messages = [item.message for item in diagnostics]

    assert "hotspot requires a tooltip heading" in messages
    assert "hotspot requires tooltip content" in messages
