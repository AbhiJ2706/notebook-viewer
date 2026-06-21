#!/usr/bin/env python3
"""Replace legacy minimized comment shebangs with nbview-collapsed cell tags."""

from __future__ import annotations

import json
import sys
from pathlib import Path

LEGACY_MARKERS = (
    "# abhij2706.github.io:minimized",
    "// abhij2706.github.io:minimized",
    "abhij2706.github.io:minimized",
)
NBVIEW_COLLAPSED_TAG = "nbview-collapsed"


def join_source(source) -> str:
    return source if isinstance(source, str) else "".join(source)


def strip_legacy_minimized_line(source: list[str]) -> tuple[list[str], bool]:
    if not source:
        return source, False

    lines = list(source)
    for index, line in enumerate(lines):
        stripped = line.strip()
        if not stripped:
            continue
        if any(marker in stripped for marker in LEGACY_MARKERS):
            del lines[index]
            return lines, True
        break

    return lines, False


def migrate_notebook(path: Path) -> int:
    nb = json.loads(path.read_text(encoding="utf-8"))
    changed = 0

    for cell in nb.get("cells", []):
        if cell.get("cell_type") != "code":
            continue

        source = cell.get("source", [])
        if not any(marker in join_source(source) for marker in LEGACY_MARKERS):
            continue

        new_source, removed = strip_legacy_minimized_line(
            source if isinstance(source, list) else [source]
        )
        if not removed:
            continue

        cell["source"] = new_source
        metadata = cell.setdefault("metadata", {})
        tags = metadata.setdefault("tags", [])
        if NBVIEW_COLLAPSED_TAG not in tags:
            tags.append(NBVIEW_COLLAPSED_TAG)
        changed += 1

    if changed:
        path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    return changed


def main() -> None:
    targets = [Path(p) for p in sys.argv[1:]] or [
        Path(__file__).resolve().parents[2] / "portfolio-2025/public/notebooks/editor_2.ipynb"
    ]

    for path in targets:
        if not path.exists():
            raise SystemExit(f"Notebook not found: {path}")
        count = migrate_notebook(path)
        print(f"{path}: tagged {count} collapsed cell(s)")


if __name__ == "__main__":
    main()
