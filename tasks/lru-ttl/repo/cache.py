import time
from collections import OrderedDict


class LRUCache:
    """A fixed-capacity least-recently-used cache.

    - LRUCache(capacity): capacity must be >= 1, otherwise ValueError.
    - get(key, default=None): value or default. A hit marks the key most recently used.
    - put(key, value): insert or update (marks most recently used); evicts the LRU key when full.
    - len(cache), `key in cache` (does not change recency), keys() from least to most recent.
    """

    def __init__(self, capacity: int):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self.capacity = capacity
        self._d = OrderedDict()

    def get(self, key, default=None):
        if key not in self._d:
            return default
        self._d.move_to_end(key)
        return self._d[key]

    def put(self, key, value):
        if key in self._d:
            self._d.move_to_end(key)
        elif len(self._d) >= self.capacity:
            self._d.popitem(last=False)
        self._d[key] = value

    def __len__(self):
        return len(self._d)

    def __contains__(self, key):
        return key in self._d

    def keys(self):
        return list(self._d)
