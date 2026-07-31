# harness/tools.py — the mender's entire tool surface
import subprocess
from harness.tool_server import ToolServer

server = ToolServer()


@server.tool
def run_one_test(name: str) -> str:
    """Run a single test by node id (e.g. tests/test_checkout.py::test_timeout)."""
    r = subprocess.run(["pytest", name, "-q"], capture_output=True, text=True)
    return r.stdout + r.stderr


@server.tool
def run_suite() -> str:
    """Run the whole suite. A fix that reddens another test is not a fix."""
    r = subprocess.run(["pytest", "-q"], capture_output=True, text=True)
    return r.stdout + r.stderr


@server.tool
def read_file(path: str) -> str:
    """Read one repo file so the model can locate the cause."""
    return open(path).read()
