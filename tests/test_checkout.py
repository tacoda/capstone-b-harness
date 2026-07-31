from checkout.timeout import backoff_schedule


def test_backoff_is_exponential():
    # Exponential backoff: 1, 2, 4, 8 seconds. The shipped code returns
    # [0, 2, 4, 6] — the ticket the mender must fix.
    assert backoff_schedule(4) == [1, 2, 4, 8]
