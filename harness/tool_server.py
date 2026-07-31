"""A tiny tool server: register callables, dispatch by name with typed args.

This is the shape an MCP server takes once you strip the protocol away — a
registry, a type per argument, and a dispatch that refuses anything it cannot
check. The trust boundary is the dispatch: nothing runs that was not registered,
and nothing runs on arguments whose types do not match the tool's signature.
Keep the surface small on purpose; every tool you expose is a thing the agent
can do without asking.
"""

import inspect
from typing import Any, Callable


class ToolError(Exception):
    """Raised when a call is rejected at the boundary, never inside a tool."""


class ToolServer:
    def __init__(self) -> None:
        self._tools: dict[str, Callable[..., Any]] = {}

    def tool(self, fn: Callable[..., Any]) -> Callable[..., Any]:
        """Register a function as a callable tool, keyed by its name."""
        self._tools[fn.__name__] = fn
        return fn

    @property
    def names(self) -> list[str]:
        return sorted(self._tools)

    def call(self, name: str, **kwargs: Any) -> Any:
        if name not in self._tools:
            raise ToolError(f"unknown tool: {name!r}")
        fn = self._tools[name]
        _check_args(fn, kwargs)
        return fn(**kwargs)


def _check_args(fn: Callable[..., Any], kwargs: dict[str, Any]) -> None:
    """Reject a call whose arguments do not match the tool's typed signature."""
    sig = inspect.signature(fn)
    expected = set(sig.parameters)
    given = set(kwargs)
    if missing := expected - given:
        raise ToolError(f"missing arguments: {sorted(missing)}")
    if extra := given - expected:
        raise ToolError(f"unexpected arguments: {sorted(extra)}")
    for arg_name, value in kwargs.items():
        annotation = sig.parameters[arg_name].annotation
        if annotation is not inspect.Parameter.empty and not isinstance(value, annotation):
            raise ToolError(
                f"argument {arg_name!r} must be {annotation.__name__}, got {type(value).__name__}"
            )


server = ToolServer()


@server.tool
def days_between(start: str, end: str) -> int:
    """Count whole days between two ISO dates (end exclusive)."""
    from datetime import date

    return (date.fromisoformat(end) - date.fromisoformat(start)).days


@server.tool
def word_count(text: str) -> int:
    return len(text.split())


def _demo() -> None:
    assert server.names == ["days_between", "word_count"]
    assert server.call("days_between", start="2026-01-01", end="2026-01-08") == 7
    assert server.call("word_count", text="one two three") == 3

    # The boundary rejects the three ways a call can be wrong.
    for bad in (
        lambda: server.call("delete_everything"),                      # unknown tool
        lambda: server.call("word_count"),                             # missing arg
        lambda: server.call("word_count", text=42),                    # wrong type
    ):
        try:
            bad()
        except ToolError:
            pass
        else:
            raise AssertionError("boundary should have rejected the call")
    print("tool_server self-check passed")


if __name__ == "__main__":
    _demo()
