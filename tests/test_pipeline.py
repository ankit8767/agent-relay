from pathlib import Path

from pipekit import tools  # noqa: F401
from pipekit.config import load_config, parse_config
from pipekit.llm import MockLLM
from pipekit.pipeline import run_pipeline


def test_example_pipeline_runs():
    cfg = load_config(Path(__file__).parent.parent / "examples" / "summarize.json")
    result = run_pipeline(cfg, "hello brave new world", MockLLM())
    assert "[mock]" in result.output
    assert "4" in result.trace[0][1]  # word_count tool expanded
    assert result.variables["summary"] == result.trace[0][1]


def test_disallowed_tool_is_blocked():
    cfg = parse_config({
        "name": "p",
        "agents": [{"name": "a", "instructions": "x", "tools": []}],
        "steps": [{"agent": "a", "input": "{{tool:uppercase|hi}}"}],
    })
    result = run_pipeline(cfg, "", MockLLM())
    assert "not allowed" in result.output
