"""Check the task set itself: each seed repo must FAIL its hidden checks, and seed + reference/
(when the task has one) must PASS them. Run after adding or editing tasks."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path

from .runner import run_checks
from .tasks import Task


def _ws(task: Task, with_reference: bool) -> Path:
    ws = Path(tempfile.mkdtemp(prefix=f"cris-validate-{task.id}-"))
    ignore = shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc")
    shutil.copytree(task.repo, ws, dirs_exist_ok=True, ignore=ignore)
    if with_reference:
        shutil.copytree(task.dir / "reference", ws, dirs_exist_ok=True, ignore=ignore)
    return ws


def validate(task: Task) -> tuple[bool, str]:
    out = Path(tempfile.mkdtemp(prefix="cris-validate-out-"))
    try:
        ws = _ws(task, False)
        sp, st, _ = run_checks(task.checks, ws, out)
        shutil.rmtree(ws, ignore_errors=True)
        msg = f"seed {sp}/{st}"
        ok = sp < st
        if (task.dir / "reference").is_dir():
            ws = _ws(task, True)
            rp, rt, output = run_checks(task.checks, ws, out)
            shutil.rmtree(ws, ignore_errors=True)
            msg += f"  reference {rp}/{rt}"
            if rp != rt:
                ok = False
                msg += "\n" + "\n".join(l for l in output.splitlines() if l.startswith(("FAILED", "ERROR", "E ")))[:3000]
        else:
            msg += "  (no reference)"
        if sp == st:
            msg += "  <- seed already passes"
        return ok, msg
    finally:
        shutil.rmtree(out, ignore_errors=True)
