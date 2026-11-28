"""Acceptance gate: turn a baseline-vs-candidate comparison into a verdict.

    accepted   pass rate reliably higher (paired-bootstrap CI lower bound > 0), OR
               no task got worse and the candidate is reliably cheaper (cost tie-breaker)
    promising  not proven, but pass rate is not lower on average and it either fixed failures
               or cut cost -> the proposer should build on it, not avoid it
    rejected   no benefit, or worse

Cost is measured per task as the relative change in a metric (default: output + reasoning tokens,
which is what drains an API budget or usage cap), averaged over the task's rollouts.
"""

from __future__ import annotations

from .evaluate import per_task_scores
from .stats import paired_bootstrap

COST_METRICS = {
    "tokens": lambda r: r["tokens_out"] + r["tokens_reasoning"],
    "steps": lambda r: r["steps"],
    "duration_s": lambda r: r["duration_s"],
}


def per_task_cost(results: list[dict], metric: str) -> dict[str, float]:
    f = COST_METRICS[metric]
    by: dict[str, list[float]] = {}
    for r in results:
        by.setdefault(r["task"], []).append(f(r))
    return {t: sum(v) / len(v) for t, v in by.items()}


def decide(base: list[dict], cand: list[dict], opt: dict) -> dict:
    samples, level = opt.get("bootstrap_samples", 5000), opt.get("ci_level", 0.95)
    metric = opt.get("cost_metric", "tokens")
    min_cut = opt.get("min_cost_reduction", 0.05)

    bs, cs = per_task_scores(base), per_task_scores(cand)
    ci = paired_bootstrap(bs, cs, samples, level)

    bc, cc = per_task_cost(base, metric), per_task_cost(cand, metric)
    rel = {t: (cc[t] - bc[t]) / bc[t] for t in set(bc) & set(cc) if bc[t] > 0}
    cost_ci = paired_bootstrap({t: 0.0 for t in rel}, rel, samples, level)
    cost_ci["metric"] = metric

    common = sorted(set(bs) & set(cs))
    regressions = [t for t in common if cs[t] < bs[t]]
    fixed = [t for t in common if cs[t] > bs[t]]
    cheaper = cost_ci["n"] > 0 and cost_ci["hi"] < 0 and cost_ci["mean"] <= -min_cut

    if ci["lo"] > 0:
        verdict, reason = "accepted", "pass rate reliably higher"
    elif cheaper and not regressions and ci["mean"] >= 0:
        verdict, reason = "accepted", f"no task worse and reliably cheaper ({cost_ci['mean']:+.0%} {metric})"
    elif ci["mean"] >= 0 and (ci["mean"] > 0 or cost_ci["mean"] <= -min_cut):
        why = []
        if fixed:
            why.append(f"fixed {len(fixed)} task(s)")
        if cost_ci["mean"] < 0:
            why.append(f"{cost_ci['mean']:+.0%} {metric}")
        if regressions:
            why.append(f"but {len(regressions)} task(s) worse")
        verdict, reason = "promising", "not proven: " + ", ".join(why)
    else:
        verdict, reason = "rejected", "no benefit" if ci["mean"] == 0 else "pass rate lower"
    return {"verdict": verdict, "reason": reason, "ci": ci, "cost_ci": cost_ci,
            "regressions": regressions, "fixed": fixed}


def disagreements(base: list[dict], cand: list[dict]) -> list[str]:
    """Tasks whose per-task score differs: the only ones where extra rollouts can change a verdict."""
    bs, cs = per_task_scores(base), per_task_scores(cand)
    return sorted(t for t in set(bs) & set(cs) if bs[t] != cs[t])
