# harness/safety.py — extend the boundary from types to values
from pathlib import Path

REPO_ROOT = Path.cwd().resolve()


def safe_path(path: str) -> Path:
    """Refuse any path that resolves outside the repo. The jail, in three lines."""
    p = (REPO_ROOT / path).resolve()
    if REPO_ROOT not in p.parents and p != REPO_ROOT:
        raise PermissionError(f"path escapes repo root: {path}")
    return p


def write_file(path: str, content: str) -> str:
    """The mender's one irreversible-ish tool — jailed to the repo, confirmed."""
    target = safe_path(path)                       # value check, not just type check
    if input(f"approve write to {path}? [y/N] ").lower() != "y":
        raise PermissionError("write not approved")
    target.write_text(content)
    return f"wrote {len(content)} bytes to {path}"
