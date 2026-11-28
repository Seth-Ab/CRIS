import heapq


class CycleError(Exception):
    def __init__(self, cycle):
        super().__init__(" -> ".join(cycle))
        self.cycle = cycle


def build_order(deps):
    nodes = set(deps)
    for ds in deps.values():
        nodes.update(ds)
    need = {n: set(deps.get(n, [])) for n in nodes}
    users = {n: set() for n in nodes}
    for n, ds in need.items():
        for d in ds:
            users[d].add(n)
    ready = [n for n in nodes if not need[n]]
    heapq.heapify(ready)
    out = []
    left = {n: len(ds) for n, ds in need.items()}
    while ready:
        n = heapq.heappop(ready)
        out.append(n)
        for u in users[n]:
            left[u] -= 1
            if left[u] == 0:
                heapq.heappush(ready, u)
    if len(out) == len(nodes):
        return out
    remaining = {n for n in nodes if left[n] > 0}
    node, seen, path = min(remaining), {}, []
    while node not in seen:
        seen[node] = len(path)
        path.append(node)
        node = min(d for d in need[node] if d in remaining)
    cyc = path[seen[node]:]
    i = cyc.index(min(cyc))
    cyc = cyc[i:] + cyc[:i]
    raise CycleError(cyc + [cyc[0]])
