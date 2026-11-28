import time


class TokenBucket:
    def __init__(self, capacity, rate, clock=time.monotonic):
        if capacity <= 0 or rate <= 0:
            raise ValueError("capacity and rate must be positive")
        self.capacity, self.rate, self.clock = capacity, rate, clock
        self._tokens = float(capacity)
        self._last = clock()

    def _refill(self):
        now = self.clock()
        elapsed = max(0.0, now - self._last)
        self._last = now
        self._tokens = min(self.capacity, self._tokens + elapsed * self.rate)

    def _check(self, n):
        if not 1 <= n <= self.capacity:
            raise ValueError(n)

    def tokens(self):
        self._refill()
        return self._tokens

    def allow(self, n=1):
        self._check(n)
        self._refill()
        if self._tokens + 1e-12 >= n:
            self._tokens = max(0.0, self._tokens - n)
            return True
        return False

    def wait_time(self, n=1):
        self._check(n)
        self._refill()
        return max(0.0, (n - self._tokens) / self.rate)
