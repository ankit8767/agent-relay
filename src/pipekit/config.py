"""Load and validate pipeline configuration."""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from .errors import ConfigError

SUPPORTED = (".json", ".yaml", ".yml", ".md")


@dataclass
class AgentSpec:
    name: str
    instructions: str
    tools: list[str] = field(default_factory=list)
    temperature: float = 0.2


@dataclass
class StepSpec:
    agent: str
    input: str = "{previous}"
    save_as: str | None = None


@dataclass
class PipelineConfig:
    name: str
    agents: dict[str, AgentSpec]
    steps: list[StepSpec]


# Validate dict, build config
def parse_config(data: dict) -> PipelineConfig:
    if not isinstance(data, dict):
        raise ConfigError("config root must be an object")
    for key in ("name", "agents", "steps"):
        if key not in data:
            raise ConfigError(f"missing required key: {key}")

    agents: dict[str, AgentSpec] = {}
    for item in data["agents"]:
        if "name" not in item or "instructions" not in item:
            raise ConfigError("each agent needs 'name' and 'instructions'")
        spec = AgentSpec(
            name=item["name"],
            instructions=item["instructions"],
            tools=list(item.get("tools", [])),
            temperature=float(item.get("temperature", 0.2)),
        )
        if spec.name in agents:
            raise ConfigError(f"duplicate agent: {spec.name}")
        agents[spec.name] = spec

    steps = []
    for item in data["steps"]:
        step = StepSpec(
            agent=item["agent"],
            input=item.get("input", "{previous}"),
            save_as=item.get("save_as"),
        )
        if step.agent not in agents:
            raise ConfigError(f"step references unknown agent: {step.agent}")
        steps.append(step)
    if not steps:
        raise ConfigError("pipeline has no steps")
    return PipelineConfig(name=data["name"], agents=agents, steps=steps)


_FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", re.DOTALL)
_FENCE = re.compile(r"^```[ \t]*(yaml|yml|json)[ \t]*\n(.*?)^```", re.DOTALL | re.MULTILINE)


# Parse YAML text safely
def _load_yaml(text: str) -> object:
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover
        raise ConfigError("YAML configs need PyYAML: pip install pyyaml") from exc
    try:
        return yaml.safe_load(text)
    except yaml.YAMLError as exc:
        raise ConfigError(f"invalid YAML: {exc}") from exc


# Parse JSON text
def _load_json(text: str) -> object:
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise ConfigError(f"invalid JSON: {exc}") from exc


# Find config inside markdown
def _load_markdown(text: str) -> object:
    """Pull the config out of YAML front matter, or the first yaml/json code block."""
    match = _FRONT_MATTER.match(text)
    if match:
        return _load_yaml(match.group(1))
    block = _FENCE.search(text)
    if block:
        lang, body = block.group(1), block.group(2)
        return _load_json(body) if lang == "json" else _load_yaml(body)
    raise ConfigError("markdown config needs front matter or a ```yaml / ```json block")


# Pick parser by extension
def load_config(path: str | Path) -> PipelineConfig:
    path = Path(path)
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        raise ConfigError(f"unsupported config type '{suffix}', use one of {', '.join(SUPPORTED)}")
    text = path.read_text(encoding="utf-8")
    if suffix == ".json":
        data = _load_json(text)
    elif suffix == ".md":
        data = _load_markdown(text)
    else:
        data = _load_yaml(text)
    return parse_config(data)
