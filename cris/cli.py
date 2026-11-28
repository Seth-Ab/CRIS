from __future__ import annotations

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

from . import sim
from .config import load_config
from .evaluate import BudgetExceeded, evaluate, load_results, per_task_scores, summary
from .harness import HARNESS_DIR, harness_hash, render
from .stats import paired_bootstrap
from .tasks import load_tasks


def _models(arg: str, cfg: dict) -> list[str]:
    return cfg["models"] if arg == "all" else arg.split(",")


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="cris")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("tasks", help="list eval tasks")

    v = sub.add_parser("validate", help="seed must fail hidden checks; seed + reference/ must pass")
    v.add_argument("--tasks", help="comma-separated task ids")

    r = sub.add_parser("render", help="write a model's rendered harness into a directory (inspect it)")
    r.add_argument("model"); r.add_argument("dest", type=Path)
    r.add_argument("--harness", type=Path, default=HARNESS_DIR)

    e = sub.add_parser("eval", help="run a harness over tasks")
    e.add_argument("--model", default="all"); e.add_argument("--split", default="evolve")
    e.add_argument("--tasks", help="comma-separated task ids"); e.add_argument("--rollouts", type=int)
    e.add_argument("--harness", type=Path, default=HARNESS_DIR)

    c = sub.add_parser("compare", help="paired bootstrap of two harness dirs on one model")
    c.add_argument("--model", required=True); c.add_argument("--base", type=Path, required=True)
    c.add_argument("--cand", type=Path, default=HARNESS_DIR); c.add_argument("--split", default="heldout")

    o = sub.add_parser("optimize", help="run CRSI rounds (one model at a time)")
    o.add_argument("--model", default="all"); o.add_argument("--rounds", type=int, default=1)

    rg = sub.add_parser("regate", help="re-score a past round with the current gate (cached rollouts only, no API calls)")
    rg.add_argument("round")

    ad = sub.add_parser("adopt", help="copy a past round's candidate into harness/ and mark it in SIM")
    ad.add_argument("round"); ad.add_argument("cand", type=int)
    ad.add_argument("--note", default="adopted manually")

    sub.add_parser("sim", help="print the shared memory")
    sub.add_parser("report", help="pass rate per model x harness version x split")

    a = p.parse_args(argv)
    cfg = load_config()
    budget = [cfg["eval"]["max_rollouts_per_command"]]

    try:
        if a.cmd == "tasks":
            for t in load_tasks("all"):
                print(f"{t.split:8} {t.id:28} {','.join(t.tags)}")
        elif a.cmd == "validate":
            from .validate import validate
            bad = 0
            for t in load_tasks("all", a.tasks.split(",") if a.tasks else None):
                ok, msg = validate(t)
                bad += not ok
                print(f"{'ok  ' if ok else 'BAD '} {t.split:8} {t.id:26} {msg}")
            print(f"{bad} bad task(s)")
            return 1 if bad else 0
        elif a.cmd == "render":
            aid = render(a.harness, a.model, a.dest)
            print(f"rendered {aid} into {a.dest}/.opencode (harness {harness_hash(a.harness, a.model)})")
        elif a.cmd == "eval":
            if a.rollouts:
                cfg["eval"]["rollouts"] = a.rollouts
            tasks = load_tasks(a.split, a.tasks.split(",") if a.tasks else None)
            for mk in _models(a.model, cfg):
                res = evaluate(tasks, a.harness, mk, cfg, budget)
                print(mk, json.dumps(summary(res)))
        elif a.cmd == "compare":
            tasks = load_tasks(a.split)
            b = per_task_scores(evaluate(tasks, a.base, a.model, cfg, budget))
            k = per_task_scores(evaluate(tasks, a.cand, a.model, cfg, budget))
            print(json.dumps(paired_bootstrap(b, k, cfg["optimize"]["bootstrap_samples"], cfg["optimize"]["ci_level"])))
        elif a.cmd == "optimize":
            from .optimize import run_round
            for n in range(a.rounds):
                for mk in _models(a.model, cfg):
                    print(f"=== round {n + 1}/{a.rounds}: {mk} ===")
                    print(json.dumps(run_round(mk, cfg, budget)))
        elif a.cmd == "regate":
            from .optimize import regate
            regate(a.round, cfg)
        elif a.cmd == "adopt":
            from .optimize import adopt
            adopt(a.round, a.cand, a.note)
        elif a.cmd == "sim":
            print(sim.render_for_prompt(sim.load(), limit=10_000))
        elif a.cmd == "report":
            groups = defaultdict(list)
            for rec in load_results():
                if not rec.get("error"):
                    groups[(rec["model_key"], rec["harness"], rec["split"])].append(rec)
            current = {mk: harness_hash(HARNESS_DIR, mk) for mk in cfg["models"]}
            for (mk, hh, split), recs in sorted(groups.items()):
                tag = " (current)" if current.get(mk) == hh else ""
                print(f"{mk:6} {hh}{tag:10} {split:8} {json.dumps(summary(recs))}")
    except BudgetExceeded as ex:
        print(f"stopped: {ex}. Raise eval.max_rollouts_per_command in config.yaml if intended.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
