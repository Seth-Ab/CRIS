"""Paired bootstrap over tasks: is candidate better than baseline on the same tasks?"""

from __future__ import annotations

import random


def paired_bootstrap(base: dict[str, float], cand: dict[str, float], samples: int = 5000,
                     level: float = 0.95, seed: int = 0) -> dict:
    tasks = sorted(set(base) & set(cand))
    if not tasks:
        return {"n": 0, "mean": 0.0, "lo": 0.0, "hi": 0.0}
    diffs = [cand[t] - base[t] for t in tasks]
    rng = random.Random(seed)
    n = len(diffs)
    means = sorted(sum(rng.choice(diffs) for _ in range(n)) / n for _ in range(samples))
    a = (1 - level) / 2
    return {
        "n": n,
        "mean": round(sum(diffs) / n, 4),
        "lo": round(means[int(a * samples)], 4),
        "hi": round(means[min(samples - 1, int((1 - a) * samples))], 4),
    }
