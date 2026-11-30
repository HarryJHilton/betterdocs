"""Accessible Mermaid route lightbox renderer for the BetterDocs converter.

This is the first implementation slice for the semantic Markdown converter.
It converts one canonical Mermaid source block into an inline rendering and an
expanded modal rendering without changing the Mermaid topology.
"""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from html import escape
import re


_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _slug(value: str) -> str:
    value = _SLUG_RE.sub("-", value.lower()).strip("-")
    return value or "route"


@dataclass(frozen=True)
class MermaidRoute:
    name: str
    source: str
    modifier: str | None = None

    @property
    def slug(self) -> str:
        return _slug(self.modifier or self.name)

    @property
    def instance_id(self) -> str:
        digest = sha256(f"{self.name}\n{self.source}".encode("utf-8")).hexdigest()[:10]
        return f"guide-route-{self.slug}-{digest}"


def render_mermaid_lightbox(route: MermaidRoute) -> str:
    """Return deterministic, accessible HTML for one expandable Mermaid route."""
    name = route.name.strip() or "Route"
    source = route.source.strip()
    if not source:
        raise ValueError("Mermaid source must not be empty")

    instance = route.instance_id
    dialog_id = f"{instance}-dialog"
    title_id = f"{instance}-title"
    safe_name = escape(name)
    safe_source = escape(source)
    modifier_class = f" guide-route-{escape(route.slug)}" if route.slug else ""

    return f'''<figure class="guide-route{modifier_class}" data-guide-route="{escape(route.slug)}">
  <div class="guide-route-inline">
    <button class="guide-route-visual" type="button" aria-label="Enlarge {safe_name} route" aria-haspopup="dialog" aria-controls="{dialog_id}">
      <pre class="mermaid">{safe_source}</pre>
    </button>
    <button class="guide-route-expand" type="button" aria-label="Enlarge {safe_name} route" aria-haspopup="dialog" aria-controls="{dialog_id}" title="View larger">
      <span aria-hidden="true">&#128269;</span>
    </button>
  </div>
  <dialog class="guide-route-lightbox" id="{dialog_id}" role="dialog" aria-modal="true" aria-labelledby="{title_id}">
    <div class="guide-route-lightbox-content">
      <h2 class="guide-route-lightbox-title" id="{title_id}">{safe_name} route</h2>
      <button class="guide-route-close" type="button" aria-label="Close {safe_name} route">Close</button>
      <pre class="mermaid">{safe_source}</pre>
    </div>
  </dialog>
</figure>'''


LIGHTBOX_SCRIPT = r'''(() => {
  const roots = document.querySelectorAll('.guide-route');
  roots.forEach((root) => {
    const dialog = root.querySelector('.guide-route-lightbox');
    const openers = root.querySelectorAll('.guide-route-visual, .guide-route-expand');
    const close = root.querySelector('.guide-route-close');
    if (!dialog || !close || openers.length === 0) return;

    let opener = null;
    const openDialog = (event) => {
      opener = event.currentTarget;
      if (typeof dialog.showModal === 'function') dialog.showModal();
      else dialog.setAttribute('open', '');
      close.focus();
    };
    const closeDialog = () => {
      if (typeof dialog.close === 'function') dialog.close();
      else dialog.removeAttribute('open');
      if (opener) opener.focus();
    };

    openers.forEach((button) => button.addEventListener('click', openDialog));
    close.addEventListener('click', closeDialog);
    dialog.addEventListener('click', (event) => {
      if (event.target === dialog) closeDialog();
    });
    dialog.addEventListener('cancel', (event) => {
      event.preventDefault();
      closeDialog();
    });
  });
})();'''
