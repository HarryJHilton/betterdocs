from __future__ import annotations

from .model import Diagnostic, Node


def _has_heading(node: Node) -> bool:
    return any(
        line.lstrip().startswith("#")
        for child in node.children if child.kind == "markdown"
        for line in child.lines
    )


def _hotspot_args(argument: str) -> dict[str, str]:
    import shlex

    values: dict[str, str] = {}
    for item in shlex.split(argument):
        if "=" in item:
            key, value = item.split("=", 1)
            values[key] = value
    return values


def _hotspot_has_content(node: Node) -> bool:
    for child in node.children:
        if child.kind != "markdown":
            continue
        for line in child.lines:
            stripped = line.strip()
            if stripped and not stripped.startswith("#"):
                return True
    return False

def validate(root: Node) -> list[Diagnostic]:
    diagnostics: list[Diagnostic] = []

    def visit(node: Node, parent: Node | None) -> None:
        if node.kind == "hotspot":
            if parent is None or parent.kind != "image-hotspots":
                diagnostics.append(Diagnostic("error", "hotspot must be inside image-hotspots", node.line_number))

            args = _hotspot_args(node.argument)

            for axis in ("x", "y"):
                raw_value = args.get(axis)
                try:
                    value = float(raw_value) if raw_value is not None else None
                except ValueError:
                    value = None

                if value is None or not 0 <= value <= 100:
                    diagnostics.append(
                        Diagnostic(
                            "error",
                            f"hotspot {axis} must be between 0 and 100",
                            node.line_number,
                        )
                    )

            marker = args.get("marker", "")
            if marker not in {"icon", "text"}:
                diagnostics.append(
                    Diagnostic(
                        "error",
                        f"unsupported hotspot marker type: {marker}",
                        node.line_number,
                    )
                )
            elif marker == "icon" and not args.get("icon"):
                diagnostics.append(Diagnostic("error", "icon hotspot requires icon", node.line_number))
            elif marker == "text" and not args.get("text"):
                diagnostics.append(Diagnostic("error", "text hotspot requires text", node.line_number))

            if not _has_heading(node):
                diagnostics.append(Diagnostic("error", "hotspot requires a tooltip heading", node.line_number))

            if not _hotspot_has_content(node):
                diagnostics.append(Diagnostic("error", "hotspot requires tooltip content", node.line_number))

        elif node.kind == "image-hotspots":
            image_count = sum(
                1
                for child in node.children
                if child.kind == "markdown"
                for line in child.lines
                if line.strip().startswith("![[") and line.strip().endswith("]]")
            )
            if image_count != 1:
                diagnostics.append(
                    Diagnostic(
                        "error",
                        "image-hotspots requires exactly one image",
                        node.line_number,
                    )
                )

            count = sum(child.kind == "hotspot" for child in node.children)
            if count < 1:
                diagnostics.append(
                    Diagnostic(
                        "error",
                        "image-hotspots requires at least one hotspot",
                        node.line_number,
                    )
                )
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
