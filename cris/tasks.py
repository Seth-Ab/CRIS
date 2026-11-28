"""Eval tasks live in tasks/<id>/:

    task.yaml   id, split (evolve | heldout), prompt, tags, optional timeout_s
    repo/       starting files the agent sees (may include visible tests)
    checks/     hidden pytest files, copied in only after the agent finishes
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml

from . import ROOT

TASKS_DIR = ROOT / "tasks"


@dataclass
class Task:
    id: str
    split: str
    prompt: str
    dir: Path
    tags: list[str] = field(default_factory=list)
    timeout_s: int | None = None

    @property
    def repo(self) -> Path:
        return self.dir / "repo"

    @property
    def checks(self) -> Path:
        return self.dir / "checks"


def load_tasks(split: str | None = None, ids: list[str] | None = None) -> list[Task]:
    out = []
    for f in sorted(TASKS_DIR.glob("*/task.yaml")):
        d = yaml.safe_load(f.read_text())
        t = Task(
            id=d.get("id", f.parent.name),
            split=d["split"],
            prompt=d["prompt"].strip(),
            dir=f.parent,
            tags=d.get("tags", []),
            timeout_s=d.get("timeout_s"),
        )
        if split and split != "all" and t.split != split:
            continue
        if ids and t.id not in ids:
            continue
        out.append(t)
    return out
