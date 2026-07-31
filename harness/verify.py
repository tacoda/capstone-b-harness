# harness/verify.py — the gate a proposed fix must pass
from harness.tools import run_one_test, run_suite


def verify(ticket: str) -> tuple[bool, str]:
    """Run the one test, then the suite. The fix held only if both are green."""
    one = run_one_test(ticket)
    if "passed" not in one:
        return False, one                       # still red — the failing assertion
    full = run_suite()
    if "failed" in full or "error" in full:
        return False, full                      # fixed one, broke another — not a fix
    return True, "all green"
