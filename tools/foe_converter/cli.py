from __future__ import annotations

import argparse
from pathlib import Path

from .converter import Converter


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert clean Obsidian Markdown to BetterDocs block markup")
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()

    result = Converter().convert(args.source.read_text(encoding="utf-8"))
    for item in result.diagnostics:
        print(f"{item.level.upper()} line {item.line_number}: {item.message}")
    if result.has_errors:
        return 1
    args.destination.write_text(result.output + "\n", encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
