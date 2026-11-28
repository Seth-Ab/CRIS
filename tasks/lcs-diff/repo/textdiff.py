def diff(a: list[str], b: list[str]) -> list[tuple[str, str]]:
    """Line diff of a -> b.

    Returns a list of ops: (" ", line) kept, ("-", line) deleted from a, ("+", line) inserted from b.
    - Taking the " " and "-" lines in order gives a; taking the " " and "+" lines gives b.
    - The number of kept lines is as large as possible (a longest common subsequence).
    - Inside each run of changes between kept lines, all deletions come before all insertions.
    - Must handle inputs of a couple of thousand lines in well under a few seconds.
    """
    raise NotImplementedError
