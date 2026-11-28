"""One CRSI round for one model:

    evaluate current harness -> digest failures -> proposer diagnoses root causes + proposes K edits
    (seeing the WHOLE shared memory) -> selector screens to M before anything runs -> evaluate the
    survivors on the evolve split -> accept the best whose paired-bootstrap CI is above zero ->
    write everything to SIM.

Editable surface per model: base.md (shared!), overlays/<key>.md, models/<key>.yaml, plugins/**.
"""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import time
from pathlib import Path

from . import sim
from .evaluate import RUNS_DIR, evaluate, per_task_scores, summary
from .harness import HARNESS_DIR, copy_harness, harness_files, snapshot
from .stats import paired_bootstrap
from .tasks import Task, load_tasks

SHARED_PREFIXES = ("base.md", "plugins/")


def _tail(path: Path, n: int) -> str:
    try:
        t = path.read_text()
    except FileNotFoundError:
        return ""
    return t if len(t) <= n else "...\n" + t[-n:]


def _tool_trace(events_path: Path, limit: int = 40) -> str:
    out = []
    try:
        lines = events_path.read_text().splitlines()
    except FileNotFoundError:
        return ""
    for line in lines:
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "tool_use":
            p = ev["part"]
            st = p.get("state", {})
            arg = json.dumps(st.get("input", {}))[:160]
            out.append(f"{p.get('tool')}({arg}) -> {st.get('status')}"
                       + (f": {str(st.get('error') or st.get('output',''))[:160]}" if st.get("status") == "error" else ""))
    out = [re.sub(r"(/private)?/(var|tmp)/\S*?/cris-[\w-]+?-[a-z0-9_]{8}", "<ws>", line) for line in out]
    if len(out) > limit:
        out = out[:limit // 2] + [f"... {len(out) - limit} more ..."] + out[-limit // 2:]
    return "\n".join(out)


def failure_digests(results: list[dict], tasks: dict[str, Task], max_items: int = 12) -> str:
    fails = [r for r in results if r["score"] < 1][:max_items]
    blocks = []
    for r in fails:
        a = Path(r["artifacts"])
        blocks.append(f"""### {r['task']} (rollout {r['rollout']})
task prompt: {tasks[r['task']].prompt}
hidden checks: {r['checks_passed']}/{r['checks_total']} passed | steps {r['steps']} | tool calls {r['tool_calls']} (errors {r['tool_errors']}) | agent ran tests: {r['ran_tests']} | finish: {r['finish_reason']} | timed out: {r['timed_out']}
{('error: ' + r['error'][:400]) if r['error'] else ''}
final message: {r['final_text'][:400]}
tool trace:
{_tool_trace(a / 'events.jsonl')}
diff:
{_tail(a / 'diff.patch', 2500)}
hidden check output:
{_tail(a / 'checks.txt', 1500)}""")
    return "\n\n".join(blocks) or "(no failures)"


def call_llm(spec: dict, prompt: str) -> str:
    proc = subprocess.run(spec["command"], input=prompt, capture_output=True, text=True,
                          timeout=spec.get("timeout_s", 900))
    if proc.returncode:
        raise RuntimeError(f"{spec['command'][0]} failed: {proc.stderr[-1000:]}")
    return proc.stdout


def extract_json(text: str) -> dict:
    m = re.search(r"```json\s*(.*?)```", text, re.S)
    raw = m.group(1) if m else text[text.find("{"): text.rfind("}") + 1]
    return json.loads(raw)


PROPOSER_PROMPT = """You are the PROPOSER in a recursive self-improvement loop that tunes an OpenCode agent harness
for one model: {key} ({model}). The harness is a system prompt (shared base.md + a per-model overlay),
per-model params (models/{key}.yaml: model, steps, temperature), and OpenCode plugins (TypeScript, V2 API:
`Plugin.define({{ id, setup(ctx) }})`, hooks like ctx.session.hook("context", ev => ...) which can edit
ev.system / ev.messages / ev.tools / ev.options, and ctx.tool.hook("execute.before"|"execute.after", ...)).

Rules:
- Diagnose ROOT CAUSES from the failures below, not symptoms. Cite task ids.
- Fix location: a root cause seen only for {key} -> overlays/{key}.md or models/{key}.yaml.
  A root cause seen for two or more models (check the shared memory) -> base.md. Plugins are shared too.
- Do not repeat changes the memory shows were already rejected unless you explain what is different.
- Never mention specific task names, file names or expected answers in the harness: fixes must generalize
  to unseen tasks (a held-out split is checked later).
- Prefer small, targeted edits. Each candidate is independent and is applied to the CURRENT harness.
- Give the FULL new content of each file you change.

## Current harness files
{files}

## Score on evolve split
{summary}

## Shared memory (all models; [model] = provenance)
{memory}

## Failures for {key}
{digests}

Reply with ONE ```json block:
{{"root_causes": [{{"summary": "...", "tasks": ["..."], "seen_in_models": ["{key}", ...]}}],
  "candidates": [{{"root_cause": 0, "fix_location": "overlay|base|params|plugin",
                  "rationale": "...", "files": {{"overlays/{key}.md": "<full new content>"}}}}]}}
Propose exactly {k} candidates."""

SELECTOR_PROMPT = """You are the SELECTOR in a harness-optimization loop for model {key}. Running a candidate costs real
quota, so screen the proposals below and keep at most {m} that are most likely to raise the pass rate on
UNSEEN tasks. Reject candidates that overfit to specific tasks, break the file formats (YAML frontmatter
params, TypeScript plugins), duplicate rejected attempts in memory, or edit base.md/plugins for a problem
seen in only one model.

## Root causes
{root_causes}

## Candidates
{candidates}

## Shared memory
{memory}

Reply with ONE ```json block: {{"keep": [<candidate indices>], "notes": "..."}}"""


def _allowed(rel: str, key: str) -> bool:
    return rel in ("base.md", f"overlays/{key}.md", f"models/{key}.yaml") or rel.startswith("plugins/")


def run_round(key: str, cfg: dict, budget: list[int], log=print) -> dict:
    opt = cfg["optimize"]
    round_id = time.strftime("%Y%m%d-%H%M%S") + f"-{key}"
    rdir = RUNS_DIR / "rounds" / round_id
    rdir.mkdir(parents=True, exist_ok=True)
    tasks = load_tasks("evolve")
    tmap = {t.id: t for t in tasks}

    base_results = evaluate(tasks, HARNESS_DIR, key, cfg, budget, log)
    base_scores = per_task_scores(base_results)
    base_sum = summary(base_results)
    log(f"baseline {key}: {base_sum}")
    if all(r["score"] == 1 for r in base_results):
        log("every evolve task passes; add harder tasks before optimizing further")
        return {"round": round_id, "accepted": None, "baseline": base_sum}

    from .harness import model_params
    files = harness_files(HARNESS_DIR, key)
    memory = sim.render_for_prompt(sim.load())
    prompt = PROPOSER_PROMPT.format(
        key=key, model=model_params(HARNESS_DIR, key)["model"], k=opt["candidates"],
        files="\n\n".join(f"--- {rel} ---\n{text}" for rel, text in files.items()),
        summary=json.dumps(base_sum), memory=memory, digests=failure_digests(base_results, tmap))
    (rdir / "proposer_prompt.md").write_text(prompt)
    log("proposer: diagnosing and proposing...")
    raw = call_llm(cfg["proposer"], prompt)
    (rdir / "proposer_reply.md").write_text(raw)
    proposal = extract_json(raw)

    rc_ids = []
    for rc in proposal.get("root_causes", []):
        rec = sim.append("root_cause", key, summary=rc.get("summary", ""), tasks=rc.get("tasks", []),
                         seen_in_models=rc.get("seen_in_models", [key]), round=round_id)
        rc_ids.append(rec["id"])
    cands = proposal.get("candidates", [])
    for c in cands:
        c["files"] = {rel: txt for rel, txt in c.get("files", {}).items() if _allowed(rel, key)}

    sel_raw = call_llm(cfg["selector"], SELECTOR_PROMPT.format(
        key=key, m=opt["keep_after_screen"], memory=memory,
        root_causes=json.dumps(proposal.get("root_causes", []), indent=1),
        candidates="\n\n".join(f"[{i}] {c.get('fix_location')}: {c.get('rationale')}\n"
                               + "\n".join(f"--- {rel} ---\n{t}" for rel, t in c["files"].items())
                               for i, c in enumerate(cands))))
    (rdir / "selector_reply.md").write_text(sel_raw)
    keep = [i for i in extract_json(sel_raw).get("keep", []) if 0 <= i < len(cands) and cands[i]["files"]]
    keep = keep[: opt["keep_after_screen"]]
    log(f"selector kept {keep} of {len(cands)}")

    outcomes = []
    for i in keep:
        c = cands[i]
        cdir = copy_harness(HARNESS_DIR, rdir / f"cand{i}")
        for rel, text in c["files"].items():
            (cdir / rel).parent.mkdir(parents=True, exist_ok=True)
            (cdir / rel).write_text(text)
        shared = any(rel.startswith(SHARED_PREFIXES) for rel in c["files"])
        check_models = cfg["models"] if (shared and opt["base_edits_check_all_models"]) else [key]
        cis, ok = {}, True
        for mk in check_models:
            mb = base_scores if mk == key else per_task_scores(evaluate(tasks, HARNESS_DIR, mk, cfg, budget, log))
            cs = per_task_scores(evaluate(tasks, cdir, mk, cfg, budget, log))
            ci = paired_bootstrap(mb, cs, opt["bootstrap_samples"], opt["ci_level"])
            cis[mk] = ci
            # target model must improve with CI > 0; other models must not get worse on average
            ok &= (ci["lo"] > 0) if mk == key else (ci["mean"] >= 0)
        rc_idx = c.get("root_cause", 0)
        rc_ref = rc_ids[rc_idx] if isinstance(rc_idx, int) and rc_idx < len(rc_ids) else str(rc_idx)
        log(f"cand{i} ({c.get('fix_location')}): {cis} -> {'ACCEPT' if ok else 'reject'}")
        outcomes.append({"i": i, "cand": c, "dir": cdir, "cis": cis, "ok": ok, "rc": rc_ref})

    winner = max((o for o in outcomes if o["ok"]), key=lambda o: o["cis"][key]["mean"], default=None)
    for o in outcomes:
        sim.append("attempt", key, root_cause=o["rc"], fix_location=o["cand"].get("fix_location"),
                   rationale=o["cand"].get("rationale", ""), files=sorted(o["cand"]["files"]),
                   ci=o["cis"][key], ci_by_model=o["cis"], accepted=o is winner, round=round_id)
    if winner:
        snapshot()  # keep the pre-change version restorable
        for rel, text in winner["cand"]["files"].items():
            (HARNESS_DIR / rel).parent.mkdir(parents=True, exist_ok=True)
            (HARNESS_DIR / rel).write_text(text)
        snapshot()
        log(f"accepted cand{winner['i']} into harness/")
    (rdir / "outcome.json").write_text(json.dumps(
        {"baseline": base_sum, "keep": keep,
         "outcomes": [{"i": o["i"], "cis": o["cis"], "ok": o["ok"]} for o in outcomes],
         "accepted": winner["i"] if winner else None}, indent=2))
    return {"round": round_id, "accepted": winner["i"] if winner else None, "baseline": base_sum}


def carry_over(old_key: str, new_key: str, new_model: str) -> None:
    """New model version in the same family: start from the old overlay + params, note it in SIM."""
    shutil.copy(HARNESS_DIR / "overlays" / f"{old_key}.md", HARNESS_DIR / "overlays" / f"{new_key}.md")
    params = (HARNESS_DIR / "models" / f"{old_key}.yaml").read_text()
    params = re.sub(r"^model:.*$", f"model: {new_model}", params, flags=re.M)
    (HARNESS_DIR / "models" / f"{new_key}.yaml").write_text(params)
    sim.append("note", new_key, text=f"carried over overlay, params and memory from {old_key}; "
                                      f"run a cold-start control too (paper: carry-over can trail on the strongest model)")
