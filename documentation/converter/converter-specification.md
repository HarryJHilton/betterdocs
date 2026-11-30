# BetterDocs Converter Specification

## Purpose

The converter transforms clean, human-maintained Obsidian Markdown into WordPress block markup suitable for publication through BetterDocs.

The converter sits between source and presentation:

**Obsidian meaning and content -> converter block mapping -> WordPress/BetterDocs presentation**

Generated Gutenberg markup is a publishing artefact, not canonical source.

## Supported environment

The converter is developed and validated against a defined WordPress publishing environment. Version fields must be reviewed whenever the publishing environment is upgraded.

| Component | Role | Minimum supported | Last tested | Status |
|---|---|---|---|---|
| WordPress | Publishing platform | TBD | TBD | Required |
| PHP | WordPress runtime | TBD | TBD | Required |
| BetterDocs | Document publication and management | TBD | TBD | Required |
| Essential Blocks | Specialist blocks, including Progression Path | TBD | TBD | Feature-specific |
| MerPress | Mermaid diagram rendering | TBD | TBD | Feature-specific |
| MermaidJS | Diagram engine supplied through MerPress | TBD | TBD | Transitive dependency |
| `guide_blocks.css` | Converter-specific presentation | Repository version | Repository version | Required for intended presentation |

Do not infer a minimum supported version from the currently installed version. A version becomes supported only after deliberate compatibility testing or equivalent evidence.

### Version fields

**Minimum supported** is the oldest version the current converter intentionally supports. Leave it `TBD` until a lower compatibility boundary has been established.

**Last tested** is the exact version used in the most recent successful staging or production validation. Update it only after the relevant regression tests pass.

**Required** means the publishing workflow cannot operate as designed without the component.

**Feature-specific** means the component is required only when a document uses the associated converter feature.

## Dependencies

The converter does not target a standard WordPress installation alone. Some generated structures depend on plugins installed on the target BetterDocs site. A new installation or developer must verify these dependencies before publication.

### BetterDocs

BetterDocs is the target document-management and publication environment. The converter generates WordPress block content intended for BetterDocs documents.

Version record:

```text
Minimum supported: TBD
Last tested: TBD
Update trigger: BetterDocs version change
```

After a BetterDocs update, validate at minimum:

- generated document opens in the editor;
- document saves and reloads;
- generated Gutenberg structure remains recognised;
- front-end document renders;
- links and navigation remain intact;
- pull and round-trip behaviour is not materially changed.

### Essential Blocks

Essential Blocks is a feature-specific dependency for converter features that generate Essential Blocks-native markup.

The current production dependency is the Progression Path renderer, which uses the tested Essential Blocks Timeline Preset 3 technology.

Version record:

```text
Minimum supported: TBD
Last tested: TBD
Block contract: Essential Blocks Timeline / Preset 3
Update trigger: Essential Blocks version change affecting Timeline or block serialisation
```

After an Essential Blocks update, regression testing must include:

- generated Timeline recognised as an Essential Blocks block;
- all generated steps present;
- context labels and titles preserved;
- content preserved;
- sequence markers preserved;
- no Attempt Recovery warning;
- save and reload succeeds;
- front-end rendering remains acceptable.

The renderer is based on a known-good saved WordPress block, not reconstructed from front-end HTML. Timeline/block-serialisation changes therefore require compatibility testing before the new plugin version is marked supported.

### MerPress

MerPress is a feature-specific dependency for documents containing Mermaid routes. Canonical Mermaid source remains in the Markdown document; MerPress supplies WordPress-side Mermaid rendering.

Version record:

```text
Minimum supported: TBD
Last tested: TBD
MermaidJS version: record from installed MerPress release where available
Update trigger: MerPress update or MermaidJS engine change
```

After a MerPress update, regression testing must include:

- CITY route;
- INVENTORY branching route;
- BUILDING MANAGEMENT wide-route stress case;
- Mermaid source remains semantically unchanged;
- diagrams render in WordPress;
- inline containment remains acceptable;
- magnifier/lightbox behaviour remains functional;
- failed Mermaid does not destroy surrounding content.

### Converter-owned presentation CSS

Converter-specific presentation is maintained in:

`tools/foe_converter/assets/guide_blocks.css`

Version record:

```text
Repository version: current Git commit
WordPress loading mechanism: OUTSTANDING
Last visually tested: TBD
```

The stylesheet currently controls converter-specific presentation including Decision choices, semantic callouts, and converter fallback/preview structures.

The stylesheet existing in Git does not establish that WordPress is loading it. The site does not use a child theme. A safe WordPress asset-loading mechanism remains an explicit future action.

Do not hard-code stylesheet links into individual BetterDocs documents and do not alter otherwise valid block markup merely to compensate for the missing asset-loading mechanism.

## Dependency verification

Before using the converter against a new or changed WordPress environment:

