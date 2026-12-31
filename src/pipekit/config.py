"""Load and validate pipeline configuration."""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from .errors import ConfigError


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


def load_config(path: str | Path) -> PipelineConfig:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"invalid JSON: {exc}") from exc
    return parse_config(data)
