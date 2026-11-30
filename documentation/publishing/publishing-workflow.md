# BetterDocs Publishing Workflow

## Purpose

This document defines the controlled publication path from canonical Obsidian source to BetterDocs.

The governing workflow is:

**Obsidian source → Git → converter → WordPress/BetterDocs → validation → publication**

Generated Gutenberg markup is a deployment artefact. It must not replace canonical Markdown in Git.

## Publication prerequisites

Before production publication, confirm the target environment and feature dependencies documented in `documentation/converter/converter-specification.md`.

The current publishing system depends on:

- **WordPress** as the publishing platform.
- **BetterDocs** as the document-management and publication environment.
- **Essential Blocks** when converter output uses specialist blocks such as the Progression Path.
- **MerPress** when a document contains Mermaid routes.
- `tools/foe_converter/assets/guide_blocks.css` for converter-specific presentation.

Exact supported and last-tested versions are maintained in the converter specification. A plugin update does not become supported merely because WordPress successfully installs it.

### Outstanding CSS integration

The repository contains `guide_blocks.css`, and converter output uses the corresponding `guide-*` classes. The WordPress mechanism that loads this stylesheet remains an **outstanding integration requirement**.

Do not alter otherwise valid generated block markup merely to compensate for this unresolved asset-loading mechanism.

## Source gate

Before conversion:

- confirm the intended Markdown file is the canonical source;
- confirm the Git working tree is understood;
- confirm test or generated copies are not being used as source;
- validate semantic containers and callouts;
- retain Mermaid as Mermaid source;
- do not hand-build Gutenberg markup in Obsidian.

## Conversion gate

Run the current modular converter under `tools/foe_converter`.

The legacy `tools/md_to_betterdocs.py` is retained only as a table-parity reference until table support is completed in the modular converter.

Conversion must preserve:

- source order;
- headings and prose;
- lists and links;
- semantic callouts;
- function groups;
- Decision groups;
- Progression Paths;
- Mermaid source and route meaning.

Conversion warnings must be reviewed. Conversion errors affecting content integrity stop publication.

## Test before production

New or materially changed converter components are tested in the BetterDocs test document before they are used in the live-but-unexposed production document.

Component testing should be bounded. Once a component has passed, do not repeatedly retest it unless a subsequent change could affect it.

For specialist WordPress blocks, validate that:

- WordPress recognises the block;
- there is no Attempt Recovery warning;
- expected content is present;
- save and reload preserve the block;
- front-end rendering is acceptable.

## Production document

The production destination may be live in WordPress while remaining deliberately unexposed to the public.

Before replacing its content:

- retain a recoverable WordPress revision;
- confirm the correct BetterDocs document and slug;
- use the converter output generated from canonical source;
- do not paste experimental fixture content into production.

## Editor validation

Before publication, inspect the generated production document in the WordPress editor.

Check:

- introduction and scope;
- function grouping;
- Mermaid routes;
- magnifier/lightbox controls;
- callouts;
- Decision choices;
- Progression Path;
- images and links;
- absence of block-recovery warnings.

## Save, reload and preview

After the editor view is sound:

1. Save the unexposed production document.
2. Reload once to confirm block integrity.
3. Preview the front end.
4. Check desktop, tablet and narrow responsive layouts where relevant.
5. Confirm interactive elements work.

Avoid repeating save/reload cycles without an intervening change that could affect the result.

## Round-trip validation

Where pull/import functionality is under test:

**BetterDocs → pull/import → normalise → compare with canonical source → reconcile**

A pulled WordPress document must not overwrite canonical source automatically.

Check for:

- semantic loss;
- duplicated content;
- generated Gutenberg debris;
- altered links;
- altered Mermaid source;
- plugin-specific structures that cannot yet be safely reversed.

Raw pull specimens required for testing belong in `fixtures`.

## Forge of Empires publication checks

Before publicly exposing a Forge of Empires guide:

- retain the agreed InnoGames attribution;
- confirm screenshots are explanatory and relevant;
- confirm the guide remains independent and non-commercial;
- confirm no experimental or placeholder content remains;
- verify real links and remove placeholder links;
- confirm guide-specific scope statements remain accurate.

Agreed attribution:

> **Forge of Empires game graphics © InnoGames GmbH. Screenshots are used for explanatory fan-content purposes. This is an independent, non-commercial fan guide. The author is solely responsible for this website and its content; it is not affiliated with or endorsed by InnoGames.**

Final placement may be a guide footer or a compact location associated with the table of contents.

## First public Forge of Empires guide

When the first substantive Forge of Empires guide becomes publicly exposed:

1. Update `llms.txt` with a concise Forge of Empires section.
2. Identify the content as independent, non-commercial player guides based on first-hand gameplay, testing and analysis.
3. Link to the FoE guides/index landing page rather than individual guides.
4. State that Forge of Empires is developed by InnoGames GmbH and that the guides are not affiliated with or endorsed by InnoGames.
5. Validate `llms.txt` again after the change.

Until that publication point, leave the currently validated `llms.txt` unchanged.

## Dependency updates

After a BetterDocs, Essential Blocks, MerPress, WordPress or relevant runtime change:

- record the new version;
- review relevant release information;
- run the component tests affected by that dependency;
- validate a representative document;
- update the **Last tested** record only after successful validation.

## Rollback

If production validation fails:

- do not publish;
- retain canonical source unchanged;
- restore/revert the WordPress document to the known-good revision if necessary;
- diagnose the converter or dependency failure separately;
- do not repair canonical Markdown by embedding generated WordPress implementation details.

## Publication principle

> **Publishing may transform source for BetterDocs, but publishing must never redefine which source is canonical.**
