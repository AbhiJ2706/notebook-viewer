"""Publish validated nbview directives through IPython's display system."""

from __future__ import annotations

from typing import Any

from nbview.schema import VERSION, validate_directive

MIME = "application/vnd.nbview.v1+json"


def _fallback_text(payload: dict[str, Any]) -> str:
    kind = payload.get("kind")
    if kind == "slider":
        count = len(payload.get("frames", []))
        suffix = " (collapsed)" if payload.get("collapsed") else ""
        return f"[nbview slider: {count} frame{'s' if count != 1 else ''}{suffix}]"
    if kind == "collapsed":
        return "[nbview collapsed output]"
    return "[nbview output]"


def publish_directive(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate and publish a directive. Returns the normalized payload."""
    normalized = validate_directive(payload)
    try:
        from IPython.display import display
    except ImportError as exc:  # pragma: no cover - exercised in notebooks only
        raise RuntimeError("nbview requires IPython (install ipython or run inside Jupyter)") from exc

    display({MIME: normalized, "text/plain": _fallback_text(normalized)}, raw=True)
    return normalized


def show_slider(frames: list[dict[str, str]], *, collapsed: bool = False) -> dict[str, Any]:
    return publish_directive(
        {
            "version": VERSION,
            "kind": "slider",
            "collapsed": collapsed,
            "frames": frames,
        }
    )


def show_collapsed(directive: dict[str, Any]) -> dict[str, Any]:
    nested = validate_directive({**directive, "collapsed": directive.get("collapsed", False)})
    return publish_directive(
        {
            "version": VERSION,
            "kind": "collapsed",
            "directive": nested,
        }
    )
