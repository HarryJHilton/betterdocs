# Mermaid lightbox acceptance tests

These tests apply to CITY, INVENTORY, BUILDING MANAGEMENT and any later converter-generated Mermaid route that uses the shared lightbox contract.

## Magnifier

- A small magnifier is present on or immediately beside every expandable Mermaid route.
- The magnifier does not cover route nodes, labels, arrows or other interactive controls.
- The magnifier is a native keyboard-focusable button.
- Its accessible name is `Enlarge [route name] route`.
- Its optional tooltip is `View larger`.
- The icon itself is hidden from assistive technology because the button already has an accessible name.
- The magnifier and the diagram open the same modal instance.
- The magnifier has no decorative animation and does not visually dominate the route.

## Opening and closing

- Clicking or tapping the route opens the modal.
- Activating the magnifier by mouse, touch, Enter or Space opens the same modal.
- The modal has an accessible title derived from the route name.
- A visible Close control closes the modal.
- Escape closes the modal.
- Backdrop click or tap closes it when the site permits that convention.
- Closing restores focus to the control that opened the modal.
- Opening and closing preserve the underlying page position.

## Diagram integrity

- The inline and modal diagrams are generated from the same Mermaid source.
- Conversion does not alter node order, branching, labels or topology to make a diagram fit.
- The inline visual remains inside its owning function column and cannot create page-level horizontal scrolling.
- The modal presents the complete diagram at a useful scale and permits internal scrolling only when needed.
- Supporting prose remains sufficient if the visual cannot be used.

## Responsive cases

- CITY remains legible inline and can also be enlarged.
- INVENTORY preserves both branches inline and in the modal.
- BUILDING MANAGEMENT preserves all four branches and the convergence on VIEW; it is the over-width stress test.
- When the function columns stack, each route and magnifier remain with the owning function.

## Failure behaviour

- Empty or invalid Mermaid does not produce an empty figure or broken lightbox.
- The converter retains a textual route fallback and records a warning.
- One failed route does not disable valid lightboxes elsewhere on the page.
