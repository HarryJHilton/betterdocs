import re
import unittest
from html import unescape

from foe_converter.renderers.mermaid_lightbox import MermaidRoute, render_mermaid_lightbox


SOURCE = """flowchart TD
  INVENTORY --> HAMMER
  HAMMER --> EXISTING[EXISTING TARGET]
  HAMMER --> UNUSED[UNDEPLOYED OPPORTUNITY]"""


class MermaidLightboxAcceptanceTests(unittest.TestCase):
    def setUp(self):
        self.route = MermaidRoute("Inventory", SOURCE, "inventory")
        self.html = render_mermaid_lightbox(self.route)

    def test_magnifier_is_present_and_unobtrusive(self):
        self.assertIn('class="guide-route-expand"', self.html)
        self.assertIn('title="View larger"', self.html)
        self.assertIn('aria-hidden="true"', self.html)

    def test_magnifier_has_route_specific_accessible_name(self):
        self.assertIn('aria-label="Enlarge Inventory route"', self.html)

    def test_diagram_and_magnifier_open_the_same_dialog(self):
        controls = re.findall(r'aria-controls="([^"]+)"', self.html)
        self.assertEqual(len(controls), 2)
        self.assertEqual(controls[0], controls[1])
        self.assertIn(f'id="{controls[0]}"', self.html)

    def test_controls_are_keyboard_focusable_native_buttons(self):
        self.assertIn('class="guide-route-visual" type="button"', self.html)
        self.assertIn('class="guide-route-expand" type="button"', self.html)

    def test_dialog_has_accessible_title_and_close_control(self):
        self.assertIn('class="guide-route-lightbox"', self.html)
        self.assertIn('aria-labelledby=', self.html)
        self.assertIn('Inventory route</h2>', self.html)
        self.assertIn('aria-label="Close Inventory route"', self.html)

    def test_same_canonical_mermaid_source_is_used_twice(self):
        self.assertEqual(unescape(self.html).count(SOURCE), 2)

    def test_source_topology_is_not_rewritten(self):
        rendered = unescape(self.html)
        self.assertIn('HAMMER --> EXISTING[EXISTING TARGET]', rendered)
        self.assertIn('HAMMER --> UNUSED[UNDEPLOYED OPPORTUNITY]', rendered)

    def test_generated_id_is_deterministic(self):
        again = render_mermaid_lightbox(self.route)
        self.assertEqual(self.html, again)

    def test_empty_source_is_rejected(self):
        with self.assertRaises(ValueError):
            render_mermaid_lightbox(MermaidRoute("City", ""))


if __name__ == "__main__":
    unittest.main()


def test_dialog_contract_includes_modal_semantics():
    html = render_mermaid_lightbox(MermaidRoute("City", "flowchart TD\nA-->B"))
    assert 'role="dialog"' in html
    assert 'aria-modal="true"' in html
