# BetterDocs Authoring in Obsidian

## Purpose

Obsidian is the authoring environment for documents intended for publication through BetterDocs.

The source document should remain clean, readable and maintainable as Markdown. Authors describe the **meaning and structure** of the content. Presentation for WordPress is applied later by the converter and the publishing system.

The core principle is:

> **Obsidian expresses meaning. The converter selects the appropriate WordPress structure. WordPress and centrally managed CSS control presentation.**

Generated Gutenberg markup is not canonical source and must not be written back into the maintained source document.

---

## Canonical source

Each maintained document has one canonical source.

Canonical source belongs in the repository's `content` tree.

For Forge of Empires material, the current structure is:

```text
content
└── forge-of-empires
    ├── building-management
    ├── era-management
    ├── great-buildings
    └── guild-battlegrounds
```

Copies generated for BetterDocs, WordPress block markup, conversion experiments and downloaded raw block content are not alternative sources.

Where a raw BetterDocs document is deliberately retained for converter testing, it belongs in `fixtures`, not in the canonical content tree.

---

## Normal Markdown

Use standard Markdown wherever standard Markdown expresses the requirement adequately.

This includes:

- headings;
- paragraphs;
- bold and italic emphasis;
- ordered and unordered lists;
- links;
- images;
- quotations;
- separators;
- tables, once table support in the current converter has completed parity testing.

Do not introduce specialist semantic notation merely to control appearance.

---

## Headings

Use headings to express the document's information hierarchy.

Do not choose a heading level because of how large or small the text should appear in WordPress.

Presentation belongs to WordPress/CSS.

Avoid manually reproducing WordPress classes or Gutenberg heading markup in source.

---

## Links

Normal Markdown links should be used for external links.

Obsidian wikilinks may be used for internal authoring references where supported by the publishing workflow.

The converter is responsible for transforming recognised internal references into suitable BetterDocs links.

Do not hard-code generated Gutenberg link markup into source.

---

# Semantic callouts

The following standard Obsidian callout types form part of the authoring vocabulary:

```text
NOTE
TIP
IMPORTANT
WARNING
EXAMPLE
```

Example:

```text
> [!NOTE]
> Tested on iPad using examples from the author's own city.
```

Their meanings are:

**NOTE**  
Supporting context or qualification.

**TIP**  
Practical guidance.

**IMPORTANT**  
Information the reader should not overlook.

**WARNING**  
A caution or material risk.

**EXAMPLE**  
A worked illustration.

The author chooses the semantic type. The author does **not** specify colours, borders, icons, padding or WordPress block classes.

Unknown callout types should not be invented casually. The converter's defined fallback behaviour is documented separately.

---

# Semantic containers

Some document structures need more meaning than normal Markdown supplies.

The initial supported semantic containers are:

```text
functions
function
decision
progression
step
```

These describe the **purpose of the content**, not its WordPress implementation.

---

## Functions

A `functions` group contains alternative functional starting points.

Example structure:

```text
:::functions

:::function CITY

## Start with the City: What can I upgrade?

Normal Markdown content.

:::

:::function INVENTORY

## Start with Inventory: What can I use?

Normal Markdown content.

:::

:::function BUILDING MANAGEMENT

## Start with Building Management: What do I own and what do I still need?

Normal Markdown content.

:::

:::
```

Each `function` must be complete in itself.

Content belonging to one function should remain inside that function, including:

- its heading;
- explanatory text;
- lists;
- route diagram;
- callout.

This is important for responsive presentation. If functions later stack vertically, the explanation and its visual route still remain together.

Do not create a second independent set of diagrams merely to obtain desktop alignment.

---

# Mermaid routes

Mermaid remains ordinary Mermaid source.

Example:

````text
```mermaid
flowchart TD
    I["INVENTORY"] --> H["HAMMER"]
    H --> E["EXISTING TARGET"]
    H --> O["UNDEPLOYED OPPORTUNITY"]
```
````

The Mermaid source expresses the route or relationship.

The author should not rewrite a correct route merely to make a particular desktop layout easier.

Presentation concerns such as:

