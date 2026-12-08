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
    

def test_image_hotspots_single_hotspot_is_parsed():
    source = """:::image-hotspots
![[FOE/Interface/IMG_1559.webp]]

:::hotspot x=15 y=33 marker=icon icon="fab fa-blackberry"
## EXAMINE

Examine your city.
:::
:::"""

    root, diagnostics = parse_document(source)

    assert diagnostics == []
    assert len(root.children) == 1

    image_hotspots = root.children[0]
    assert image_hotspots.kind == "image-hotspots"

    assert image_hotspots.children[0].kind == "markdown"
    assert image_hotspots.children[0].lines == [
        "![[FOE/Interface/IMG_1559.webp]]",
        "",
    ]

    assert len(image_hotspots.children) == 2

    hotspot = image_hotspots.children[1]
    assert hotspot.kind == "hotspot"
    assert hotspot.argument == 'x=15 y=33 marker=icon icon="fab fa-blackberry"'
    assert hotspot.children[0].lines == [
        "## EXAMINE",
        "",
        "Examine your city.",
    ]


def test_image_hotspots_multiple_hotspots_preserve_source_order():
    source = """:::image-hotspots
![[FOE/Interface/IMG_1559.webp]]

:::hotspot x=15 y=33 marker=icon icon="fab fa-blackberry"
## EXAMINE

Examine your city.
:::

:::hotspot x=86 y=32 marker=text text="£££"
## SELL

Sell a property.
:::
:::"""

    root, diagnostics = parse_document(source)

    assert diagnostics == []
    assert len(root.children) == 1

    image_hotspots = root.children[0]
    assert image_hotspots.kind == "image-hotspots"

    hotspots = [
        child for child in image_hotspots.children
        if child.kind == "hotspot"
    ]

    assert len(hotspots) == 2
    assert hotspots[0].argument == 'x=15 y=33 marker=icon icon="fab fa-blackberry"'
    assert hotspots[0].children[0].lines[0] == "## EXAMINE"
    assert hotspots[1].argument == 'x=86 y=32 marker=text text="£££"'
    assert hotspots[1].children[0].lines[0] == "## SELL"