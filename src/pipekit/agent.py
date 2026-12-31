"""Agent execution: run tools referenced in the prompt, then call the LLM."""
from __future__ import annotations

import re

from .config import AgentSpec
from .llm import LLMBackend
from .registry import ToolRegistry

# Tool calls are written inline as {{tool:name|argument}}
_TOOL_PATTERN = re.compile(r"\{\{tool:([\w\-]+)\|(.*?)\}\}", re.DOTALL)


# One agent, one job
class Agent:
    def __init__(self, spec: AgentSpec, llm: LLMBackend, registry: ToolRegistry) -> None:
        self.spec = spec
        self.llm = llm
        self.registry = registry

    # Swap tool calls for results
    def _expand_tools(self, text: str) -> str:
        def replace(match: re.Match) -> str:
            name, arg = match.group(1), match.group(2)
            if name not in self.spec.tools:
                return f"[tool '{name}' not allowed for agent '{self.spec.name}']"
            return self.registry.get(name)(arg)

        return _TOOL_PATTERN.sub(replace, text)

    # Expand tools, ask model
    def run(self, prompt: str) -> str:
        prepared = self._expand_tools(prompt)
        return self.llm.complete(self.spec.instructions, prepared, self.spec.temperature)
