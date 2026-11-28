import heapq


class _Desc:
    __slots__ = ("k",)

    def __init__(self, k):
        self.k = k

    def __lt__(self, other):
        return other.k < self.k

    def __eq__(self, other):
        return self.k == other.k


_END = object()


def merge(*iterables, key=None, reverse=False, unique=False):
    kf = key or (lambda x: x)
    wrap = _Desc if reverse else (lambda k: k)

    def gen():
        iters = [iter(i) for i in iterables]
        heap = []
        for idx, it in enumerate(iters):
            item = next(it, _END)
            if item is not _END:
                heap.append((wrap(kf(item)), idx, item))
        heapq.heapify(heap)
        have, last = False, None
        while heap:
            _, idx, item = heap[0]
            k = kf(item)
            if not (unique and have and k == last):
                yield item
            have, last = True, k
            nxt = next(iters[idx], _END)
            if nxt is _END:
                heapq.heappop(heap)
            else:
                heapq.heapreplace(heap, (wrap(kf(nxt)), idx, nxt))

    return gen()
