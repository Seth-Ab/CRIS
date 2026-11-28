class CycleError(Exception):
    """Raised when dependencies form a cycle.

    `.cycle` lists the nodes on the cycle in dependency direction (a depends on b -> "a", "b"),
    starting and ending with the same node, rotated so it starts at the alphabetically smallest
    node on the cycle, e.g. ["a", "b", "c", "a"]. A self-dependency gives ["a", "a"].
    If there are several cycles, any one of them may be reported.
    """

    def __init__(self, cycle):
        super().__init__(" -> ".join(cycle))
        self.cycle = cycle


def build_order(deps: dict[str, list[str]]) -> list[str]:
    """deps maps package -> the packages it depends on.

    Return every package (including ones that only appear as dependencies) in an order where each
    package comes after all of its dependencies. Whenever several packages are ready at the same
    time, take the alphabetically smallest first, so the result is deterministic. Duplicate entries
    in a dependency list are allowed. Raise CycleError if the dependencies contain a cycle.
    """
    raise NotImplementedError
