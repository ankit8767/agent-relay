from pathlib import Path

from pipekit.cli import main

EXAMPLE = str(Path(__file__).parent.parent / "examples" / "summarize.json")


def test_cli_run_mock(capsys):
    assert main(["run", EXAMPLE, "--input", "a b c", "--mock"]) == 0
    assert "[mock]" in capsys.readouterr().out


def test_cli_tools(capsys):
    assert main(["tools"]) == 0
    assert "calculator" in capsys.readouterr().out


def test_cli_bad_config(tmp_path, capsys):
    bad = tmp_path / "bad.json"
    bad.write_text("{not json")
    assert main(["run", str(bad), "--mock"]) == 1
