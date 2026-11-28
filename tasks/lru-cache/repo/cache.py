class LRUCache:
    """A fixed-capacity least-recently-used cache.

    - LRUCache(capacity): capacity must be >= 1, otherwise raise ValueError.
    - get(key, default=None): return the value, or default if missing. A hit marks the key as most recently used.
    - put(key, value): insert or update. Updating marks the key most recently used. If inserting a new key
      would exceed capacity, evict the least recently used key first.
    - len(cache) returns the number of stored keys; `key in cache` works and does NOT change recency.
    - keys() returns keys from least to most recently used.
    """

    def __init__(self, capacity: int):
        raise NotImplementedError
