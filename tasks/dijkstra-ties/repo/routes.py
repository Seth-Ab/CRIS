def shortest_path(edges, start, goal):
    """Cheapest path in an UNDIRECTED weighted graph.

    edges: iterable of (u, v, weight). Weights are non-negative numbers; any negative weight raises
    ValueError (even on an edge the search would never reach). With parallel edges between the
    same pair, the lightest one counts.

    Returns (cost, path) where path is the list of nodes from start to goal, or None if goal is
    unreachable. start == goal returns (0, [start]), even for a node that appears in no edge.
    Among several cheapest paths, return the one whose node list is lexicographically smallest
    (compared as Python lists).
    """
    raise NotImplementedError
