"""The one error a tool call fails with, so callers can record a code and a message."""


class ToolError(Exception):
    """A tool failed. `code` is stable (`invalid_input`, `tool_timeout`, `not_found`…); `message` is prose."""

    def __init__(self, code: str, message: str, details: object | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details
