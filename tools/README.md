# Forge converter structure

This is the first modular structure for the new converter. It does not replace the proven converter yet.

## Boundaries

- `parser.py` recognises the approved semantic containers.
- `validation.py` enforces structural rules and reports diagnostics.
- `renderers/core.py` is the deliberate integration boundary for the existing `md_to_betterdocs.py` behaviour.
- `renderers/semantic.py` owns functions, decisions and progression structures.
- `renderers/mermaid_lightbox.py` is the first specialised renderer.
- `cli.py` provides a stable command-line entry point.

## Integration sequence

1. Copy this structure into `tools` under a new `foe_converter` package.
2. Keep both legacy converters unchanged.
3. Adapt the normal Markdown conversion from `md_to_betterdocs.py` behind `renderers/core.py`.
4. Connect Mermaid fences to `renderers/mermaid_lightbox.py`.
5. Add callout parsing and rendering.
6. Replace progression placeholder output with the tested Preset 3 block template.
7. Run the Building Management document as the first production fixture.

Generated WordPress markup remains a deployment artefact. Clean Obsidian Markdown remains canonical.