- confirm BetterDocs is installed and active;
- confirm Essential Blocks is installed and active when Progression Path output is used;
- confirm MerPress is installed and active when Mermaid routes are used;
- confirm generated specialist blocks are recognised by the installed plugin versions;
- confirm `guide_blocks.css` is loaded by WordPress;
- test a representative document through editor load, save, reload and front-end preview;
- treat block-recovery warnings or missing specialist rendering as compatibility failures requiring investigation before publication.

Plugin dependencies belong to the publishing implementation, not the canonical source. Clean Obsidian Markdown must remain understandable independently of BetterDocs, Essential Blocks and MerPress.

## Dependency update policy

A dependency update does not become supported merely because WordPress successfully installed it.

For BetterDocs, Essential Blocks or MerPress:

1. Record the new installed version.
2. Review relevant release/change notes where available.
3. Identify changes affecting converter-generated structures.
4. Run the relevant component acceptance tests.
5. Run a representative document through editor load, save, reload and front-end preview.
6. Update **Last tested** only after successful validation.
7. Record converter changes required by the update.
8. Leave **Minimum supported** unchanged unless that compatibility boundary has been deliberately reconsidered.

## Compatibility record

| Date | WordPress | BetterDocs | Essential Blocks | MerPress | Result | Notes |
|---|---|---|---|---|---|---|
| TBD | TBD | TBD | TBD | TBD | TBD | Initial formal baseline |

## Core principles

1. Clean Markdown is canonical.
2. Git stores source, not generated WordPress output.
3. Semantic notation describes purpose, not appearance.
4. The converter chooses WordPress blocks.
5. WordPress and centrally managed CSS control presentation.
6. Generated output must be reproducible from source.
7. Unknown or malformed structures must produce warnings or errors rather than guessed output.

## Input vocabulary

The converter accepts standard Markdown, Obsidian links, standard Obsidian callouts, Mermaid code fences and approved semantic containers.

Supported semantic containers:

- `functions`
- `function`
- `decision`
- `progression`
- `step`

Supported callouts:

- `NOTE`
- `TIP`
- `IMPORTANT`
- `WARNING`
- `EXAMPLE`

Normal Markdown should remain normal Markdown unless specialist semantics are genuinely required.

## Standard Markdown mapping

| Source | Output |
|---|---|
| Heading | Core Heading |
| Paragraph | Core Paragraph |
| Ordered/unordered list | Core List |
| Emphasis | Inline emphasis |
| Strong | Inline strong |
| Link | WordPress link |
| Image | Core Image unless specialist treatment is required |
| Separator | Core Separator |
| Quote | Core Quote |
| Code | Appropriate code/preformatted block |
| Table | Parity work still outstanding |

Core WordPress blocks should be preferred over plugin blocks where a specialist block provides no material benefit.

## BetterDocs links and Obsidian wikilinks

The modular converter contains wikilink resolution support. Recognised internal references may resolve to BetterDocs document URLs. Unknown references must not silently become a guessed URL.

The legacy `tools/md_to_betterdocs.py` remains temporarily in the repository as a **legacy parity reference** until required table functionality has been ported and tested.

## Callouts

Standard Obsidian callouts map to purpose-built markup using stable classes:

- `guide-callout`
- `guide-callout-note`
- `guide-callout-tip`
- `guide-callout-important`
- `guide-callout-warning`
- `guide-callout-example`
- `guide-callout-label`
- `guide-callout-content`

Rules:

- preserve the visible callout type;
- preserve paragraphs, links, emphasis and lists;
- presentation comes from `guide_blocks.css`;
- nested callouts are not supported initially;
- an unknown callout type falls back to NOTE only where the defined fallback is safe;
- fallback must generate a conversion warning.

## Functions

`:::functions` defines a related group of alternative functional routes and contains two or more `:::function` children.

Each function remains a complete responsive unit containing its heading, explanatory text, lists, Mermaid route and callout.

The converter generates one responsive WordPress Columns structure. It must not generate a second independent diagram row merely to create desktop alignment. Responsive stacking preserves source order.

For the Building Management production case:

- CITY
- INVENTORY
- BUILDING MANAGEMENT

becomes one three-column functional group.

## Mermaid route rendering

A Mermaid route has one canonical Mermaid source and two presentations:

1. constrained inline;
2. expanded modal lightbox.

The converter must not modify Mermaid topology merely to make a visual fit a column.

Stable structural classes include:

- `guide-route`
- `guide-route-inline`
- `guide-route-visual`
- `guide-route-expand`
- `guide-route-lightbox`
- `guide-route-lightbox-content`
- `guide-route-close`

### Magnifier contract

Every expandable converter-generated Mermaid route provides a small magnifying-glass control. The button is keyboard focusable, unobtrusive, appropriately labelled, and opens the same modal as the route visual. Decorative animation is not used.

