from __future__ import annotations

from dataclasses import dataclass

from .model import Diagnostic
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
    def convert(self, source: str) -> ConversionResult:
        root, diagnostics = parse_document(source)
        diagnostics.extend(validate(root))
        if any(item.level == "error" for item in diagnostics):
            return ConversionResult("", diagnostics)
        return ConversionResult(render_node(root), diagnostics)
