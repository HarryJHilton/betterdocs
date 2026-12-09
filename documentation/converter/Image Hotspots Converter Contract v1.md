# Image Hotspots Converter Contract v1

## Purpose

`image-hotspots` represents an annotated image containing one or more deliberately positioned hotspots.

Each hotspot identifies a meaningful point, control, region or function within the image and provides a short explanation through an Essential Blocks tooltip.

Image Hotspots are supplementary visual navigation and explanation. Essential information must also remain available elsewhere in the guide.

---

## Source model

An Image Hotspots block contains:

- exactly one canonical Obsidian image;
- one or more (`1..n`) explicitly authored hotspots.

Example:

:::image-hotspots ![[FOE/Interface/IMG_1559.webp]]

:::hotspot x=15 y=33 marker=icon icon="fab fa-blackberry"

## EXAMINE

Examine your city. This opens a new screen showing an overview of your city and the buildings you can manage. :::

:::hotspot x=86 y=32 marker=text text="£££"

## SELL

Sell a property. You may recover coins and goods. This can affect your population and/or Happiness. :::

:::

---

## Cardinality

An Image Hotspots block contains:

- exactly one canonical image;
- one or more (`1..n`) hotspots.

The number of hotspots is determined by the image and the level of explanation required.

A single hotspot is valid when only one feature requires annotation. An image may contain any number of additional hotspots when several controls, regions or functions require explanation.

The converter must:

- require at least one hotspot;
- preserve every explicitly authored hotspot;
- preserve source order;
- impose no arbitrary maximum;
- never create additional hotspots;
- never infer hotspots from image contents.

---

## Image

The outer container must contain exactly one canonical Obsidian image embed.

Example:

![[FOE/Interface/IMG_1559.webp]]

The image path must exactly match a canonical path in media manifest v1.

The source must not contain:

- WordPress attachment IDs;
- WordPress URLs;
- derivative image filenames;
- generated WordPress sizes;
- arbitrary external image URLs.

The converter resolves the image using the existing media resolver.

Resolved properties include:

- attachment ID;
- canonical path;
- canonical URL;
- MIME type;
- title;
- authoritative WordPress alt text;
- WordPress caption;
- width and height;
- WordPress-generated sizes.

### Alt text

The native specimen contains an empty `imageAlt`, but this is not authoritative for converter output.

The converter must use the authoritative WordPress alt text supplied by the media manifest.

The converter must:

- never invent alt text;
- never derive alt text from hotspot titles;
- report missing authoritative alt text;
- never silently substitute an empty value when authoritative alt text exists.

---

## Hotspot syntax

Each hotspot is authored as a child semantic container:

:::hotspot x= y= marker= ...

## Tooltip title

Tooltip explanation. :::

Required properties:

- `x`;
- `y`;
- `marker`;
- one tooltip heading;
- non-empty tooltip content.

---

## Coordinates

`x` and `y` are percentage positions measured against the image.

Rules:

- `x=0` is the left edge;
- `x=100` is the right edge;
- `y=0` is the top edge;
- `y=100` is the bottom edge.

The native specimen proves direct mapping:

- `x=15 y=33` → `left:15%; top:33%`
- `x=86 y=32` → `left:86%; top:32%`

The converter must preserve coordinates directly without transformation.

Valid range:

`0 <= x <= 100`

`0 <= y <= 100`

Decimal values may be accepted where finer positioning is required.

Example:

:::hotspot x=15.5 y=33.25 marker=text text="A"

The source must use numbers only. Percentage symbols are not permitted.

The converter must reject:

- missing coordinates;
- non-numeric coordinates;
- coordinates outside `0..100`.

---

## Marker types

Version 1 supports only marker types proven by the native specimen:

- `icon`;
- `text`.

Unknown marker types are conversion errors.

### Icon marker

Example:

:::hotspot x=15 y=33 marker=icon icon="fab fa-blackberry"

An icon marker requires:

`icon="<Essential Blocks compatible icon class>"`

The converter must not infer or select an icon from the tooltip content.

### Text marker

Example:

:::hotspot x=86 y=32 marker=text text="£££"

A text marker requires non-empty `text`.

Marker text should remain short enough to operate as a visual marker rather than explanatory prose.

### Deferred marker types

The native attributes indicate support for additional forms such as numbered or dot markers.

These are outside v1 because they have not yet been validated through a native save/reload specimen.

They must not be silently mapped to another marker type.

---

## Tooltip

Each hotspot contains:

1. exactly one heading;
2. non-empty explanatory content.

Example:

:::hotspot x=86 y=32 marker=text text="£££"

## SELL

Sell a property. You may recover coins and goods. This can affect your population and/or Happiness. :::

The heading supplies `tooltipTitle`.

The following content supplies `tooltipContent`.

The Markdown heading level is semantic authoring syntax only. It does not control tooltip typography.

### Tooltip content v1

Supported:

- ordinary text;
- paragraphs;
- inline emphasis;
- inline links where native output has been validated.

Not supported in v1:

- nested semantic containers;
- nested callouts;
- image embeds;
- Mermaid;
- tables;
- nested hotspots;
- arbitrary raw HTML.

A hotspot without a title or tooltip body is invalid.

---

## Ordering

Hotspots remain in source order.

The converter must not reorder hotspots by:

- X coordinate;
- Y coordinate;
- marker type;
- title;
- visual position.

Source order determines:

- the order of objects in the native `hotspots[]` attribute;
- generated HTML order;
- predictable navigation and accessibility order.

---

## Native Essential Blocks evidence

