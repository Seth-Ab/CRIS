AGGREGATORS = {
    "sum": lambda vals: sum(vals),
    "count": lambda vals: len(vals),
    "mean": lambda vals: sum(vals) / len(vals) if vals else None,
    "min": lambda vals: min(vals) if vals else None,
    "max": lambda vals: max(vals) if vals else None,
    "distinct": lambda vals: len(set(vals)),
}


def _sort_key(key):
    return tuple((0, 0) if v is None else (1, v) for v in key)


def group(rows, by, aggs):
    for name, (agg, field) in aggs.items():
        if agg not in AGGREGATORS:
            raise ValueError(f"unknown aggregator {agg}")
        if field == "*" and agg != "count":
            raise ValueError("'*' only works with count")
    groups = {}
    for r in rows:
        key = tuple(r.get(f) for f in by)
        groups.setdefault(key, []).append(r)
    out = []
    for key in sorted(groups, key=_sort_key):
        rec = dict(zip(by, key))
        rs = groups[key]
        for name, (agg, field) in aggs.items():
            if field == "*":
                rec[name] = len(rs)
            else:
                rec[name] = AGGREGATORS[agg]([r[field] for r in rs if r.get(field) is not None])
        out.append(rec)
    return out
