"""Run a harness over a task set and cache results by (task, model, harness hash, rollout)."""

from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path

from . import ROOT
from .harness import harness_hash
from .runner import Rollout, run_rollout
from .tasks import Task

RUNS_DIR = ROOT / "runs"
RESULTS = RUNS_DIR / "results.jsonl"   # every rollout ever run; doubles as a cache


class BudgetExceeded(RuntimeError):
    pass


def load_results() -> list[dict]:
    if not RESULTS.exists():
        return []
    return [json.loads(l) for l in RESULTS.read_text().splitlines() if l.strip()]


# Run settings a model may override in config.yaml under eval.per_model.<key>. They are
# infrastructure (a slow local server needs longer timeouts and no parallel runs), so they live in
# config.yaml, not in harness/models/<key>.yaml: they don't change the harness hash and the
# proposer can't edit them.
PER_MODEL_KEYS = ("timeout_s", "concurrency")


def eval_settings(cfg: dict, key: str) -> dict:
    """cfg["eval"] with eval.per_model.<key> overrides applied (only PER_MODEL_KEYS)."""
    ev = dict(cfg["eval"])
    over = (ev.pop("per_model", None) or {}).get(key) or {}
    bad = set(over) - set(PER_MODEL_KEYS)
    if bad:
        raise ValueError(f"eval.per_model.{key}: unsupported key(s) {sorted(bad)}; allowed: {PER_MODEL_KEYS}")
    ev.update(over)
    return ev


def _cached(key: str, hh: str) -> dict[tuple[str, int], dict]:
    return {(r["task"], r["rollout"]): r for r in load_results()
            if r["model_key"] == key and r["harness"] == hh and not r.get("error")}


def evaluate(tasks: list[Task], hdir: Path, key: str, cfg: dict, budget: list[int] | None = None,
             log=print, rollouts: int | None = None, cache_only: bool = False) -> list[dict]:
    """Returns one record per (task, rollout index). Reuses cached rollouts of the same harness hash.

    `budget` is a one-element list of remaining rollouts, shared across calls in one command.
    `rollouts` overrides eval.rollouts (used to add extra rollouts on chosen tasks).
    `cache_only=True` never launches OpenCode: it returns whatever is cached and logs what is missing.
    """
    ev = eval_settings(cfg, key)
    n_roll = rollouts or ev["rollouts"]
    hh = harness_hash(hdir, key)
    cache = _cached(key, hh)
    wanted = {(t.id, i) for t in tasks for i in range(n_roll)}
    cache = {k: v for k, v in cache.items() if k in wanted}
    todo = [(t, i) for t in tasks for i in range(n_roll) if (t.id, i) not in cache]
    if cache_only:
        if todo:
            log(f"[{key} {hh}] cache-only: {len(todo)} rollout(s) not cached, skipped")
        return [cache[(t.id, i)] for t in tasks for i in range(n_roll) if (t.id, i) in cache]
    if budget is not None:
        if len(todo) > budget[0]:
            raise BudgetExceeded(f"need {len(todo)} rollouts, {budget[0]} left in this command's cap")
        budget[0] -= len(todo)
    log(f"[{key} {hh}] {len(tasks)} tasks x {n_roll} rollouts: {len(cache)} cached, {len(todo)} to run")
    out_root = RUNS_DIR / "rollouts"
    results = [cache[(t.id, i)] for t in tasks for i in range(n_roll) if (t.id, i) in cache]
    RUNS_DIR.mkdir(exist_ok=True)
    with ThreadPoolExecutor(max_workers=ev["concurrency"]) as pool:
        futs = {pool.submit(run_rollout, t, hdir, key, i, out_root, ev["timeout_s"]): (t, i) for t, i in todo}
        for f in as_completed(futs):
            r: Rollout = f.result()
            rec = asdict(r)
            with RESULTS.open("a") as fh:
                fh.write(json.dumps(rec) + "\n")
            results.append(rec)
            mark = "PASS" if r.score else ("ERR " if r.error else "fail")
            log(f"  {mark} {r.task} r{r.rollout}  checks {r.checks_passed}/{r.checks_total}  "
                f"steps {r.steps}  tools {r.tool_calls} (err {r.tool_errors})  {r.duration_s}s"
                + (f"  [{r.error[:120]}]" if r.error else ""))
    return results


def per_task_scores(results: list[dict]) -> dict[str, float]:
    by: dict[str, list[float]] = {}
    for r in results:
        by.setdefault(r["task"], []).append(r["score"])
    return {t: sum(v) / len(v) for t, v in by.items()}


def summary(results: list[dict]) -> dict:
    n = len(results) or 1
    return {
        "rollouts": len(results),
        "pass_rate": round(sum(r["score"] for r in results) / n, 3),
        "mean_steps": round(sum(r["steps"] for r in results) / n, 1),
        "tool_error_rate": round(sum(r["tool_errors"] for r in results) / max(1, sum(r["tool_calls"] for r in results)), 3),
        "ran_tests_rate": round(sum(r["ran_tests"] for r in results) / n, 3),
        "mean_tokens": round(sum(r["tokens_out"] + r["tokens_reasoning"] for r in results) / n),
        "mean_duration_s": round(sum(r["duration_s"] for r in results) / n, 1),
        "timeouts": sum(r["timed_out"] for r in results),
        "errors": sum(bool(r["error"]) for r in results),
    }
