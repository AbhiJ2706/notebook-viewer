#!/usr/bin/env python3
"""Build a small demo notebook with nbview MIME directives (no Jupyter required)."""

from __future__ import annotations

import json
from pathlib import Path

from nbview.display import MIME
from nbview.schema import validate_directive

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "notebooks" / "nbview-demo.ipynb"


def display_output(payload: dict) -> dict:
    normalized = validate_directive(payload)
    return {
        "output_type": "display_data",
        "data": {
            MIME: normalized,
            "text/plain": ["[nbview output]"],
        },
        "metadata": {},
    }


def code_cell(source: str, outputs=None, *, tags=None) -> dict:
    metadata = {"tags": tags} if tags else {}
    return {
        "cell_type": "code",
        "execution_count": 1,
        "metadata": metadata,
        "outputs": outputs or [],
        "source": source if isinstance(source, list) else [source],
    }


def markdown_cell(text: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": text if isinstance(text, list) else [text],
    }


def build_notebook() -> dict:
    text_slider = validate_directive(
        {
            "version": 1,
            "kind": "slider",
            "collapsed": False,
            "frames": [
                {"type": "text", "value": "Frame 1\n⬜️⬛️🔴\nSnake at start"},
                {"type": "text", "value": "Frame 2\n⬜️✅🔴\nSnake moved"},
                {"type": "text", "value": "Frame 3\n⬜️🟩🔴\nSnake growing"},
            ],
        }
    )

    collapsed_slider = validate_directive(
        {
            "version": 1,
            "kind": "slider",
            "collapsed": True,
            "frames": [{"type": "text", "value": "Hidden until expanded"}],
        }
    )

    return {
        "nbformat": 4,
        "nbformat_minor": 5,
        "metadata": {
            "title": "nbview Demo",
            "authors": ["notebook-renderer"],
            "date": "2026-06-20",
        },
        "cells": [
            markdown_cell(
                "# nbview Demo\n\n"
                "This notebook uses structured `application/vnd.nbview.v1+json` directives "
                "instead of stdout shebang strings."
            ),
            markdown_cell("## Text slider (MIME directive)"),
            code_cell(
                "from nbview import Slider\n\n"
                "with Slider() as s:\n"
                "    s.text('Frame 1...').text('Frame 2...').text('Frame 3...')",
                [display_output(text_slider)],
            ),
            markdown_cell("## Collapsed code cell (`nbview-collapsed` tag)"),
            code_cell(
                "# long setup code...\nimport torch\nprint('ready')",
                [{"output_type": "stream", "name": "stdout", "text": ["ready\n"]}],
                tags=["nbview-collapsed"],
            ),
            markdown_cell("## Collapsed slider output"),
            code_cell(
                "Slider().text('Hidden until expanded').show(collapsed=True)",
                [display_output(collapsed_slider)],
            ),
        ],
    }


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(build_notebook(), indent=1) + "\n", encoding="utf-8")
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
