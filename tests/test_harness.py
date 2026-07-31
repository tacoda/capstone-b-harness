"""Chapter 32 — test the harness like the code it is. No model is called.

Node tests exercise each piece in isolation; the routing test stubs the
model's verdict and asserts the wiring's decision, including the bound that
stops a runaway loop.
"""
from harness.result import MendResult, accept
from harness.safety import safe_path


# --- Node tests: each harness piece in isolation, no model. ---
#
# These stay pure on purpose: none of them shells out to pytest. run_suite()
# collects this file, so a test here that itself ran the suite would nest
# pytest in pytest and couple the suite's health to one ticket's state. The
# verifier is exercised directly against the red ticket in the ch31 check in
# the README instead.

def test_accept_refuses_a_touched_test():
    r = MendResult(changed_files=["t.py"], summary="x", touched_tests=True, confidence="high")
    assert accept(r) == (False, "mender may not edit tests")


def test_accept_refuses_low_confidence():
    r = MendResult(changed_files=["a.py"], summary="x", touched_tests=False, confidence="low")
    assert accept(r) == (False, "low confidence — route to a human")


def test_accept_passes_a_clean_result():
    r = MendResult(changed_files=["a.py"], summary="x", touched_tests=False, confidence="high")
    assert accept(r) == (True, "ok")


def test_safe_path_jails_an_escape():
    try:
        safe_path("../../etc/passwd")
    except PermissionError:
        pass
    else:
        raise AssertionError("jail should have refused a path outside the repo")


# --- Routing test: stub the verdict, assert the wiring stops at the bound. ---

def route(fix_held: bool, attempts: int) -> str:
    if fix_held:
        return "done"
    return "retry" if attempts < 3 else "give_up"


def test_route_stops_at_the_attempt_bound():
    assert route(fix_held=True, attempts=0) == "done"
    assert route(fix_held=False, attempts=1) == "retry"
    assert route(fix_held=False, attempts=3) == "give_up"   # bound fires, no runaway
