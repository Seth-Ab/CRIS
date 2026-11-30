"""Held-out check of the adopted GLM overlay + noise floor of the seed harness.

1. Held-out: seed vs current harness on the heldout split (2 rollouts each, 60 runs).
2. Noise floor: seed harness on evolve, rollouts r2-r3 (30 new runs), compared with the cached
   r0-r1 of the SAME harness. Any "difference" there is pure run-to-run noise.

Writes runs/heldout_noise.json. Usage: uv run python scripts/heldout_noise.py
"""

from __future__ import annotations

import json
from pathlib import Path

from cris import ROOT
from cris.config import load_config
from cris.evaluate import evaluate, summary
from cris.gate import decide
from cris.harness import HARNESS_DIR
from cris.tasks import load_tasks

SEED = ROOT / "harness" / ".history" / "e3622368dec6"
KEY = "glm"


def main() -> None:
    cfg = load_config()
    opt = cfg["optimize"]
    budget = [cfg["eval"]["max_rollouts_per_command"]]
    heldout, evolve = load_tasks("heldout"), load_tasks("evolve")
    out = {}

    # 1. held-out
    base = [r for r in evaluate(heldout, SEED, KEY, cfg, budget) if not r.get("error")]
    cand = [r for r in evaluate(heldout, HARNESS_DIR, KEY, cfg, budget) if not r.get("error")]
    out["heldout"] = {"seed": summary(base), "current": summary(cand), "gate": decide(base, cand, opt)}
    print("HELDOUT", json.dumps(out["heldout"], indent=1), flush=True)

    # 2. noise floor: same harness, two independent batches
    allr = [r for r in evaluate(evolve, SEED, KEY, cfg, budget, rollouts=4) if not r.get("error")]
    a = [r for r in allr if r["rollout"] in (0, 1)]
    b = [r for r in allr if r["rollout"] in (2, 3)]
    out["noise"] = {"batch_r01": summary(a), "batch_r23": summary(b), "gate": decide(a, b, opt)}
    print("NOISE", json.dumps(out["noise"], indent=1), flush=True)

    (ROOT / "runs" / "heldout_noise.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
