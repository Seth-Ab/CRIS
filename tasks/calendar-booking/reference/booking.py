import itertools


class Conflict(Exception):
    def __init__(self, existing):
        super().__init__(f"overlaps booking {existing}")
        self.existing = existing


class Calendar:
    def __init__(self):
        self._b = {}
        self._ids = itertools.count(1)

    def book(self, start, end, title):
        if not start < end:
            raise ValueError("start must be before end")
        for i, (s, e, _) in self._b.items():
            if start < e and s < end:
                raise Conflict(i)
        i = next(self._ids)
        self._b[i] = (start, end, title)
        return i

    def cancel(self, id):
        del self._b[id]

    def bookings(self):
        return sorted(((i, s, e, t) for i, (s, e, t) in self._b.items()), key=lambda x: (x[1], x[0]))

    def free_slots(self, day_start, day_end, min_len=1):
        out, cur = [], day_start
        for _, s, e, _ in self.bookings():
            s, e = max(s, day_start), min(e, day_end)
            if s >= e:
                continue
            if s > cur and s - cur >= min_len:
                out.append((cur, s))
            cur = max(cur, e)
        if day_end > cur and day_end - cur >= min_len:
            out.append((cur, day_end))
        return out
