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

﻿## Essential Blocks Image Comparison

Use `:::image-comparison` when two images represent the same subject or state and direct visual comparison is useful.

### Source contract

The source contains exactly two canonical Obsidian image references:

    :::image-comparison
    ![[FOE/Building-Management/IMG_1632.webp]]
    ![[FOE/Building-Management/S0002.webp]]
    :::

Source order is significant: first image is left; second image is right.

Keep WordPress attachment IDs, WordPress URLs, generated variants and presentation settings out of Markdown. Both paths must resolve through the media manifest. Do not copy media or fuzzy-match filenames.

### WordPress rendering contract

Render as `wp:essential-blocks/image-comparison`.

Validated baseline:

- centre aligned
- horizontal comparison
- hover enabled
- labels disabled
- slider position 50
- line width 4
- handle disabled

Generate `blockId`, `blockMeta` and `commonStyles` for the resolved pair. Attachment IDs and canonical URLs come from the manifest.

The native specimen used empty Essential Blocks left/right alt and caption attributes and saved `Left Image` / `Right Image` fallback alts. Do not change this serialisation contract without new WordPress evidence.

### Test and validation pattern

Use the established sequence:

1. real manifest media in a converter test
2. establish RED at the unsupported layer
3. make the smallest implementation change
4. repeat until GREEN
5. run the full regression suite
6. render the real pair in WordPress
7. test placement and interaction
8. save/reload and retest

Initial validated Pair 2:

- left: `FOE/Building-Management/IMG_1632.webp`, attachment `52386`
- right: `FOE/Building-Management/S0002.webp`, attachment `52385`

Validation established parser RED, renderer RED, then GREEN. The block rendered immediately after the Timeline and before `flowchart TD`. Hover operates only while the pointer is within the block. WordPress save/reload preserved the block. Full regression result after implementation: 55 tests passed.

### Media-manifest tests

Do not test a fixed total asset count because the manifest is expected to grow.

Test structural invariants instead:

- manifest is non-empty
- each key equals the asset's `canonical_path`
- each attachment ID is positive
- each canonical URL is present and below the configured uploads URL

Do not require every asset to have populated alt text merely for the manifest to load. Missing alt text remains an editorial issue to report, not text for the converter to invent.
