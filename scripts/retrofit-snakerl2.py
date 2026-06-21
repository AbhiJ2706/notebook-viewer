#!/usr/bin/env python3
"""Retrofit SnakeRL2.ipynb: replace legacy shebangs with nbview source + MIME outputs."""

from __future__ import annotations

import copy
import json
import re
from pathlib import Path
from typing import Any

from nbview.display import MIME
from nbview.schema import validate_directive

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("/Users/abhijain/Documents/GitHub/portfolio-2025/public/notebooks/SnakeRL2.ipynb")
OUT = ROOT / "public" / "notebooks" / "SnakeRL2-nbview.ipynb"

LEGACY = {
    "SLIDER_START": "abhij2706.github.io:start#slider",
    "SLIDER_END": "abhij2706.github.io:end#slider",
    "FRAME_START": "abhij2706.github.io:frame#start",
    "FRAME_END": "abhij2706.github.io:frame#end",
}

PRETTY_PRINT_GRID = '''    def _render_grid_lines(self):
        snake_count = 0
        lines = []
        for i, y in enumerate(self.grid, 0):
            row = []
            for j, xy in enumerate(y, 0):
                if i == 0 or i == self.n - 1:
                    row.append("⬜️")
                elif j == 0 or j == self.n - 1:
                    row.append("⬜️")
                elif xy == -1 and i == self.snake[0].x and j == self.snake[0].y:
                    row.append("✅")
                elif xy == 1:
                    row.append("🔴")
                elif xy == -1:
                    snake_count = 0
                    for l, k in enumerate(self.snake, 0):
                        if i == k.x and j == k.y:
                            snake_count = l
                            break
                    row.append("🟢" if self._determine_corner(snake_count) else "🟩")
                else:
                    row.append("⬛️")
            lines.append("".join(row))
        return lines

    def _pretty_print_grid(self, slider=None):
        text = chr(10).join(self._render_grid_lines())
        if slider is not None:
            slider.text(text)
        else:
            print(text)
'''

PREDICT_OLD = '''    def predict(self, output_grid=False):
        self.game._initialize_game()
        (s, a, r, s2) = (None, None, None, None)
        game_length = 0
        if output_grid:
            self.game._pretty_print_grid()
        while r != -1:
            action = torch.argmax(self.online_network(torch.tensor(self.game.get_current_state(), dtype=torch.float32)))
            (s, a, r, s2) = self.game.execute_action(action)
            game_length += 1
            if output_grid:
                self.game._pretty_print_grid()
        if output_grid:
            print("Game length:", game_length)
        return game_length'''

PREDICT_NEW = '''    def predict(self, output_grid=False, slider=None):
        self.game._initialize_game()
        (s, a, r, s2) = (None, None, None, None)
        game_length = 0
        if output_grid:
            self.game._pretty_print_grid(slider=slider)
        while r != -1:
            action = torch.argmax(self.online_network(torch.tensor(self.game.get_current_state(), dtype=torch.float32)))
            (s, a, r, s2) = self.game.execute_action(action)
            game_length += 1
            if output_grid:
                self.game._pretty_print_grid(slider=slider)
        if output_grid:
            print("Game length:", game_length)
        return game_length'''

PREDICT_V3_OLD = '''    def predict(self, output_grid=False):
        self.game._initialize_game()
        (s, a, r, s2) = (None, None, None, None)
        game_length = 0
        if output_grid:
            self.game._pretty_print_grid()
        while r != -1:
            action = torch.argmax(self.forward_online(torch.tensor(self.game.get_current_state(), dtype=torch.float32), train=False))
            (s, a, r, s2) = self.game.execute_action(action)
            game_length += 1
            if output_grid:
                self.game._pretty_print_grid()
        if output_grid:
            print("Game length:", game_length)
        return game_length'''

PREDICT_V3_NEW = '''    def predict(self, output_grid=False, slider=None):
        self.game._initialize_game()
        (s, a, r, s2) = (None, None, None, None)
        game_length = 0
        if output_grid:
            self.game._pretty_print_grid(slider=slider)
        while r != -1:
            action = torch.argmax(self.forward_online(torch.tensor(self.game.get_current_state(), dtype=torch.float32), train=False))
            (s, a, r, s2) = self.game.execute_action(action)
            game_length += 1
            if output_grid:
                self.game._pretty_print_grid(slider=slider)
        if output_grid:
            print("Game length:", game_length)
        return game_length'''

SLIDER_CELL_SOURCES = {
    20: (
        "from nbview import Slider\n\n"
        "with Slider() as slider:\n"
        "    dqn_v1.game.reset_aggregate_analytics()\n"
        "    dqn_v1.predict(output_grid=True, slider=slider)\n"
    ),
    21: (
        "from nbview import Slider\n\n"
        "with Slider() as slider:\n"
        "    dqn_v2.game.reset_aggregate_analytics()\n"
        "    dqn_v2.predict(output_grid=True, slider=slider)\n"
    ),
    22: (
        "from nbview import Slider\n\n"
        "with Slider() as slider:\n"
        "    dqn_v3.game.reset_aggregate_analytics()\n"
        "    dqn_v3.predict(output_grid=True, slider=slider)\n"
    ),
}


