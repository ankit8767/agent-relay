"""Command line interface."""
from __future__ import annotations

import argparse
import sys

from . import tools  # noqa: F401  (register built-ins)
from .config import load_config
from .errors import PipekitError
from .llm import MockLLM, OpenAICompatLLM
from .pipeline import run_pipeline
from .registry import default_registry


# Define CLI commands and flags
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pipekit")
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run a pipeline")
    run.add_argument("config")
    run.add_argument("--input", default="")
    run.add_argument("--mock", action="store_true", help="use the offline mock LLM")
    run.add_argument("--plugin", action="append", default=[],
                     help="module that registers extra tools")
    run.add_argument("--trace", action="store_true")

    sub.add_parser("tools", help="list available tools")
    return parser


# Entry point, returns exit code
def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        if args.command == "tools":
            print("\n".join(default_registry.names()))
            return 0
        for module in args.plugin:
            default_registry.load_plugin(module)
        config = load_config(args.config)
        llm = MockLLM() if args.mock else OpenAICompatLLM()
        result = run_pipeline(config, args.input, llm)
        if args.trace:
            for agent, out in result.trace:
                print(f"--- {agent}\n{out}")
        print(result.output)
        return 0
    except PipekitError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
