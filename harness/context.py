# harness/context.py — assemble the least material that fixes the ticket
from harness.tools import read_file, run_one_test

# Rough token estimate: ~4 chars per token. Good enough to pack against.
def _tokens(text: str) -> int:
    return len(text) // 4


def pack(ticket: str, module: str, budget: int = 4000) -> str:
    """Highest-priority material first; stop before the window overflows."""
    items = [                                   # (priority, label, text)
        (0, "failing test", run_one_test(ticket)),   # the traceback — never drop
        (1, "module under test", read_file(module)),
    ]
    out, spent = [], 0
    for _, label, text in sorted(items):        # priority order, lowest number first
        if spent + _tokens(text) > budget:
            break                               # subtraction, not addition
        out.append(f"# {label}\n{text}")
        spent += _tokens(text)
    return "\n\n".join(out)
