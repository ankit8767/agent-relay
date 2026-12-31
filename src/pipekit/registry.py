"""Tool registry with a decorator-based plugin API."""
from __future__ import annotations

import importlib
from typing import Callable

from .errors import ToolError

ToolFn = Callable[[str], str]


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, ToolFn] = {}

    # Decorator that registers a tool
    def register(self, name: str) -> Callable[[ToolFn], ToolFn]:
        def decorator(fn: ToolFn) -> ToolFn:
            self._tools[name] = fn
            return fn

        return decorator

    # Look up tool by name
    def get(self, name: str) -> ToolFn:
        if name not in self._tools:
            raise ToolError(f"unknown tool: {name}")
        return self._tools[name]

    # List registered tool names
    def names(self) -> list[str]:
        return sorted(self._tools)

    # Import a plugin module
    def load_plugin(self, module_path: str) -> None:
        """Import a module that registers tools on the default registry."""
        importlib.import_module(module_path)


default_registry = ToolRegistry()