The v1 contract is based on a native Essential Blocks Image Hotspots specimen saved and reloaded in WordPress.

### Image

Canonical media:

`FOE/Interface/IMG_1559.webp`

Observed attachment:

`52262`

Observed specimen attributes:

- `imageSize`: `medium`
- one image;
- two hotspots.

### Hotspot 1

Observed values:

- `x`: `15`
- `y`: `33`
- `markerType`: `icon`
- `icon`: `fab fa-blackberry`
- tooltip enabled;
- tooltip position: left;
- tooltip trigger: hover;
- tooltip animation: none.

### Hotspot 2

Observed values:

- `x`: `86`
- `y`: `32`
- `markerType`: `text`
- `text`: `£££`
- tooltip enabled;
- tooltip position: left;
- tooltip trigger: hover;
- tooltip animation: none.

The generated HTML confirms direct percentage positioning through:

`left:<x>%; top:<y>%`

---

## Generated identifiers

Generated implementation identifiers do not belong in authored Markdown.

The source must not contain:

- Essential Blocks `blockId`;
- hotspot IDs;
- attachment IDs;
- generated CSS selectors.

The renderer generates:

- one unique Essential Blocks block ID;
- one unique ID for each hotspot.

Each generated hotspot ID must match between:

- the `hotspots[]` attribute;
- the saved HTML `data-hotspot-id`.

The renderer must never reuse IDs captured from the native specimen.

---

## Renderer output

The block renders as:

`wp:essential-blocks/image-hotspots`

The generated structure must contain:

1. the opening Gutenberg block comment and native-compatible attributes;
2. native-compatible saved HTML;
3. the closing Gutenberg block comment.

The attribute representation and HTML must be generated from the same internal hotspot model.

They must not be maintained independently.

---

## Hotspot attributes

Each generated hotspot object must contain native-compatible values for:

- `id`;
- `x`;
- `y`;
- `contentType`;
- `markerType`;
- `icon`;
- `text`;
- `number`;
- `enableTooltip`;
- `tooltipContent`;
- `tooltipTitle`;
- `mediaType`;
- `tooltipContentIcon`;
- `tooltipContentImage`;
- `tooltipContentImageAlt`;
- `tooltipContentImageId`;
- `link`;
- `linkNewTab`;
- `addNofollow`.

Unused native attributes should receive deliberate renderer defaults rather than being omitted accidentally.

---

## `contentType`

The native specimen contains different `contentType` values:

- `content`;
- `tooltip`.

The precise semantic distinction has not yet been proven.

Before the renderer contract is frozen, the installed Essential Blocks source must be inspected to determine what controls `contentType`.

The renderer must not infer `contentType` from marker type unless the installed source proves that relationship.

---

## Links

The native block exposes:

- `link`;
- `linkNewTab`;
- `addNofollow`.

The validated specimen does not use them.

Hotspot links are therefore outside v1.

Version 1 should emit native-compatible empty/default values.

Link support requires a separate native test covering:

- saved serialisation;
- marker behaviour;
- tooltip behaviour;
- keyboard operation;
- target behaviour;
- accessibility.

---

## Tooltip media

Native attributes indicate support for tooltip icons and images.

The validated specimen uses:

`mediaType: none`

Tooltip media is outside v1.

The converter should use native-compatible empty/default values and reject unsupported authored tooltip-media syntax.

---

## Presentation ownership

Obsidian expresses hotspot meaning.

WordPress and Essential Blocks own presentation.

The source must not contain:

- colours;
- typography;
- padding;
- margins;
- borders;
- shadows;
- tooltip arrow dimensions;
- tooltip content gaps;
- animation duration;
- animation delay;
- responsive CSS;
- block metadata;
- `commonStyles`;
- image masking;
- image-mask presets;
- image-mask transition settings.

These are renderer or WordPress presentation concerns.

---

## v1 presentation baseline

The tested guide baseline is deliberately restrained:

- tooltip enabled;
- tooltip trigger: hover;
- tooltip position: left;
- tooltip animation: none;
- marker animation: none;
- always-visible tooltip: false;
- image centred.

These are renderer defaults, not authored semantics.

They may be altered later based on accessibility and device testing without changing canonical source syntax.

---

## Image masking

The native specimen contains image-mask settings, including a hover mask.

These are treated as native presentation state rather than author meaning.

Image masking is not represented in v1 source syntax.

The renderer must use deliberate documented defaults rather than copying incidental native specimen settings blindly.

---

## Accessibility

Hotspots supplement rather than replace the written guide.

Requirements:

- image alt text comes from authoritative WordPress media metadata;
- every tooltip has a textual title;
- every tooltip contains textual explanation;
- source order is preserved;
- essential instructions also exist outside the hotspot image;
- visual position alone must never carry essential meaning.

The native specimen uses a hover tooltip trigger.

Before production release, generated output must be verified for:

- keyboard access;
- touch operation;
- responsive behaviour;
- readable focus/navigation order.

Visual success with a mouse is not sufficient accessibility validation.

---

## Parser model

Suggested internal representation:

```python
ImageHotspotsNode(
    image_path="FOE/Interface/IMG_1559.webp",
    hotspots=[
        HotspotNode(
            x=15,
            y=33,
            marker_type="icon",
            marker_value="fab fa-blackberry",
            title="EXAMINE",
            content="Examine your city...",
        ),
        HotspotNode(
            x=86,
            y=32,
            marker_type="text",
            marker_value="£££",
            title="SELL",
            content="Sell a property...",
        ),
    ],
)
```