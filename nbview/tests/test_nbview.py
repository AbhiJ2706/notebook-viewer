import pytest

from nbview.schema import DirectiveValidationError, validate_directive
from nbview.slider import Slider


def test_validate_slider_directive():
    payload = validate_directive(
        {
            "version": 1,
            "kind": "slider",
            "collapsed": False,
            "frames": [{"type": "text", "value": "hello"}],
        }
    )
    assert payload["kind"] == "slider"
    assert payload["frames"][0]["value"] == "hello"


def test_validate_rejects_empty_frames():
    with pytest.raises(DirectiveValidationError):
        validate_directive(
            {
                "version": 1,
                "kind": "slider",
                "frames": [],
            }
        )


def test_slider_builder_accumulates_frames():
    slider = Slider()
    slider.text("a").text("b")
    assert len(slider._frames) == 2


def test_slider_capture_stdout():
    slider = Slider()
    slider.capture(print, "hello", "world")
    assert "hello world" in slider._frames[0]["value"]
