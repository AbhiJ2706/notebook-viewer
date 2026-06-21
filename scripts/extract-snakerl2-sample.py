#!/usr/bin/env python3
"""Extract a small excerpt from SnakeRL2.ipynb for renderer testing (legacy shebangs)."""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("/Users/abhijain/Documents/GitHub/portfolio-2025/public/notebooks/SnakeRL2.ipynb")
OUT = ROOT / "public" / "notebooks" / "SnakeRL2-sample.ipynb"

MARKER = "abhij2706.github.io:start#slider"


def main() -> None:
    nb = json.loads(SOURCE.read_text(encoding="utf-8"))
    intro = nb["cells"][0]
    slider_cells = []
    for cell in nb["cells"]:
        if cell.get("cell_type") != "code":
            continue
        blob = json.dumps(cell.get("outputs", []))
        if MARKER in blob:
            slider_cells.append(cell)
            if len(slider_cells) >= 1:
                break

    if not slider_cells:
        raise SystemExit("No slider cells found in source notebook")

    sample = {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "title": "SnakeRL2 slider excerpt (legacy shebangs)",
            "authors": ["Abhi Jain"],
        },
        "cells": [
            intro,
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": ["### Legacy slider output\n\nThis cell uses stdout shebang markers from the original portfolio renderer.\n"],
            },
            slider_cells[0],
        ],
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(sample, indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} ({len(sample['cells'])} cells)")


if __name__ == "__main__":
    main()
