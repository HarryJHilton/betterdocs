# BetterDocs Operational Workflow

## Purpose

This document records the routine operational flow between Obsidian, Git, the converter and BetterDocs.

It complements the authoring and converter specifications. It is not a substitute for either.

## System model

There is one BetterDocs-centred authoring and publishing system:

- one working Obsidian vault;
- one Git repository/clone;
- one canonical content tree;
- one current modular converter;
- one external cold archive for superseded/test material;
- BetterDocs as the publication destination.

Subject areas such as Forge of Empires and Travel Guide content are categories within this system, not separate authoring systems.

## Canonical direction

Normal production direction:

**Obsidian → Git → converter → BetterDocs**

Controlled reverse direction:

**BetterDocs → pull/import → normalise → compare/reconcile → Obsidian/Git**

Do not treat both ends as simultaneously authoritative.

## Starting work

Before editing:

1. Open the canonical note in the Obsidian vault.
2. Confirm the path is under the repository `content` tree.
3. Check that the working copy is current before beginning substantial work.
4. Do not edit raw fixtures or generated BetterDocs markup as though they are production source.

## Authoring

Write clean Markdown using the conventions in:

`documentation/authoring/obsidian-authoring.md`

Use normal Markdown by default.

Use semantic notation only where meaning requires it:

- `functions`
- `function`
- `decision`
- `progression`
- `step`
- NOTE / TIP / IMPORTANT / WARNING / EXAMPLE

Keep presentation settings out of source.

## Git checkpointing

Commit meaningful authoring or tooling stages rather than accumulating unrelated changes.

Before potentially consequential restructuring:

- confirm the working tree is understood;
- create a checkpoint commit or safety branch where appropriate;
- avoid mixing content edits with repository housekeeping unless the relationship is deliberate.

## Conversion

Use the modular converter under:

`tools/foe_converter`

Treat warnings as items requiring review and errors as stop conditions where content integrity may be affected.

Generated WordPress output is not committed as canonical source.

## Component testing

New converter capabilities should be tested as bounded components before complete-document production use.

Current Building Management component set includes:

- three-function group;
- Mermaid routes;
- magnifier/lightbox;
- semantic callouts;
- Decision choices;
- five-step Progression Path.

Passed components should not be returned to the test queue unless a later change can reasonably affect them.

## BetterDocs test document

Use the designated test document for new or changed block output.

A typical component test is:

1. Generate only the component required for the test where practical.
2. Insert it into the test document.
3. Confirm WordPress recognises the block structure.
4. Check for Attempt Recovery.
5. Inspect content and layout.
6. Save/reload only when that validation is actually required.

## Production update

After component validation:

1. Convert the complete canonical source.
2. Target the existing live-but-unexposed BetterDocs production document.
3. Preserve a recoverable revision.
4. Inspect generated structure.
5. Save.
6. Reload once.
7. Preview.
8. Publish only after the complete production checklist passes.

## Pull/import workflow

A BetterDocs pull is an import for reconciliation, not an automatic replacement of source.

When pulling:

1. Preserve the current canonical source.
2. Pull the BetterDocs representation.
3. Recognise and strip generated implementation detail where supported.
4. Reconstruct clean Markdown/semantics.
5. Compare against canonical source.
6. Reconcile deliberately.
7. Commit only the accepted clean result.

Raw downloaded Gutenberg-heavy material belongs in `fixtures` when needed for converter testing.

## Fixtures

`fixtures` contains deliberate test specimens, not miscellaneous scratch work.

A fixture must have a current testing purpose.

Historical experiments and superseded generated material belong in the external archive rather than accumulating in the active repository.

## Archive

The external archive is cold storage and is not a working vault or Git repository.

Current archive root:

`D:\Documents\Archive\Betterdocs`

Archived material is retained for provenance/history but must not be treated as active source.

## Filename discipline

Replacement files keep their production filename.

Do not add status/instruction suffixes such as:

- `updated`
- `new`
- `final`
- `fixed`
- `download`

unless the word genuinely forms part of the subject.

## Dependency changes

When WordPress or a plugin dependency changes, follow the version-validation rules in:

`documentation/converter/converter-specification.md`

Do not assume an installed update is automatically a supported converter environment.

## Troubleshooting principle

Keep four states distinct:

- browser/editor view;
- local filesystem working tree;
- Git repository/checkpoint state;
- execution/tool environment.

Do not infer one from another.

If a screen cannot genuinely be inspected, use a screenshot or Code editor view rather than pretending that the visible canvas is available.

If a file cannot genuinely be edited/executed in the current environment, establish access before claiming a modification was made.

## Workflow principle

> **One source, one repository, one working vault and one publishing path. Generated output is disposable; canonical knowledge is not.**