### Lightbox contract

The lightbox uses appropriate dialog semantics, has an accessible title and visible Close control, closes with Escape, may close on backdrop activation, restores focus to the opener and preserves page position.

The inline and enlarged representations derive from the same Mermaid source.

Explicit production acceptance cases are CITY, INVENTORY and the wide BUILDING MANAGEMENT stress case.

### Mermaid failure behaviour

If Mermaid conversion fails:

- do not generate an empty visual;
- do not generate a broken modal;
- retain an accessible textual representation;
- issue a conversion warning;
- leave canonical Mermaid source unchanged;
- do not prevent successful routes elsewhere from rendering.

## Decision

`:::decision` defines a common choice reached after preceding routes.

The Building Management production choices are:

- USE NOW
- KEEP
- UNDECIDED
- SAVE FOR FUTURE

They are parallel choices, not numbered stages.

Stable classes include:

- `guide-decision`
- `guide-decision-choices`
- `guide-decision-column`
- `guide-decision-choice`
- `guide-decision-title`
- `guide-decision-description`

Responsive behaviour is four choices on desktop, two by two at intermediate width, and one per row on narrow layouts. Current card background is `#f7f8f9`.

## Progression

`:::progression` describes an ordered path that is not necessarily chronological. Each `:::step LABEL` contains a contextual label, step title and content.

The production renderer uses the tested Essential Blocks Timeline Preset 3 technology while the reader-facing concept remains **Progression Path**.

Camelot production mapping:

1. Building Management -> Identify the opportunity
2. Progression -> Follow the Camelot upgrade path
3. Inventory -> Compare what you already hold
4. City -> Locate the relevant building
5. Decision -> Decide what to do

The tested production block rendered all five steps, was recognised by WordPress, retained intended hierarchy and did not produce an Attempt Recovery warning.

Experimental template baggage such as placeholder Read More links, test labels and irrelevant icons must not be carried into generated production blocks.

## Essential Blocks serialisation

Where the converter generates plugin blocks, it must use a known-good structure captured from an actual saved WordPress block. Do not fabricate plugin serialisation from rendered front-end HTML.

Content-specific values and generated block IDs must be regenerated rather than copied blindly from the experimental template.

## CSS contract

Converter-specific presentation uses:

`tools/foe_converter/assets/guide_blocks.css`

Semantic renderers emit stable classes. Presentation changes should normally occur in central CSS rather than by rewriting semantic generation.

## Tables

Table support is the remaining known legacy-parity gap.

The legacy `tools/md_to_betterdocs.py` is retained temporarily because it contains table conversion behaviour not yet demonstrated in the modular converter.

It may be archived only after:

1. table handling is implemented in `foe_converter`;
2. generated Gutenberg table structure is tested;
3. required legacy behaviour is confirmed or deliberately retired.

## Validation

Warnings may include unknown callout type with safe fallback, unsupported nested callout, missing expected heading/title, failed Mermaid rendering, unsupported optional content or missing optional metadata.

Errors include unclosed/mismatched semantic containers, `function` outside `functions`, `step` outside `progression`, malformed progression that cannot be rendered safely, or any condition likely to cause source-content loss.

Warnings may permit conversion where a defined safe fallback exists. Errors stop conversion of the affected document.

## Output rules

Generated output must preserve source order and content, preserve links/lists/emphasis, use stable block templates and semantic classes, avoid unnecessary page-specific styling, survive WordPress parsing and remain reproducible from canonical source.

Generated WordPress output is a deployment artefact and must not replace canonical Markdown in Git.

## Pull and reverse conversion

Intended reverse workflow:

```text
BetterDocs
-> pull/import
-> recognise Gutenberg/plugin structures
-> remove generated presentation machinery
-> reconstruct clean semantics
-> compare with canonical source
-> reconcile
```

Unknown content must not be silently discarded. A BetterDocs pull must never overwrite canonical source without comparison/reconciliation. Raw pulled documents required for converter testing belong in `fixtures`.

## Testing

The Building Management guide is the first production converter test case.

Important component tests include:

- three-function group;
- all three Mermaid routes;
- magnifier/lightbox behaviour;
- responsive stacking;
- callouts;
- Decision choices;
- Essential Blocks five-step Progression Path;
- save/reload integrity;
- absence of Attempt Recovery;
- round-trip semantic preservation.

Tests that have already passed should not be repeated without an intervening change capable of affecting the tested behaviour.

## Repository role

The converter project remains self-contained under `tools`, including implementation, tests, developer documentation, project configuration and the temporary legacy parity reference.

The canonical converter is:

`tools/foe_converter`

## Governing rule

> **Meaning belongs in Obsidian source. Structure mapping belongs in the converter. Presentation belongs in WordPress blocks and centrally managed CSS.**

That separation is the architectural boundary the converter must preserve.
