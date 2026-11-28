import time


def retry(times: int = 3, exceptions: tuple = (Exception,), backoff: float = 0.0, sleep=time.sleep):
    """Retry the decorated function.

    - Calls the function up to `times` total attempts (times >= 1, else ValueError at decoration time).
    - Only exceptions that are instances of `exceptions` trigger a retry; others propagate immediately.
    - Before attempt k (k = 2, 3, ...), call sleep(backoff * 2 ** (k - 2)) -- i.e. backoff, 2*backoff, 4*backoff.
      Do not sleep before the first attempt or after the last failure. Do not call sleep at all if backoff == 0.
    - If every attempt fails, re-raise the last exception.
    - The wrapper preserves __name__ and __doc__, and passes through args/kwargs and the return value.
    """
    raise NotImplementedError
