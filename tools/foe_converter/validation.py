from __future__ import annotations

from .model import Diagnostic, Node


def _has_heading(node: Node) -> bool:
    return any(
        line.lstrip().startswith("#")
        for child in node.children if child.kind == "markdown"
        for line in child.lines
    )


def validate(root: Node) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []

    def visit(node: Node, parent: Node | None) -> None:
        if node.kind == "function":
            if parent is None or parent.kind != "functions":
                diagnostics.append(Diagnostic("error", "function must be inside functions", node.line_number))
            if not _has_heading(node):
                diagnostics.append(Diagnostic("warning", "function has no heading", node.line_number))
        elif node.kind == "step":
            if parent is None or parent.kind != "progression":
                diagnostics.append(Diagnostic("error", "step must be inside progression", node.line_number))
            if not _has_heading(node):
                diagnostics.append(Diagnostic("warning", "step has no heading", node.line_number))
        elif node.kind == "functions":
            count = sum(child.kind == "function" for child in node.children)
            if count < 2:
                diagnostics.append(Diagnostic("error", "functions requires at least two function children", node.line_number))
        elif node.kind == "progression":
            count = sum(child.kind == "step" for child in node.children)
            if count < 2:
                diagnostics.append(Diagnostic("error", "progression requires at least two steps", node.line_number))
        for child in node.children:
            visit(child, node)

    visit(root, None)
    return diagnostics
