import signal

import pytest


@pytest.fixture(autouse=True)
def _per_test_timeout():
    def boom(*_):
        raise TimeoutError("hidden check exceeded 10s (infinite loop or too slow)")
    old = signal.signal(signal.SIGALRM, boom)
    signal.alarm(10)
    yield
    signal.alarm(0)
    signal.signal(signal.SIGALRM, old)
