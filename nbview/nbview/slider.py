"""High-level helpers for building slider directives in notebooks."""

from __future__ import annotations

import base64
import contextlib
from io import StringIO
from typing import Iterator

from nbview.display import show_slider


@contextlib.contextmanager
def capture_stdout() -> Iterator[StringIO]:
    """Capture stdout inside a `with` block (useful for legacy print-based frames)."""
    buffer = StringIO()
    with contextlib.redirect_stdout(buffer):
        yield buffer


class Slider:
    """Build a frame-by-frame slider and emit a single validated MIME directive."""

    def __init__(self) -> None:
        self._frames: list[dict[str, str]] = []

    def text(self, content: str) -> Slider:
        if not isinstance(content, str) or not content:
            raise ValueError("slider frame text must be a non-empty string")
        self._frames.append({"type": "text", "value": content})
        return self

    def capture(self, fn, *args, **kwargs) -> Slider:
        """Run `fn` while capturing its stdout and append as a text frame."""
        with capture_stdout() as buf:
            fn(*args, **kwargs)
        captured = buf.getvalue()
        if not captured:
            raise ValueError("captured frame produced no stdout")
        return self.text(captured)

    def figure(self, fig=None) -> Slider:
        """Append the current (or given) matplotlib figure as a PNG frame."""
        try:
            import io

            from matplotlib import pyplot as plt
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError("slider.figure() requires matplotlib") from exc

        figure = fig or plt.gcf()
        buf = io.BytesIO()
        figure.savefig(buf, format="png", bbox_inches="tight")
        plt.close(figure)
        encoded = base64.b64encode(buf.getvalue()).decode("ascii")
        self._frames.append({"type": "image/png", "value": encoded})
        return self

    def show(self, *, collapsed: bool = False) -> dict:
        if not self._frames:
            raise ValueError("slider has no frames; add frames before calling show()")
        payload = show_slider(self._frames, collapsed=collapsed)
        self._frames = []
        return payload

    def __enter__(self) -> Slider:
        return self

    def __exit__(self, exc_type, exc, tb) -> bool:
        if exc_type is None:
            self.show()
        return False
