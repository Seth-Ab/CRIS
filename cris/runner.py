"""One rollout = one task, one model, one harness version, run headless through `opencode run`."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .harness import harness_hash, render
from .tasks import Task

CHECKS_DIRNAME = "_cris_checks"


@dataclass
class Rollout:
    task: str
    split: str
    model_key: str
    model: str
    harness: str
    rollout: int
    score: float = 0.0              # 1.0 iff every hidden check passed
    checks_passed: int = 0
    checks_total: int = 0
    steps: int = 0
    tool_calls: int = 0
    tool_errors: int = 0
    tools_used: dict[str, int] = field(default_factory=dict)
    ran_tests: bool = False         # did the agent run pytest itself?
    tokens_in: int = 0
    tokens_out: int = 0
    tokens_reasoning: int = 0
    finish_reason: str = ""
    final_text: str = ""
    duration_s: float = 0.0
    timed_out: bool = False
    exit_code: int | None = None
    error: str = ""                 # infrastructure failure: rollout is not cached and is rerun
    warnings: list[str] = field(default_factory=list)   # non-fatal opencode errors (e.g. denied web search)
    artifacts: str = ""             # dir holding events.jsonl, diff.patch, checks.txt


def _git(ws: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=ws, capture_output=True, text=True).stdout


def _prepare_workspace(task: Task) -> Path:
    ws = Path(tempfile.mkdtemp(prefix=f"cris-{task.id}-"))
    shutil.copytree(task.repo, ws, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc"))
    _git(ws, "init", "-q")
    (ws / ".git" / "info").mkdir(parents=True, exist_ok=True)
    (ws / ".git" / "info" / "exclude").write_text(f".opencode/\n{CHECKS_DIRNAME}/\n__pycache__/\n.pytest_cache/\n")
    _git(ws, "add", "-A")
    _git(ws, "-c", "user.name=cris", "-c", "user.email=cris@localhost", "commit", "-qm", "seed")
    return ws


def _parse_events(lines: list[str], r: Rollout) -> None:
    for line in lines:
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind, part = ev.get("type"), ev.get("part", {})
        if kind == "error":
            r.warnings.append(f"opencode: {ev.get('error', {}).get('message', ev)}")
        elif kind == "step_start":
            r.steps += 1
        elif kind == "tool_use":
            r.tool_calls += 1
            tool = part.get("tool", "?")
            r.tools_used[tool] = r.tools_used.get(tool, 0) + 1
            state = part.get("state", {})
            if state.get("status") == "error":
                r.tool_errors += 1
            cmd = json.dumps(state.get("input", {}))
            if tool in ("bash", "shell") and "pytest" in cmd:
                r.ran_tests = True
        elif kind == "text":
            r.final_text = part.get("text", "")
        elif kind == "step_finish":
            r.finish_reason = part.get("reason", "")
            t = part.get("tokens", {})
            r.tokens_in += t.get("input", 0)
            r.tokens_out += t.get("output", 0)
            r.tokens_reasoning += t.get("reasoning", 0)


def run_checks(checks: Path, ws: Path, out: Path) -> tuple[int, int, str]:
    """Copy hidden checks into ws and run them. Returns (passed, total, output).

    A hang or crash counts as an agent failure (0 passed), not an infrastructure error.
    """
    dest = ws / CHECKS_DIRNAME
    shutil.rmtree(dest, ignore_errors=True)
    shutil.copytree(checks, dest)
    junit = out / "junit.xml"
    junit.unlink(missing_ok=True)
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "pytest", CHECKS_DIRNAME, "-q", "-p", "no:cacheprovider",
             f"--junitxml={junit}", "--rootdir", str(ws)],
            cwd=ws, capture_output=True, text=True, timeout=120,
            env={"PYTHONPATH": str(ws), "PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"},
        )
        output = proc.stdout + proc.stderr
    except subprocess.TimeoutExpired:
        return 0, 1, "hidden checks timed out after 120s"
    try:
        suite = ET.parse(junit).getroot()
        suite = suite if suite.tag == "testsuite" else suite.find("testsuite")
        total = int(suite.get("tests", 0))
        bad = int(suite.get("failures", 0)) + int(suite.get("errors", 0)) + int(suite.get("skipped", 0))
        return max(0, total - bad), max(total, 1), output
    except Exception:
        return 0, 1, output


def _run_checks(task: Task, ws: Path, out: Path, r: Rollout) -> None:
    r.checks_passed, r.checks_total, output = run_checks(task.checks, ws, out)
    (out / "checks.txt").write_text(output)
    r.score = 1.0 if r.checks_passed == r.checks_total else 0.0


def run_rollout(task: Task, hdir: Path, key: str, idx: int, out_root: Path, timeout_s: int) -> Rollout:
    from .harness import model_params

    hh = harness_hash(hdir, key)
    r = Rollout(task=task.id, split=task.split, model_key=key, model=model_params(hdir, key)["model"],
                harness=hh, rollout=idx)
    out = out_root / f"{task.id}__{key}__{hh}__r{idx}"
    out.mkdir(parents=True, exist_ok=True)
    r.artifacts = str(out)
    ws = _prepare_workspace(task)
    try:
        aid = render(hdir, key, ws)
        cmd = ["opencode", "run", "--agent", aid, "--format", "json", "--auto", "--archived",
               "--title", f"cris {task.id} {key} {hh} r{idx}", task.prompt]
        t0 = time.time()
        # OpenCode resolves the project from $PWD, not the process cwd; without this it would
        # load agents from wherever cris was launched and fail with "Agent not found".
        env = {**os.environ, "PWD": str(ws)}
        try:
            proc = subprocess.run(cmd, cwd=ws, env=env, capture_output=True, text=True,
                                  timeout=task.timeout_s or timeout_s)
            stdout, r.exit_code = proc.stdout, proc.returncode
            if proc.returncode:
                r.error = proc.stderr.strip()[-2000:] or f"opencode exited {proc.returncode}"
        except subprocess.TimeoutExpired as e:
            r.timed_out = True
            stdout = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or "")
        r.duration_s = round(time.time() - t0, 1)
        (out / "events.jsonl").write_text(stdout)
        _parse_events(stdout.splitlines(), r)
        # An error event is only an infrastructure failure if the agent never got going.
        if r.warnings and r.steps == 0 and not r.timed_out:
            r.error = r.error or r.warnings[0]
        (out / "diff.patch").write_text(_git(ws, "diff", "HEAD") + _git(ws, "status", "--short"))
        _run_checks(task, ws, out, r)
    except Exception as e:
        r.error = f"{type(e).__name__}: {e}"
    finally:
        shutil.rmtree(ws, ignore_errors=True)
    (out / "record.json").write_text(json.dumps(asdict(r), indent=2))
    return r
