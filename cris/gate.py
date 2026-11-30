"""Acceptance gate: turn a baseline-vs-candidate comparison into a verdict.

    accepted   pass rate reliably higher (paired-bootstrap CI lower bound > 0), OR
               no task got worse and the candidate is reliably cheaper (cost tie-breaker)
    promising  not proven, but pass rate is not lower on average and it either made a SOLID fix
               or cut cost -> the proposer should build on it, not avoid it
    rejected   no benefit, or worse

A task only counts as fixed when the candidate passed every one of at least `min_fix_rollouts`
runs and the baseline passed at most half of at least that many. Tasks listed in
`flaky_tasks` never count as fixed or regressed (they still count in the pass-rate CI).
Both rules come from the noise floor (2026-11-30): rerunning an UNCHANGED harness flipped
dijkstra-ties 0/2 -> 2/2 and lcs-diff 1/2 -> 2/2, and the old gate called that "promising".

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

    k = opt.get("min_fix_rollouts", 3)
    flaky_set = set(opt.get("flaky_tasks") or [])
    bn, cn = _runs(base), _runs(cand)
    common = sorted(set(bs) & set(cs))
    flaky = [t for t in common if t in flaky_set and cs[t] != bs[t]]
    regressions = [t for t in common if cs[t] < bs[t] and t not in flaky_set]
    fixed = [t for t in common if t not in flaky_set and cs[t] == 1 and bs[t] <= 0.5
             and bn.get(t, 0) >= k and cn.get(t, 0) >= k]
    cheaper = cost_ci["n"] > 0 and cost_ci["hi"] < 0 and cost_ci["mean"] <= -min_cut

    if ci["lo"] > 0:
        verdict, reason = "accepted", "pass rate reliably higher"
    elif cheaper and not regressions and ci["mean"] >= 0:
        verdict, reason = "accepted", f"no task worse and reliably cheaper ({cost_ci['mean']:+.0%} {metric})"
    elif ci["mean"] >= 0 and (fixed or cost_ci["mean"] <= -min_cut):
        why = []
        if fixed:
            why.append(f"fixed {len(fixed)} task(s)")
        if cost_ci["mean"] < 0:
            why.append(f"{cost_ci['mean']:+.0%} {metric}")
        if regressions:
            why.append(f"but {len(regressions)} task(s) worse")
        verdict, reason = "promising", "not proven: " + ", ".join(why)
    else:
        if ci["mean"] < 0:
            reason = "pass rate lower"
        elif ci["mean"] > 0:
            reason = "pass-rate gain not solid (no task fixed across enough runs) and no cost cut"
        else:
            reason = "no benefit"
        verdict = "rejected"
    return {"verdict": verdict, "reason": reason, "ci": ci, "cost_ci": cost_ci,
            "regressions": regressions, "fixed": fixed, "flaky_flips": flaky}


def _runs(results: list[dict]) -> dict[str, int]:
    n: dict[str, int] = {}
    for r in results:
        n[r["task"]] = n.get(r["task"], 0) + 1
    return n


def disagreements(base: list[dict], cand: list[dict]) -> list[str]:
    """Tasks whose per-task score differs: the only ones where extra rollouts can change a verdict."""
    bs, cs = per_task_scores(base), per_task_scores(cand)
    return sorted(t for t in set(bs) & set(cs) if bs[t] != cs[t])
