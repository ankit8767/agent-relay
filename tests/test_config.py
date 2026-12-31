import pytest

from pipekit.config import parse_config
from pipekit.errors import ConfigError

VALID = {
    "name": "p",
    "agents": [{"name": "a", "instructions": "x"}],
    "steps": [{"agent": "a"}],
}


def test_parse_valid():
    cfg = parse_config(VALID)
    assert cfg.name == "p" and "a" in cfg.agents and len(cfg.steps) == 1


def test_missing_key():
    with pytest.raises(ConfigError):
        parse_config({"name": "p"})


def test_unknown_agent():
    bad = {**VALID, "steps": [{"agent": "ghost"}]}
    with pytest.raises(ConfigError):
        parse_config(bad)


def test_duplicate_agent():
    bad = {**VALID, "agents": VALID["agents"] * 2}
    with pytest.raises(ConfigError):
        parse_config(bad)
