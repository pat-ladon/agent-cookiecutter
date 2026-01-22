from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable


@dataclass(frozen=True)
class FunctionSpec:
    name: str
    description: str
    parameters: dict[str, Any]
    auto: bool
    handler: Callable[[dict[str, Any]], dict[str, Any]]


_FUNCTIONS: dict[str, FunctionSpec] = {}


def register_function(
    name: str,
    description: str,
    parameters: dict[str, Any] | None = None,
    auto: bool = False,
) -> Callable[[Callable[[dict[str, Any]], dict[str, Any]]], Callable[[dict[str, Any]], dict[str, Any]]]:
    def decorator(func: Callable[[dict[str, Any]], dict[str, Any]]):
        spec = FunctionSpec(
            name=name,
            description=description,
            parameters=parameters or {"type": "object", "properties": {}},
            auto=auto,
            handler=func,
        )
        _FUNCTIONS[name] = spec
        return func

    return decorator


def list_functions() -> list[FunctionSpec]:
    return list(_FUNCTIONS.values())


def call_function(name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
    if name not in _FUNCTIONS:
        raise ValueError(f"Unknown function: {name}")
    return _FUNCTIONS[name].handler(arguments or {})


def auto_functions() -> list[FunctionSpec]:
    return [spec for spec in _FUNCTIONS.values() if spec.auto]


@register_function(
    name="current_time",
    description="Return the current UTC time in ISO-8601 format.",
    auto=True,
)
def current_time(_: dict[str, Any]) -> dict[str, Any]:
    return {"utc": datetime.now(timezone.utc).isoformat()}
