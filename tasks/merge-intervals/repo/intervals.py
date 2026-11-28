def merge_intervals(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge closed intervals [start, end]. Input may be unsorted. Intervals that overlap or touch
    (end == next start) are merged. Returns a sorted list of tuples. An interval with start > end
    raises ValueError. The input list must not be modified."""
    raise NotImplementedError


def total_covered(intervals: list[tuple[int, int]]) -> int:
    """Total length covered by the union of the intervals, where [a, b] has length b - a."""
    raise NotImplementedError
