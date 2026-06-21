# nbview

Python library for structured notebook outputs consumed by [notebook-renderer](../README.md).

**Full documentation:** see the [root README](../README.md) (installation, distribution, MIME schema, migration).

## Quick reference

```python
from nbview import Slider, NBVIEW_COLLAPSED_TAG

with Slider() as slider:
    slider.text("frame one")
    slider.capture(my_print_fn)
    slider.figure()  # requires matplotlib
```

Publishes `application/vnd.nbview.v1+json` via IPython's display system.

## Install

```bash
pip install -e "./nbview[dev]"   # from repo root
```

## API

| Symbol | Description |
|--------|-------------|
| `Slider` | Context manager / builder for frame sliders |
| `Slider.text(str)` | Append a text frame |
| `Slider.capture(fn, *args)` | Run `fn`, capture stdout as a text frame |
| `Slider.figure(fig=None)` | Append matplotlib figure as PNG frame |
| `Slider.show(collapsed=False)` | Validate and publish MIME directive |
| `capture_stdout()` | Context manager for manual stdout capture |
| `show_slider(frames, collapsed=False)` | Publish a slider without the builder |
| `validate_directive(payload)` | Schema validation (raises `DirectiveValidationError`) |
| `MIME` | `application/vnd.nbview.v1+json` |
| `NBVIEW_COLLAPSED_TAG` | `"nbview-collapsed"` — use as Jupyter cell tag |

## Tests

```bash
PYTHONPATH=nbview python -m pytest nbview/tests -q
```
