from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class Node:
    kind: str
    argument: str = ""
    lines: list[str] = field(default_factory=list)
    children: list["Node"] = field(default_factory=list)
    line_number: int = 0


@dataclass(slots=True)
class Diagnostic:
    level: str
    message: str
    line_number: int = 0
