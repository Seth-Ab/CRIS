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
            verdict = "ACCEPTED" if r.get("accepted") else "rejected"
            lines.append(f"- [{r['model_key']}] {verdict} change for {r.get('root_cause','?')} in {r.get('fix_location','?')}: "
                         f"{r.get('rationale','')} -> delta {r.get('ci',{}).get('mean')} CI [{r.get('ci',{}).get('lo')}, {r.get('ci',{}).get('hi')}]")
        else:
            lines.append(f"- [{r['model_key']}] NOTE: {r.get('text','')}")
    return "\n".join(lines) or "(memory is empty)"
