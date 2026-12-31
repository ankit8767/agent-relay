"""Built-in tools."""
from __future__ import annotations

import ast
import operator

from ..errors import ToolError
from ..registry import default_registry

_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
}


# Walk AST, allow only math
def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    raise ToolError("unsupported expression")


# Safe math, no eval
@default_registry.register("calculator")
def calculator(expression: str) -> str:
    """Safely evaluate a basic arithmetic expression."""
    try:
        return str(_eval(ast.parse(expression, mode="eval").body))
    except (SyntaxError, ZeroDivisionError) as exc:
        raise ToolError(f"bad expression: {exc}") from exc


# Count words in text
@default_registry.register("word_count")
def word_count(text: str) -> str:
    return str(len(text.split()))


# Make text uppercase
@default_registry.register("uppercase")
def uppercase(text: str) -> str:
    return text.upper()
