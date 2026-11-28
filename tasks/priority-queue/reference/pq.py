import heapq
import itertools


class TaskQueue:
    def __init__(self):
        self._heap, self._live = [], {}
        self._seq = itertools.count()

    def push(self, task, priority):
        entry = [priority, next(self._seq), task, True]
        if task in self._live:
            self._live[task][3] = False
        self._live[task] = entry
        heapq.heappush(self._heap, entry)

    def _clean(self):
        while self._heap and not self._heap[0][3]:
            heapq.heappop(self._heap)

    def peek(self):
        self._clean()
        if not self._heap:
            raise KeyError("empty")
        return self._heap[0][2]

    def pop(self):
        self._clean()
        if not self._heap:
            raise KeyError("empty")
        entry = heapq.heappop(self._heap)
        del self._live[entry[2]]
        return entry[2]

    def remove(self, task):
        self._live.pop(task)[3] = False

    def __len__(self):
        return len(self._live)

    def __contains__(self, task):
        return task in self._live
