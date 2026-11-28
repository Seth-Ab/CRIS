"""Self-Improvement Memory: ONE append-only file shared by every model.

Each record names the model it came from (`model_key`), so the proposer can see cross-model
patterns ("GLM had this too, and the fix was X"). Kinds:

    root_cause   a diagnosed failure pattern, with the tasks it explains
    attempt      a proposed harness change and its measured effect (accepted or rejected)
    note         free-form (e.g. carried over from a previous model version)
"""

from __future__ import annotations

import json
import time
import uuid
from pathlib import Path

from . import ROOT

SIM_PATH = ROOT / "sim" / "sim.jsonl"


def append(kind: str, model_key: str, **fields) -> dict:
    rec = {"id": uuid.uuid4().hex[:10], "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "kind": kind,
           "model_key": model_key, **fields}
    SIM_PATH.parent.mkdir(exist_ok=True)
    with SIM_PATH.open("a") as fh:
        fh.write(json.dumps(rec) + "\n")
    return rec


def update(rec_id: str, **fields) -> dict:
    """Update one record in place (used by regate/adopt). Every other line is kept byte-for-byte."""
    lines = SIM_PATH.read_text().splitlines()
    for n, line in enumerate(lines):
        if line.strip() and json.loads(line)["id"] == rec_id:
            rec = {**json.loads(line), **fields}
            lines[n] = json.dumps(rec)
            SIM_PATH.write_text("\n".join(lines) + "\n")
            return rec
    raise KeyError(rec_id)


def load(path: Path = SIM_PATH) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def render_for_prompt(records: list[dict], limit: int = 80) -> str:
    """Compact view of memory for the proposer: newest last."""
    lines = []
    for r in records[-limit:]:
        if r["kind"] == "root_cause":
            lines.append(f"- [{r['model_key']}] ROOT CAUSE {r['id']}: {r.get('summary','')} (tasks: {', '.join(r.get('tasks', []))})")
        elif r["kind"] == "attempt":
            verdict = (r.get("verdict") or ("accepted" if r.get("accepted") else "rejected")).upper()
            if r.get("adopted"):
                verdict += " (adopted into harness)"
            ci, cost = r.get("ci", {}), r.get("cost_ci", {})
            b, c = r.get("base_summary", {}), r.get("cand_summary", {})
            stats = f"pass delta {ci.get('mean')} CI [{ci.get('lo')}, {ci.get('hi')}]"
            if cost:
                stats += f"; {cost.get('metric')} change {cost.get('mean', 0):+.0%} CI [{cost.get('lo', 0):+.0%}, {cost.get('hi', 0):+.0%}]"
            if b and c:
                stats += f"; pass {b.get('pass_rate')}->{c.get('pass_rate')}, steps {b.get('mean_steps')}->{c.get('mean_steps')}"
            lines.append(f"- [{r['model_key']}] {verdict} change for {r.get('root_cause','?')} in {r.get('fix_location','?')} "
                         f"({', '.join(r.get('files', []))}): {r.get('rationale','')[:300]} -> {r.get('reason','')}; {stats}")
        else:
            lines.append(f"- [{r['model_key']}] NOTE: {r.get('text','')}")
    return "\n".join(lines) or "(memory is empty)"
