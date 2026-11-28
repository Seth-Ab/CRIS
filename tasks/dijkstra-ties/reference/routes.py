import heapq


def shortest_path(edges, start, goal):
    adj = {}
    for u, v, w in edges:
        if w < 0:
            raise ValueError("negative weight")
        for a, b in ((u, v), (v, u)):
            nb = adj.setdefault(a, {})
            nb[b] = min(w, nb.get(b, float("inf")))
    if start == goal:
        return (0, [start])
    heap, done = [(0, [start])], set()
    while heap:
        cost, path = heapq.heappop(heap)
        node = path[-1]
        if node in done:
            continue
        done.add(node)
        if node == goal:
            return (cost, path)
        for nb, w in adj.get(node, {}).items():
            if nb not in done:
                heapq.heappush(heap, (cost + w, path + [nb]))
    return None