def join_text(text: Any) -> str:
    if isinstance(text, str):
        return text
    if isinstance(text, list):
        return "".join(text)
    return ""


def parse_legacy_text_slider(text: str) -> tuple[list[dict[str, str]], str | None]:
    """Return MIME frames and optional trailing stream text (e.g. game length)."""
    if LEGACY["SLIDER_START"] not in text:
        return [], None

    after = text.split(LEGACY["SLIDER_START"], 1)[1]
    end_idx = after.index(LEGACY["SLIDER_END"])
    block = after[:end_idx]

    frames: list[dict[str, str]] = []
    for part in block.split(LEGACY["FRAME_START"])[1:]:
        content, _, tail = part.partition(LEGACY["FRAME_END"])
        frames.append({"type": "text", "value": content.strip()})

    trailing = block.split(LEGACY["FRAME_END"])[-1].strip() if LEGACY["FRAME_END"] in block else None
    trailing = trailing or None
    return frames, trailing


def make_slider_output(frames: list[dict[str, str]], *, collapsed: bool = False) -> dict:
    payload = validate_directive(
        {
            "version": 1,
            "kind": "slider",
            "collapsed": collapsed,
            "frames": frames,
        }
    )
    return {
        "output_type": "display_data",
        "data": {
            MIME: payload,
            "text/plain": [f"[nbview slider: {len(frames)} frames]"],
        },
        "metadata": {},
    }


def make_stream_output(text: str, name: str = "stdout") -> dict:
    return {
        "output_type": "stream",
        "name": name,
        "text": [text if text.endswith("\n") else text + "\n"],
    }


def transform_outputs(outputs: list[dict]) -> list[dict]:
    new_outputs: list[dict] = []
    for output in outputs:
        if output.get("output_type") != "stream":
            new_outputs.append(copy.deepcopy(output))
            continue

        text = join_text(output.get("text", ""))
        frames, trailing = parse_legacy_text_slider(text)
        if not frames:
            cleaned = text
            for marker in LEGACY.values():
                cleaned = cleaned.replace(marker, "")
            if cleaned.strip():
                new_outputs.append({**copy.deepcopy(output), "text": [cleaned]})
            continue

        new_outputs.append(make_slider_output(frames))
        if trailing:
            new_outputs.append(make_stream_output(trailing))

    return new_outputs


def replace_pretty_print_grid(source: str) -> str:
    if "_pretty_print_grid" not in source:
        return source
    pattern = re.compile(
        r"    def _pretty_print_grid\(self\):.*?        print\(\"abhij2706\.github\.io:frame#end\"\)\n",
        re.DOTALL,
    )
    if not pattern.search(source):
        return source
    return pattern.sub(PRETTY_PRINT_GRID, source, count=1)


def transform_source(source: str) -> str:
    source = replace_pretty_print_grid(source)
    source = source.replace(PREDICT_OLD, PREDICT_NEW)
    source = source.replace(PREDICT_V3_OLD, PREDICT_V3_NEW)
    source = source.replace('print("abhij2706.github.io:start#slider")\n', "")
    source = source.replace('print("abhij2706.github.io:end#slider")\n', "")
    source = source.replace('print("abhij2706.github.io:start#slider")', "")
    source = source.replace('print("abhij2706.github.io:end#slider")', "")
    return source


def to_source_lines(text: str) -> list[str]:
    if not text:
        return []
    lines = text.splitlines(keepends=True)
    return lines if lines else [text]


def retrofit_notebook(nb: dict) -> dict:
    out = copy.deepcopy(nb)
    out.setdefault("metadata", {})["nbview_retrofit"] = "v1"

    imports_done = False
    for index, cell in enumerate(out["cells"]):
        if cell.get("cell_type") != "code":
            continue

        source = join_text(cell.get("source", []))
        if not imports_done and "import torch" in source and "from nbview import Slider" not in source:
            source = source.rstrip() + "\nfrom nbview import Slider\n"
            imports_done = True

        if index in SLIDER_CELL_SOURCES:
            source = SLIDER_CELL_SOURCES[index]
        else:
            source = transform_source(source)

        cell["source"] = to_source_lines(source)

        if LEGACY["SLIDER_START"] in json.dumps(cell.get("outputs", [])):
            cell["outputs"] = transform_outputs(cell.get("outputs", []))

    return out


def main() -> None:
    if not SOURCE.exists():
        raise SystemExit(f"Source notebook not found: {SOURCE}")

    nb = json.loads(SOURCE.read_text(encoding="utf-8"))
    retrofitted = retrofit_notebook(nb)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(retrofitted, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    legacy_outputs = sum(
        1
        for cell in retrofitted["cells"]
        if LEGACY["SLIDER_START"] in json.dumps(cell.get("outputs", []))
    )
    mime_outputs = sum(
        1
        for cell in retrofitted["cells"]
        for output in cell.get("outputs", [])
        if output.get("data", {}).get(MIME)
    )

    print(f"Wrote {OUT}")
    print(f"  cells: {len(retrofitted['cells'])}")
    print(f"  MIME slider outputs: {mime_outputs}")
    print(f"  remaining legacy outputs: {legacy_outputs}")
    if legacy_outputs:
        raise SystemExit("Retrofit incomplete: legacy markers remain in outputs")


if __name__ == "__main__":
    main()
