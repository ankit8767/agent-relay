from pathlib import Path

import pytest

from pipekit.config import load_config
from pipekit.errors import ConfigError

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


@pytest.mark.parametrize("name", ["summarize.json", "summarize.yaml", "summarize.md"])
def test_every_format_loads(name):
    cfg = load_config(EXAMPLES / name)
    assert cfg.name == "summarize-and-shout"
    assert [s.agent for s in cfg.steps] == ["summarizer", "formatter"]


def test_formats_give_same_config():
    base = load_config(EXAMPLES / "summarize.json")
    for name in ("summarize.yaml", "summarize.md"):
        assert load_config(EXAMPLES / name) == base


def test_yml_extension(tmp_path):
    f = tmp_path / "p.yml"
    f.write_text((EXAMPLES / "summarize.yaml").read_text())
    assert load_config(f).name == "summarize-and-shout"


def test_markdown_front_matter(tmp_path):
    f = tmp_path / "p.md"
    f.write_text("---\n" + (EXAMPLES / "summarize.yaml").read_text() + "---\n\nnotes\n")
    assert len(load_config(f).steps) == 2


def test_markdown_without_config(tmp_path):
    f = tmp_path / "p.md"
    f.write_text("# just notes\n")
    with pytest.raises(ConfigError):
        load_config(f)


def test_bad_yaml(tmp_path):
    f = tmp_path / "p.yaml"
    f.write_text("name: [unclosed\n")
    with pytest.raises(ConfigError):
        load_config(f)


def test_unsupported_extension(tmp_path):
    f = tmp_path / "p.toml"
    f.write_text("x=1")
    with pytest.raises(ConfigError):
        load_config(f)