- available width;
- responsive constraints;
- enlargement;
- lightbox behaviour;
- magnifier controls;

belong to the converter and presentation layer.

One Mermaid source remains canonical for both the inline and enlarged representations.

---

# Decision groups

Use `decision` for a common choice reached after one or more preceding routes.

Example:

```text
:::decision

## What do I want to do with this opportunity?

- **USE NOW** - act on the opportunity now.
- **KEEP** - retain the item or building deliberately.
- **UNDECIDED** - leave it unchanged until enough information is available.
- **SAVE FOR FUTURE** - retain it for a later upgrade, future event or later city development.

:::
```

Decision items are parallel choices.

They are **not numbered stages** unless the subject genuinely requires a sequence.

Presentation as cards or another suitable WordPress treatment is the converter's responsibility.

---

# Progression

Use `progression` when content represents an ordered path that is not necessarily chronological.

Do not call something a timeline merely because the WordPress technology used to render it happens to be a Timeline block.

Example:

```text
:::progression

## Progression Path

:::step Building Management

### Identify the opportunity

Explanatory content.

:::

:::step Progression

### Follow the Camelot upgrade path

Explanatory content.

:::

:::
```

For each `step`:

- the container argument is the contextual label;
- the first heading is the step title;
- the remaining Markdown is the step content.

A position marker may later represent progress or state. It does not automatically represent a date.

---

# Images

Use images when they provide evidence or communicate something more efficiently than prose.

Images should not be added merely to decorate a guide.

Authoring source should preserve meaningful:

- image reference;
- alt text;
- caption where appropriate;
- link where appropriate.

Do not automatically convert ordinary images into specialist components such as hotspots.

Image Hotspot notation has deliberately **not yet been standardised**. Its source format should be defined only when production requirements are sufficiently clear.

---

# Screenshots

Screenshots used as evidence should demonstrate the interface or gameplay point being discussed.

For Forge of Empires guides:

- screenshots may illustrate first-hand gameplay;
- examples may come from the author's own city;
- another player's buildings, levels, kits and available options may differ.

Do not make the screenshot the only place where essential instructions exist.

---

# Forge of Empires attribution

Forge of Empires guides use the agreed attribution:

> **Forge of Empires game graphics © InnoGames GmbH. Screenshots are used for explanatory fan-content purposes. This is an independent, non-commercial fan guide. The author is solely responsible for this website and its content; it is not affiliated with or endorsed by InnoGames.**

Final presentation may use a guide footer or a compact location associated with the table of contents.

The source should not invent or imply an affiliation with InnoGames.

---

# Source versus generated output

Never deliberately maintain generated Gutenberg block markup as canonical Git source.

The intended direction is:

```text
Obsidian
    ↓
clean Markdown
    ↓
Git
    ↓
converter
    ↓
WordPress/BetterDocs blocks
    ↓
BetterDocs
```

For a controlled reverse workflow:

```text
BetterDocs
    ↓
pull/import
    ↓
normalise generated block machinery
    ↓
clean source
    ↓
compare/reconcile
    ↓
Obsidian/Git
```

A pulled WordPress document must not overwrite canonical clean source merely because it is newer.

Reconciliation comes first.

---

# Generated and test material

Generated WordPress output does not belong beside canonical source.

Deliberately retained test specimens belong in:

`fixtures`

Historical experiments, superseded converter material and obsolete generated outputs belong in the external cold archive, not the active repository.

---

# File naming

Use clean, conventional filenames.

Prefer:

- descriptive names;
- stable names;
- ordinary letters and numbers;
- hyphens where word separation is useful;
- the correct file extension.

Avoid status or instruction words such as:

- `download`;
- `updated`;
- `new`;
- `final`;
- `fixed`;

unless such a word is genuinely part of the document's subject.

When a file is being replaced, preserve its existing filename rather than creating competing `updated` or `final` copies.

---

# Authoring rule of thumb

Before adding special notation, ask:

> **Am I describing what this content means, or am I trying to tell WordPress how it should look?**

If the answer is **meaning**, it belongs in Obsidian.

If the answer is **how WordPress should look**, it belongs in the converter, block template or central CSS.
