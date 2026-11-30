from pathlib import Path
from foe_converter import Converter

SOURCE = ''':::decision
## Choose
- **USE NOW** – act now.
- **KEEP** – retain it.
- **UNDECIDED** – wait.
- **SAVE FOR FUTURE** – retain for later.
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
'''


def test_decision_and_progression_emit_stable_classes():
    result = Converter().convert(SOURCE)
    html = result.output
    assert result.diagnostics == []
    for name in ('guide-decision', 'guide-decision-choices', 'guide-decision-choice'):
        assert name in html
    assert '<!-- wp:essential-blocks/timeline ' in html
    assert html.count('class="eb-timeline-item"') == 2


def test_stylesheet_covers_all_visual_contract_classes():
    css = (Path(__file__).parents[1] / 'foe_converter/assets/guide_blocks.css').read_text()
    for name in (
        '.guide-decision', '.guide-decision-choice', '.guide-progression',
        '.guide-progression-step', '.guide-progression-marker',
    ):
        assert name in css
