"""nbview — structured display directives for web notebook renderers."""

from nbview.display import MIME, VERSION, show_collapsed, show_slider
from nbview.slider import Slider, capture_stdout
from nbview.schema import validate_directive

NBVIEW_COLLAPSED_TAG = "nbview-collapsed"

__all__ = [
    "MIME",
    "VERSION",
    "Slider",
    "NBVIEW_COLLAPSED_TAG",
    "capture_stdout",
    "show_collapsed",
    "show_slider",
    "validate_directive",
]
