import time


class TokenBucket:
    """Token-bucket rate limiter.

    TokenBucket(capacity, rate, clock=time.monotonic)
    - capacity: max tokens (> 0); rate: tokens added per second (> 0). Otherwise ValueError.
    - The bucket starts full. Refill is continuous: fractional tokens accumulate, never above capacity.
    - clock() returns seconds. If the clock goes backwards, treat the elapsed time as 0.
    - allow(n=1) -> bool: if at least n tokens are available, consume n and return True; otherwise
      consume nothing and return False. n must satisfy 1 <= n <= capacity, else ValueError.
    - tokens() -> float: tokens available now.
    - wait_time(n=1) -> float: seconds until allow(n) would succeed (0.0 if it would succeed now).
      Does not consume. Same validation of n as allow.
    """
