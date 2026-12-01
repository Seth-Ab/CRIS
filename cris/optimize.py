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
from .evaluate import RUNS_DIR, evaluate, summary
from .gate import decide, disagreements
from .harness import HARNESS_DIR, copy_harness, harness_files, harness_hash, snapshot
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
{fix_rule}
- Memory verdicts: ACCEPTED changes are already in the harness. PROMISING changes fixed failures or cut
  cost but were not proven significant: build on or refine them rather than discarding the idea.
  REJECTED changes showed no benefit or made things worse: do not repeat them unless you explain
  what is different.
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


FIX_RULE_SHARED = """- Fix location: a root cause seen only for {key} -> overlays/{key}.md or models/{key}.yaml.
  A root cause seen for two or more models (check the shared memory) -> base.md. Plugins are shared too."""
FIX_RULE_LOCAL = """- Fix location: overlays/{key}.md or models/{key}.yaml ONLY. base.md and plugins are shared by every
  model and are frozen for {key} right now; candidates that edit them are discarded. Lessons from other
  models in the memory may not transfer to {key}: treat them as hints, not evidence."""


def shared_edits_ok(cfg: dict, key: str) -> bool:
    """May `key` propose base.md/plugin edits? optimize.shared_edit_models lists the models that may;
    unset means every model may (the original behaviour), [] freezes the shared files for everyone."""
    allowed = cfg["optimize"].get("shared_edit_models")
    return allowed is None or key in allowed


def _allowed(rel: str, key: str, shared_ok: bool = True) -> bool:
    if rel in (f"overlays/{key}.md", f"models/{key}.yaml"):
        return True
    return shared_ok and (rel == "base.md" or rel.startswith("plugins/"))


