"""Retry timing for the checkout client.

The toy target repo the mender operates on. It ships with one deliberate bug
and one failing test — the ticket Capstone B is built to close.
"""


def backoff_schedule(retries: int) -> list[int]:
    """Delay in seconds before each retry. Meant to be exponential: 1, 2, 4, 8...

    BUG: this returns a linear schedule starting at zero (2*i), so the first
    retry fires immediately and the growth is wrong. The failing test in
    tests/test_checkout.py pins the exponential contract this should meet.
    """
    return [2 * i for i in range(retries)]
