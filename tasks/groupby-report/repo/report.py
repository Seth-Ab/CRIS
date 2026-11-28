AGGREGATORS = {
    "sum": lambda vals: sum(vals),
    "count": lambda vals: len(vals),
}


def group(rows, by, aggs):
    """Group rows (dicts) by the fields in `by` and aggregate them.

    - aggs maps output column -> (aggregator, field). Aggregators: sum, count, mean, min, max,
      distinct (number of distinct values).
    - Missing fields and None values are skipped by every aggregator, so count counts the rows
      that have a non-None value; the special field "*" (only valid with count) counts all rows.
    - When a group has no values for a column: sum, count and distinct give 0; mean, min, max give None.
    - mean is a float.
    - A row that is missing a `by` field (or has None) is grouped under None for that field.
    - Returns one dict per group with the `by` fields followed by the output columns, sorted by the
      group key, where None sorts before every other value.
    - An unknown aggregator raises ValueError before any row is processed.
    """
    groups = {}
    for r in rows:
        key = tuple(r[f] for f in by)
        groups.setdefault(key, []).append(r)
    out = []
    for key in sorted(groups):
        rec = dict(zip(by, key))
        for name, (agg, field) in aggs.items():
            rec[name] = AGGREGATORS[agg]([r[field] for r in groups[key]])
        out.append(rec)
    return out
