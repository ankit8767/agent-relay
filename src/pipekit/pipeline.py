"""Pipeline execution."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .agent import Agent
from .config import PipelineConfig
from .llm import LLMBackend
from .registry import ToolRegistry, default_registry


# Final output plus trace
@dataclass
class RunResult:
    output: str
    variables: dict[str, str] = field(default_factory=dict)
    trace: list[tuple[str, str]] = field(default_factory=list)


_VAR = re.compile(r"\{(\w+)\}")


# Fill in {variables}
def _render(template: str, variables: dict[str, str]) -> str:
    """Replace {name} with a variable; unknown names are left untouched."""
    return _VAR.sub(lambda m: variables.get(m.group(1), m.group(0)), template)


# Run steps in order
def run_pipeline(config: PipelineConfig, initial_input: str, llm: LLMBackend,
                 registry: ToolRegistry | None = None) -> RunResult:
    registry = registry or default_registry
    variables: dict[str, str] = {"input": initial_input, "previous": initial_input}
    trace: list[tuple[str, str]] = []

    for step in config.steps:
        agent = Agent(config.agents[step.agent], llm, registry)
        prompt = _render(step.input, variables)
        result = agent.run(prompt)
        variables["previous"] = result
        if step.save_as:
            variables[step.save_as] = result
        trace.append((step.agent, result))

    return RunResult(output=variables["previous"], variables=variables, trace=trace)
