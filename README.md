# Capstone B — The Mender's Harness

`Agent = Model + Harness`. You rent the model; you build the rest. This project
is the *rest*: the tools a coding agent may reach, the context it is handed, the
result you force into a shape you can check, and the verification that decides
whether its work held — wrapped around a single failing-test ticket.

## How to use this repo

**Build it yourself.** This is a companion to the Harness part of the course,
not a substitute for doing the work. The way the material sticks is to follow
the chapters and actually build each file as you reach it — gut a function,
watch its check go red, rebuild it until it goes green. This repo is here as a
**reference** to check your work against when you are stuck or done, not to copy
from. The per-chapter commits let you read the build one step at a time, in the
order the pieces actually depend on each other.

## Requirements

- **[uv](https://docs.astral.sh/uv/)** — runs the project and manages deps.
- **Python 3.11+** and **git**.
- **No API key for the offline work.** Every check in this README runs with no
  key and no network — that is the point (see "The model is swappable" below).
- **For the live model call only:** an API key from an **Anthropic Console
  account** ([console.anthropic.com](https://console.anthropic.com)) — a paid
  API account, separate from a Claude Code / claude.ai subscription. Capstone A
  (the charter) needs no such key; it runs on a regular Claude Code account.

This is a standalone snapshot of Capstone B from the Harness part, split out of
the course so its per-chapter commits can be read in sequence.

## The toy target repo

The course tells you to point the mender at "a real repo you have." This split
ships a **toy target repo instead**, so every command below runs the same for
everyone:

- `checkout/timeout.py` — one deliberately buggy function (`backoff_schedule`
  returns a linear `[0, 2, 4, 6]` instead of exponential `[1, 2, 4, 8]`).
- `tests/test_checkout.py::test_backoff_is_exponential` — the failing test that
  pins the contract. **This ships red on purpose** — it is the ticket the
  mender exists to close.

## Run it

```bash
uv sync                      # offline deps only (pydantic, pytest)
uv run python harness/tool_server.py   # -> tool_server self-check passed
uv run pytest                # the ticket is red (1 failed); harness tests pass (5)
```

Per-chapter checks, each the one from its lesson:

```bash
# ch27 — the result gate refuses a fix that touched a test
uv run python -c "from harness.result import MendResult, accept; print(accept(MendResult(changed_files=['t.py'], summary='x', touched_tests=True, confidence='high')))"
# ch29 — the three tools are registered behind the boundary
uv run python -c "from harness.tools import server; print(server.names)"
# ch30 — the repo-root jail refuses a path that escapes
uv run python -c "from harness.safety import safe_path; safe_path('../../etc/passwd')"
# ch28 — the context packer stays under budget
uv run python -c "from harness.context import pack, _tokens; print('under budget:', _tokens(pack('tests/test_checkout.py::test_backoff_is_exponential','checkout/timeout.py')) <= 4000)"
# ch31 — the verifier reports the truth on independent evidence
uv run python -c "from harness.verify import verify; print(verify('tests/test_checkout.py::test_backoff_is_exponential'))"
```

## The model is swappable — that is the whole point

**None of the code here depends on the model.** The tool boundary, the result
gate, the path jail, the context packer, and the verifier are all deterministic
and run with no API key and no network — the tests above are the proof. The
model only ever slots into one seam: the step that *proposes* a fix.

The course uses Claude, but the concepts carry over to any harness and any
model — the pattern is the same; each tool just applies it its own way. If you
have a key, swap the model out and the offline checks stay green. That
separation is the deliverable: the harness is yours, the model is rented.

### The live model call (optional)

The one piece that calls a model is `harness/mender.py` — the propose step that
turns the packed context into a proposed fix. The course builds it as capstone
synthesis (lesson 32), so it is **not shipped here**; assemble it from the
pieces in this repo when you want the end-to-end run. It needs a key:

- The live call reads `ANTHROPIC_API_KEY` from the environment — never hardcode it.
- That key comes from an **Anthropic Console account** (console.anthropic.com) —
  a paid API account, separate from a Claude Code / claude.ai subscription.
- Install the SDK only when you run it: `uv sync --extra live`.

```bash
export ANTHROPIC_API_KEY=sk-ant-...
```

## Reading the commits

Commits follow the course chapters, in **build-dependency order** rather than
strict chapter number: chapter 28's `context.py` imports `harness.tools`, which
chapter 29 creates, so `context.py` is committed after `tools.py`. Every other
step keeps its chapter order.

| Commit | Lesson | Adds |
|---|---|---|
| 1 | 23 · setup | toy target repo + `harness/tool_server.py` |
| 2 | 27 · structured output | `harness/result.py` — the gate |
| 3 | 29 · building tools | `harness/tools.py` — the three tools |
| 4 | 30 · tool safety | `harness/safety.py` — the repo-root jail |
| 5 | 28 · context (reordered) | `harness/context.py` — priority packing |
| 6 | 31 · verification | `harness/verify.py` — the deterministic gate |
| 7 | 32 · testing the harness | `tests/test_harness.py` — node + routing tests |
