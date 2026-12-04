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
    