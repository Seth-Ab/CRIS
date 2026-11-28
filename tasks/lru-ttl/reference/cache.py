import time
from collections import OrderedDict


class LRUCache:
    def __init__(self, capacity, ttl=None, clock=time.monotonic):
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        self.capacity, self.ttl, self.clock = capacity, ttl, clock
        self._d = OrderedDict()  # key -> (value, expires_at or None)

    def _live(self, key):
        item = self._d.get(key)
        if item is None:
            return False
        if item[1] is not None and self.clock() >= item[1]:
            del self._d[key]
            return False
        return True

    def purge(self):
        dead = [k for k in list(self._d) if not self._live(k)]
        return len(dead)

    def get(self, key, default=None):
        if not self._live(key):
            return default
        self._d.move_to_end(key)
        return self._d[key][0]

    def put(self, key, value, ttl=None):
        ttl = self.ttl if ttl is None else ttl
        exp = None if ttl is None else self.clock() + ttl
        if self._live(key):
            self._d.move_to_end(key)
        elif len(self._d) >= self.capacity:
            self.purge()
            if len(self._d) >= self.capacity:
                self._d.popitem(last=False)
        self._d[key] = (value, exp)

    def __len__(self):
        self.purge()
        return len(self._d)

    def __contains__(self, key):
        return self._live(key)

    def keys(self):
        self.purge()
        return list(self._d)
