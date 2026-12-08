from __future__ import annotations

import re

from .model import Diagnostic, Node

OPEN_RE = re.compile(r"^:::(functions|function|decision|progression|step|slider|filterable-gallery|image-comparison|image-hotspots|hotspot)(?:\s+(.+?))?\s*$", re.I)
CLOSE_RE = re.compile(r"^:::\s*$")


def parse_document(text: str) -> tuple[Node, list[Diagnostic]]:
    root = Node("document", line_number=1)
    stack = [root]
    diagnostics: list[Diagnostic] = []
    plain: list[str] = []
    plain_start = 1

    def flush_plain() -> None:
        nonlocal plain, plain_start
        if plain:
            stack[-1].children.append(Node("markdown", lines=plain, line_number=plain_start))
            plain = []

    for number, line in enumerate(text.splitlines(), start=1):
        opened = OPEN_RE.match(line)
        if opened:
            flush_plain()
            node = Node(opened.group(1).lower(), (opened.group(2) or "").strip(), line_number=number)
            stack[-1].children.append(node)
            stack.append(node)
            plain_start = number + 1
            continue
        if CLOSE_RE.match(line):
            flush_plain()
            if len(stack) == 1:
                diagnostics.append(Diagnostic("error", "Unmatched closing container", number))
            else:
                stack.pop()
            plain_start = number + 1
            continue
        if not plain:
            plain_start = number
        plain.append(line)

    flush_plain()
    for node in stack[1:]:
        diagnostics.append(Diagnostic("error", f"Unclosed {node.kind} container", node.line_number))
    return root, diagnostics

   
    