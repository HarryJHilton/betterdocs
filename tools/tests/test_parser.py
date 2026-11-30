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
