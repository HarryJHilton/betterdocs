from __future__ import annotations

from dataclasses import dataclass

from .model import Diagnostic
from .media import MediaResolver
from .parser import parse_document
from .renderers.semantic import render_node
from .validation import validate


@dataclass(slots=True)
class ConversionResult:
    output: str
    diagnostics: list[Diagnostic]

    @property
    def has_errors(self) -> bool:
        return any(item.level == "error" for item in self.diagnostics)


class Converter:
    def __init__(self, media_resolver: MediaResolver | None = None):
        self.media_resolver = media_resolver

    def convert(self, source: str) -> ConversionResult:
        root, diagnostics = parse_document(source)
        diagnostics.extend(validate(root))

        if any(item.level == "error" for item in diagnostics):
            return ConversionResult("", diagnostics)

        return ConversionResult(
            render_node(root, media_resolver=self.media_resolver),
            diagnostics,
        )
        