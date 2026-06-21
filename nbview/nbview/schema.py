"""JSON schema validation for nbview display directives."""

from __future__ import annotations

from typing import Any

VERSION = 1
ALLOWED_KINDS = frozenset({"slider", "collapsed"})
ALLOWED_FRAME_TYPES = frozenset({"text", "image/png", "image/jpeg"})


class DirectiveValidationError(ValueError):
    """Raised when a directive payload fails schema validation."""


def _require(condition: bool, message: str) -> None:
    if not condition:
        raise DirectiveValidationError(message)


def validate_frame(frame: Any, *, index: int) -> dict[str, Any]:
    _require(isinstance(frame, dict), f"frames[{index}] must be an object")
    frame_type = frame.get("type")
    _require(
        frame_type in ALLOWED_FRAME_TYPES,
        f"frames[{index}].type must be one of {sorted(ALLOWED_FRAME_TYPES)}",
    )
    value = frame.get("value")
    _require(isinstance(value, str) and value, f"frames[{index}].value must be a non-empty string")
    return {"type": frame_type, "value": value}


def validate_directive(payload: Any) -> dict[str, Any]:
    """Validate and normalize an nbview directive payload."""
    _require(isinstance(payload, dict), "directive must be an object")

    version = payload.get("version")
    _require(version == VERSION, f"unsupported directive version: {version!r}")

    kind = payload.get("kind")
    _require(kind in ALLOWED_KINDS, f"unsupported directive kind: {kind!r}")

    collapsed = payload.get("collapsed", False)
    _require(isinstance(collapsed, bool), "collapsed must be a boolean")

    if kind == "slider":
        frames = payload.get("frames")
        _require(isinstance(frames, list) and frames, "slider.frames must be a non-empty list")
        normalized_frames = [validate_frame(frame, index=i) for i, frame in enumerate(frames)]
        return {
            "version": VERSION,
            "kind": "slider",
            "collapsed": collapsed,
            "frames": normalized_frames,
        }

    nested = payload.get("directive")
    _require(isinstance(nested, dict), "collapsed.directive must be an object")
    normalized_nested = validate_directive(nested)
    return {
        "version": VERSION,
        "kind": "collapsed",
        "collapsed": True,
        "directive": normalized_nested,
    }
