import pytest

from pipekit import tools  # noqa: F401
from pipekit.errors import ToolError
from pipekit.registry import ToolRegistry, default_registry


def test_calculator():
    assert default_registry.get("calculator")("2 + 3 * 4") == "14"


def test_calculator_rejects_unsafe():
    with pytest.raises(ToolError):
        default_registry.get("calculator")("__import__('os')")


def test_word_count():
    assert default_registry.get("word_count")("a b c") == "3"


def test_custom_registry_and_unknown():
    reg = ToolRegistry()

    @reg.register("hi")
    def hi(_: str) -> str:
        return "hi"

    assert reg.get("hi")("") == "hi"
    with pytest.raises(ToolError):
        reg.get("nope")
