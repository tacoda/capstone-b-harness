# harness/result.py — the shape a mender run must return
from pydantic import BaseModel, Field


class MendResult(BaseModel):
    changed_files: list[str]
    summary: str = Field(description="what the fix changed")
    touched_tests: bool = Field(description="true if any test file was edited")
    confidence: str = Field(description="high | medium | low")


def accept(result: MendResult) -> tuple[bool, str]:
    """The charter's iron law, as a gate — not prose someone has to catch."""
    if result.touched_tests:
        return False, "mender may not edit tests"
    if result.confidence == "low":
        return False, "low confidence — route to a human"
    return True, "ok"
