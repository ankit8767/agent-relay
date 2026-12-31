class PipekitError(Exception):
    """Base error for pipekit."""


class ConfigError(PipekitError):
    """Raised when a config file is invalid."""


class ToolError(PipekitError):
    """Raised when a tool is missing or fails."""