def run_round(key: str, cfg: dict, budget: list[int], log=print) -> dict:
    opt = cfg["optimize"]
    round_id = time.strftime("%Y%m%d-%H%M%S") + f"-{key}"
    rdir = RUNS_DIR / "rounds" / round_id
    rdir.mkdir(parents=True, exist_ok=True)
    tasks = load_tasks("evolve")
    tmap = {t.id: t for t in tasks}

    base_hash = harness_hash(HARNESS_DIR, key)
    # Keep the round's own baseline: harness/ changes once a candidate is accepted or adopted,
    # and regate must compare against what this round actually started from.
    copy_harness(HARNESS_DIR, rdir / "base")
    base_results = evaluate(tasks, HARNESS_DIR, key, cfg, budget, log)
    base_sum = summary(base_results)
    log(f"baseline {key}: {base_sum}")
    if all(r["score"] == 1 for r in base_results):
        log("every evolve task passes; add harder tasks before optimizing further")
        return {"round": round_id, "accepted": None, "baseline": base_sum}

    from .harness import model_params
    files = harness_files(HARNESS_DIR, key)
    memory = sim.render_for_prompt(sim.load())
    shared_ok = shared_edits_ok(cfg, key)
    prompt = PROPOSER_PROMPT.format(
        key=key, model=model_params(HARNESS_DIR, key)["model"], k=opt["candidates"],
        fix_rule=(FIX_RULE_SHARED if shared_ok else FIX_RULE_LOCAL).format(key=key),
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
        c["files"] = {rel: txt for rel, txt in c.get("files", {}).items() if _allowed(rel, key, shared_ok)}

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
        by_model = {mk: compare(tasks, HARNESS_DIR, cdir, mk, cfg, budget, log) for mk in check_models}
        rc_idx = c.get("root_cause", 0)
        rc_ref = rc_ids[rc_idx] if isinstance(rc_idx, int) and rc_idx < len(rc_ids) else str(rc_idx)
        o = {"i": i, "cand": c, "dir": cdir, "by_model": by_model, "rc": rc_ref}
        o["verdict"] = overall_verdict(o, key)
        log(f"cand{i} ({c.get('fix_location')}): {o['verdict'].upper()} - {by_model[key]['reason']} | "
            f"pass CI {by_model[key]['ci']} cost CI {by_model[key]['cost_ci']}")
        outcomes.append(o)

    winner = pick_winner(outcomes, key)
    for o in outcomes:
        record_attempt(o, key, round_id, accepted=o is winner)
    if winner:
        apply_candidate(winner["dir"], winner["cand"]["files"])
        log(f"accepted cand{winner['i']} into harness/")
    (rdir / "outcome.json").write_text(json.dumps(
        {"baseline": base_sum, "base_harness": base_hash, "keep": keep,
         "outcomes": [{"i": o["i"], "verdict": o["verdict"],
                       "by_model": {mk: {k: v for k, v in d.items() if k in ("verdict", "reason", "ci", "cost_ci")}
                                    for mk, d in o["by_model"].items()}} for o in outcomes],
         "accepted": winner["i"] if winner else None}, indent=2))
    return {"round": round_id, "accepted": winner["i"] if winner else None, "baseline": base_sum}


def compare(tasks: list[Task], base_dir: Path, cand_dir: Path, mk: str, cfg: dict, budget: list[int] | None,
            log=print, cache_only: bool = False) -> dict:
    """Evaluate both harnesses, add extra rollouts where they disagree, and run the gate."""
    opt, r = cfg["optimize"], cfg["eval"]["rollouts"]
    b = evaluate(tasks, base_dir, mk, cfg, budget, log, cache_only=cache_only)
    c = evaluate(tasks, cand_dir, mk, cfg, budget, log, cache_only=cache_only)
    extra = opt.get("extra_rollouts_on_disagreement", 0)
    dis = disagreements(b, c)
    if extra and dis:
        log(f"  {len(dis)} task(s) disagree ({', '.join(dis)}): +{extra} rollouts each on both sides")
        sub = [t for t in tasks if t.id in dis]
        b = [x for x in b if x["task"] not in dis] + evaluate(sub, base_dir, mk, cfg, budget, log, rollouts=r + extra, cache_only=cache_only)
        c = [x for x in c if x["task"] not in dis] + evaluate(sub, cand_dir, mk, cfg, budget, log, rollouts=r + extra, cache_only=cache_only)
    if cache_only:
        b, c = _matched(b, c)
    d = decide(b, c, opt)
    d["base_summary"], d["cand_summary"] = summary(b), summary(c)
    return d


def _matched(b: list[dict], c: list[dict]) -> tuple[list[dict], list[dict]]:
    """Keep only (task, rollout) pairs present on both sides. From cache, one side can have runs
    the other lacks (e.g. later noise-floor runs of the baseline), which would bias the comparison."""
    both = {(x["task"], x["rollout"]) for x in b} & {(x["task"], x["rollout"]) for x in c}
    return ([x for x in b if (x["task"], x["rollout"]) in both],
            [x for x in c if (x["task"], x["rollout"]) in both])


def overall_verdict(o: dict, key: str) -> str:
    """Target model's verdict, downgraded if a shared edit makes another model worse on average."""
    v = o["by_model"][key]["verdict"]
    others_ok = all(d["ci"]["mean"] >= 0 for mk, d in o["by_model"].items() if mk != key)
    if v == "accepted" and not others_ok:
        return "promising"
    return v


def pick_winner(outcomes: list[dict], key: str) -> dict | None:
    ok = [o for o in outcomes if o["verdict"] == "accepted"]
    return max(ok, key=lambda o: (o["by_model"][key]["ci"]["mean"], -o["by_model"][key]["cost_ci"]["mean"]), default=None)


def record_attempt(o: dict, key: str, round_id: str, accepted: bool) -> dict:
    d = o["by_model"][key]
    return sim.append(
        "attempt", key, root_cause=o["rc"], fix_location=o["cand"].get("fix_location"),
        rationale=o["cand"].get("rationale", ""), files=sorted(o["cand"]["files"]), cand=o["i"],
        cand_dir=str(o["dir"].relative_to(RUNS_DIR.parent)), verdict=o["verdict"], reason=d["reason"],
        accepted=accepted, ci=d["ci"], cost_ci=d["cost_ci"], fixed=d["fixed"], regressions=d["regressions"],
        base_summary=d["base_summary"], cand_summary=d["cand_summary"],
        by_model={mk: {"verdict": x["verdict"], "ci": x["ci"], "cost_ci": x["cost_ci"]} for mk, x in o["by_model"].items()},
        round=round_id)


def apply_candidate(cand_dir: Path, files) -> None:
    """Copy a candidate's changed files into harness/, snapshotting before and after."""
    snapshot()
    for rel in files:
        dest = HARNESS_DIR / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text((cand_dir / rel).read_text())
    snapshot()


def regate(round_id: str, cfg: dict, log=print) -> list[dict]:
    """Re-score a past round's attempts with the current gate, from cached rollouts only (no API calls).
    Updates their SIM records in place, keeping the original verdict as `original_verdict`."""
    rdir = RUNS_DIR / "rounds" / round_id
    outcome = json.loads((rdir / "outcome.json").read_text())
    attempts = [r for r in sim.load() if r["kind"] == "attempt" and r.get("round") == round_id]
    key = attempts[0]["model_key"]
    tasks = load_tasks("evolve")
    base_dir = rdir / "base"
    if not base_dir.exists():
        raise FileNotFoundError(f"{base_dir} is missing: copy the harness this round started from there "
                                "(e.g. from harness/.history/<snapshot>) before regating")
    if outcome.get("base_harness") and harness_hash(base_dir, key) != outcome["base_harness"]:
        raise ValueError(f"{base_dir} does not match the round's base harness {outcome['base_harness']}")
    updated = []
    for rec, out in zip(attempts, outcome["outcomes"]):
        i = rec.get("cand", out["i"])
        cdir = rdir / f"cand{i}"
        files = sorted(rec.get("files", []))
        shared = any(rel.startswith(SHARED_PREFIXES) for rel in files)
        models = cfg["models"] if (shared and cfg["optimize"]["base_edits_check_all_models"]) else [key]
        by_model = {mk: compare(tasks, base_dir, cdir, mk, cfg, None, log, cache_only=True) for mk in models}
        o = {"i": i, "by_model": by_model}
        verdict = overall_verdict(o, key)
        d = by_model[key]
        orig = rec.get("original_verdict") or rec.get("verdict") or ("accepted" if rec.get("accepted") else "rejected")
        changes = dict(verdict=verdict, reason=d["reason"], ci=d["ci"], cost_ci=d["cost_ci"], fixed=d["fixed"],
                       regressions=d["regressions"], base_summary=d["base_summary"], cand_summary=d["cand_summary"],
                       cand=i, cand_dir=str(cdir.relative_to(RUNS_DIR.parent)), original_verdict=orig,
                       regated=time.strftime("%Y-%m-%dT%H:%M:%S"))
        updated.append(sim.update(rec["id"], **changes))
        log(f"cand{i}: {orig} -> {verdict.upper()} ({d['reason']})")
    return updated


def adopt(round_id: str, cand: int, note: str, log=print) -> dict:
    """Manually adopt a candidate from a past round into harness/ and mark its SIM attempt."""
    rec = next(r for r in sim.load() if r["kind"] == "attempt" and r.get("round") == round_id
               and r.get("cand") == cand)
    cdir = RUNS_DIR.parent / rec["cand_dir"]
    apply_candidate(cdir, rec["files"])
    log(f"adopted cand{cand} from {round_id}: {', '.join(rec['files'])}")
    return sim.update(rec["id"], accepted=True, adopted=time.strftime("%Y-%m-%dT%H:%M:%S"), adopted_note=note)


def carry_over(old_key: str, new_key: str, new_model: str) -> None:
    """New model version in the same family: start from the old overlay + params, note it in SIM."""
    shutil.copy(HARNESS_DIR / "overlays" / f"{old_key}.md", HARNESS_DIR / "overlays" / f"{new_key}.md")
    params = (HARNESS_DIR / "models" / f"{old_key}.yaml").read_text()
    params = re.sub(r"^model:.*$", f"model: {new_model}", params, flags=re.M)
    (HARNESS_DIR / "models" / f"{new_key}.yaml").write_text(params)
    sim.append("note", new_key, text=f"carried over overlay, params and memory from {old_key}; "
                                      f"run a cold-start control too (paper: carry-over can trail on the strongest model)")
