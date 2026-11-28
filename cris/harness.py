"""A harness = harness/base.md + harness/overlays/<key>.md + harness/models/<key>.yaml + harness/plugins/.

OpenCode V2 markdown agents take their system prompt from the file body and have no include
syntax, so base + overlay are rendered into one agent file per model inside each task workspace.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
from pathlib import Path
from typing import Any

import yaml

from . import ROOT

HARNESS_DIR = ROOT / "harness"
HISTORY_DIR = HARNESS_DIR / ".history"
_COMMENT = re.compile(r"<!--.*?-->", re.S)


def agent_id(key: str) -> str:
    return f"cris-{key}"


def model_params(hdir: Path, key: str) -> dict[str, Any]:
    return yaml.safe_load((hdir / "models" / f"{key}.yaml").read_text()) or {}


def system_prompt(hdir: Path, key: str) -> str:
    base = (hdir / "base.md").read_text().strip()
    overlay_path = hdir / "overlays" / f"{key}.md"
    overlay = _COMMENT.sub("", overlay_path.read_text()).strip() if overlay_path.exists() else ""
    return base + ("\n\n" + overlay if overlay else "") + "\n"


def harness_files(hdir: Path, key: str) -> dict[str, str]:
    """Every file that defines the harness for `key`, relative path -> text."""
    files = {"base.md": "", f"overlays/{key}.md": "", f"models/{key}.yaml": ""}
    for rel in list(files):
        p = hdir / rel
        files[rel] = p.read_text() if p.exists() else ""
    for p in sorted((hdir / "plugins").rglob("*")):
        if p.is_file():
            files[str(p.relative_to(hdir))] = p.read_text()
    return files


def harness_hash(hdir: Path, key: str) -> str:
    h = hashlib.sha256()
    for rel, text in sorted(harness_files(hdir, key).items()):
        h.update(rel.encode() + b"\0" + text.encode() + b"\0")
    return h.hexdigest()[:12]


def render(hdir: Path, key: str, workspace: Path) -> str:
    """Install the harness for `key` into workspace/.opencode. Returns the agent id."""
    params = model_params(hdir, key)
    aid = agent_id(key)
    oc = workspace / ".opencode"
    (oc / "agents").mkdir(parents=True, exist_ok=True)
    front = {
        "description": f"cris harness for {key}",
        "mode": "primary",
        "model": params["model"],
    }
    if params.get("steps"):
        front["steps"] = int(params["steps"])
    if params.get("permissions"):
        front["permissions"] = params["permissions"]
    text = "---\n" + yaml.safe_dump(front, sort_keys=False) + "---\n\n" + system_prompt(hdir, key)
    (oc / "agents" / f"{aid}.md").write_text(text)

    plugins = hdir / "plugins"
    if plugins.exists():
        shutil.copytree(plugins, oc / "plugins", dirs_exist_ok=True)
    (oc / "cris").mkdir(exist_ok=True)
    (oc / "cris" / "params.json").write_text(
        json.dumps({aid: {"temperature": params.get("temperature")}}, indent=2)
    )
    return aid


def snapshot(hdir: Path = HARNESS_DIR) -> Path:
    """Copy the whole harness dir into .history/<hash-of-all-models> so any version can be restored."""
    h = hashlib.sha256()
    for p in sorted(hdir.rglob("*")):
        if p.is_file() and ".history" not in p.parts:
            h.update(str(p.relative_to(hdir)).encode() + p.read_bytes())
    dest = HISTORY_DIR / h.hexdigest()[:12]
    if not dest.exists():
        shutil.copytree(hdir, dest, ignore=shutil.ignore_patterns(".history"))
    return dest


def copy_harness(src: Path, dest: Path) -> Path:
    shutil.copytree(src, dest, ignore=shutil.ignore_patterns(".history"), dirs_exist_ok=True)
    return dest
