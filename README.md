# cris

Per-model OpenCode Go harnesses, evolved with one shared Self-Improvement Memory (SIM), following
the CRSI loop from [arXiv 2611.18856](https://arxiv.org/abs/2611.18856).
Design doc: [Per-Model Harnesses on OpenCode Go with SIM/CRSI](https://claude.ai/artifact/QZNzjMY7aTHSapsJncuqU6).

Starting models: **GLM** (`opencode-go/glm-5.3`) and **Kimi** (`opencode-go/kimi-k3.1-pro`).

## Layout

```
harness/                 the thing being optimized (current accepted version)
  base.md                shared system-prompt core, used by every model
  overlays/<key>.md      per-model additions (HTML comments are stripped)
  models/<key>.yaml      model id, steps, temperature
  plugins/cris-params/   OpenCode V2 plugin: applies temperature (frontmatter can't)
  .history/<hash>/       snapshots of every accepted version (gitignored)
tasks/<id>/              eval tasks: task.yaml (split evolve|heldout|smoke), repo/, hidden checks/,
                         reference/ (a known-good solution; never copied into the workspace)
sim/sim.jsonl            ONE memory for all models; every record carries model_key
runs/                    rollouts, results cache, optimizer rounds (gitignored)
cris/                    python package (runner, evaluate, optimize, stats, sim, cli)
config.yaml              rollouts, concurrency, budget cap, proposer/selector commands
```

## How a rollout works

1. Copy `tasks/<id>/repo` to a fresh temp dir, `git init` and commit a seed.
2. Render the harness into `<ws>/.opencode/` as one agent per model. V2 agent files take the system
   prompt from the body, so `base.md` and the overlay are concatenated there.
3. `opencode run --agent cris-<key> --format json --auto --archived "<prompt>"` with `PWD=<ws>`.
   OpenCode resolves the project from `$PWD`, so the env var matters.
4. Copy hidden `checks/` in, then run pytest. Score 1 if all checks pass.
5. Save `events.jsonl`, `diff.patch` and `checks.txt` under `runs/rollouts/`, and append to
   `runs/results.jsonl`. Results are cached by (task, model, harness hash, rollout index).

Runs use your logged-in OpenCode account (`opencode auth list` should show OpenCode as stored).

## Commands

```sh
uv sync
uv run cris tasks                                   # list tasks
uv run cris validate                                # seed fails its checks, seed + reference passes
uv run cris eval --model glm --split evolve         # baseline
uv run cris eval --model all --tasks lru-cache --rollouts 1
uv run cris optimize --model glm --rounds 5         # CRSI rounds, one model at a time
uv run cris compare --model glm --base harness/.history/<hash> --split heldout
uv run cris report                                  # pass rate per model x harness x split
uv run cris sim                                     # read the shared memory
uv run cris render kimi /tmp/look                   # inspect a rendered agent
uv run pytest                                       # cris's own unit tests
```

## One optimize round (`cris/optimize.py`)

1. Evaluate the current harness on the evolve split.
2. The proposer (default `claude -p`, outside Go) gets the harness files, digests of failed rollouts
   (tool trace, diff, check output) and the whole shared memory. It returns root causes and K candidate edits.
3. The selector screens the candidates down to M before anything runs.
4. Each survivor is evaluated on the evolve split against the current harness. Tasks where the two
   disagree get `extra_rollouts_on_disagreement` more rollouts on both sides. The gate (`cris/gate.py`)
   then gives a verdict:
   - **accepted**: the paired-bootstrap CI on pass rate is above 0, OR no task got worse and the
     candidate is reliably cheaper (CI on the relative change in `cost_metric` below 0 and at
     least `min_cost_reduction`).
   - **promising**: not proven, but the pass rate is not lower and it fixed failures or cut cost.
     The proposer is told to build on these.
   - **rejected**: no benefit, or worse.
   Edits to `base.md` or a plugin are also run on every other model and must not lower their mean.
5. Root causes and attempts (verdict, both CIs, fixed and regressed tasks, before/after metrics) go
   to `sim/sim.jsonl`. The best accepted candidate is copied into `harness/`, with snapshots taken.

`cris regate <round>` re-scores a past round with the current gate from cached rollouts only. It
makes no API calls. `cris adopt <round> <cand>` applies a candidate by hand and marks it in SIM.

Fix-location rule: a root cause seen in one model is fixed in its overlay or params. A root cause seen
in two or more models is fixed in `base.md`.

## Budget

Go has usage caps (roughly $12 per 5 hours). `eval.max_rollouts_per_command` stops any command
before it schedules more rollouts than that cap. A round costs about
`evolve_tasks x rollouts x (1 + kept candidates)` rollouts, plus the other models when a shared file
changes. With 15 evolve tasks that is 15 x 2 x 3 = 90 rollouts (up to ~180 if a base.md edit triggers the Kimi check).

## Next steps

- Tasks: 15 evolve + 15 held-out (multi-file bug hunts, dense specs, regressions, performance and
  hang traps), plus 8 easy `smoke` tasks for checking the pipeline. Run `cris validate` after any
  task edit. Each hidden check has a 10s per-test alarm (checks/conftest.py), so a hanging solution
  fails instead of stalling the run.
- New model version: `cris.optimize.carry_over("glm", "glm54", "opencode-go/glm-5.4")`, plus a
  cold-start control run.
- Possible plugins for the optimizer to use: tool-call repair (`ctx.tool.hook("execute.after")`) and a
  completion gate.
