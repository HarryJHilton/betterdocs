import json
import re

from foe_converter import Converter

SOURCE = ''':::progression
:::step Building Management
### Identify the opportunity
The investigation begins here.
:::
:::step Progression
### Follow the Camelot upgrade path
Use **Full Upgrade Path**.
:::
:::step Inventory
### Compare what you already hold
- In City
- Matching Inventory
:::
:::step City
### Locate the relevant building
Use **View**.
:::
:::step Decision
### Decide what to do
**USE NOW | KEEP | UNDECIDED | SAVE FOR FUTURE**
:::
:::
'''


def output():
    result = Converter().convert(SOURCE)
    assert result.diagnostics == []
    return result.output


def attrs(html):
    match = re.search(r'<!-- wp:essential-blocks/timeline (\{.*?\}) -->', html)
    assert match
    return json.loads(match.group(1))


def test_generates_real_essential_blocks_timeline():
    html = output()
    assert '<!-- wp:essential-blocks/timeline ' in html
    assert '<!-- /wp:essential-blocks/timeline -->' in html
    assert 'guide-progression-step' not in html
    assert 'layout-preset-1 eb-timeline-line-style-three' in html


def test_generates_five_steps_in_source_order():
    html = output()
    data = attrs(html)
    assert [x['date'] for x in data['timelines']] == [
        'Building Management', 'Progression', 'Inventory', 'City', 'Decision'
    ]
    assert [x['title'] for x in data['timelines']] == [
        'Identify the opportunity', 'Follow the Camelot upgrade path',
        'Compare what you already hold', 'Locate the relevant building', 'Decide what to do'
    ]
    assert html.count('class="eb-timeline-item"') == 5
    assert [x['showReadMore'] for x in data['timelines']] == [False] * 5


def test_uses_preset_three_contract_without_experiment_baggage():
    data = attrs(output())
    assert data['timelineLineStyle'] == 'three'
    assert data['metadata']['patternName'] == 'essential-blocks/timeline-preset-3'
    assert data['enableLabels'] is False
    assert data['timelineLabels'] == []
    serialised = json.dumps(data)
    for baggage in ('V3.0.3', 'New Features', 'View Details', 'href="#"'):
        assert baggage not in serialised


def test_block_id_is_deterministic_and_used_everywhere():
    html = output()
    data = attrs(html)
    block_id = data['blockId']
    assert re.fullmatch(r'eb-timeline-[0-9a-f]{5}', block_id)
    assert f'root-{block_id}' in html
    assert f'eb-parent-{block_id}' in html
    assert f'data-id="{block_id}"' in html
