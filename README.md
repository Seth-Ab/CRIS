# cris

**Coding-agent harnesses that improve themselves, one per model, all learning from one shared memory.**

cris runs LLMs as coding agents through the [OpenCode](https://opencode.ai) agent runtime. The models can
come from any provider OpenCode supports: a hosted API with your own key, a subscription plan, an
OpenAI-compatible gateway or a local server. It watches where each model fails, has Claude diagnose the root cause and propose harness changes, and
measures every change on real tasks. A change is kept only if it helps. Every diagnosis and verdict goes
into a single memory file that all models share, so a lesson learned on GLM is visible when Kimi is tuned.

This applies the Self-Improvement Memory / Continual Recursive Self-Improvement (SIM/CRSI) method from
[arXiv 2611.18856](https://arxiv.org/abs/2611.18856). See also the
[original design doc](https://claude.ai/artifact/QZNzjMY7aTHSapsJncuqU6).

The first experiments use GLM and Kimi, but nothing in cris is tied to them or to one provider. A model
is one YAML file naming an OpenCode `provider/model` id (see [Models and providers](#models-and-providers)).

## Why per-model harnesses

- **A harness tuned for one model can hurt another.** In the paper, a harness evolved on one frontier model
  started *below* the plain seed harness when it ran on a different model, in every domain tested.
- **One shared core is as good as separate forks.** Per-model forks scored 75.20 and a single shared harness
  scored 75.24. Forks also multiply the maintenance and evaluation cost by the number of models. So cris
  keeps one shared `base.md` and a small overlay per model.
- **OpenCode is a fair testbed.** The method needs the same harness interface across models. OpenCode gives
  one runtime, one tool set and one task format, with only the model swapped.

## How it learns

![The cris self-improvement loop](docs/crsi-loop.svg)

Steps with a blue border (2 and 6) are the only ones that spend the evaluated models' API budget. The
proposer and selector (Claude by default) run separately and are billed separately.

1. **Harness.** For each model it is `base.md` (shared) + `overlays/<model>.md` + `models/<model>.yaml`
   (model id, steps, temperature) + plugins. It is rendered into an OpenCode agent inside each task
   workspace.
2. **Run.** The model solves the **evolve** tasks in throwaway git workspaces. Hidden pytest checks, which
   the agent never sees, score each run.
3. **Digest.** Each failed run is condensed into its tool trace, diff, check output and timeouts.
4. **Propose.** Claude reads the harness, the failure digests and the **whole shared memory**. It names
   root causes and proposes K small harness edits.
5. **Screen.** A second Claude call keeps the M edits most likely to generalize. It drops overfitting,
   broken file formats and repeats of failed ideas, all before any API budget is spent.
6. **Evaluate.** Each surviving edit runs on the same tasks as the current harness (a paired comparison).
   Tasks where the two disagree get extra runs. An edit to a shared file (`base.md`, plugins) is also
   tested on every other model.
7. **Gate.** The edit is *accepted* (it becomes the new harness), *promising* or *rejected*. Every verdict
   is written to memory with its numbers.

### What makes it recursive

- **Memory compounds.** Each round's proposer starts from every earlier diagnosis and attempt, for every
  model. It builds on promising ideas and doesn't repeat rejected ones.
- **Lessons move up.** A root cause seen in one model is fixed in that model's overlay. Once the same root
  cause shows up in a second model, the fix moves into the shared `base.md`, and it must not hurt any model.
- **New model versions start warm.** When GLM-5.4 ships, it inherits GLM-5.3's overlay and memory
  (`cris.optimize.carry_over`). A cold-start run serves as a control, because the paper found carry-over
  can trail a fresh start on the strongest models.
- **Overfitting guard.** The loop never optimizes against the **held-out** tasks. They are only used to
  check that an accepted harness beats the seed on work it has never seen.
- **Routing for free.** With several models on the same tasks, the results also show which model is best
  at which kind of task.

## What counts as better: the gate

The gate is in `cris/gate.py`, and its thresholds are in `config.yaml` under `optimize`.

| Verdict | Rule | What happens |
|---|---|---|
| **accepted** | Pass rate is reliably higher (paired-bootstrap 95% CI over tasks, lower bound > 0), **or** no task got worse and the edit is reliably cheaper (≥ 15% fewer output + reasoning tokens, CI below 0) | Copied into `harness/`, with snapshots taken before and after |
| **promising** | Not proven, but pass rate is not lower and the edit made a *solid* fix or cut cost ≥ 15% | Recorded. The proposer is told to refine it rather than drop the idea |
| **rejected** | No benefit, or worse | Recorded. The proposer won't repeat it without a new argument |

Why three verdicts: a strict accept/reject gate can't see a real fix when the baseline is already strong,
and would teach the memory to avoid ideas that might work.

**Guarding against noise.** Rerunning an *unchanged* harness flipped two tasks and moved tokens by +16%,
and the first version of the gate called that "promising" (see results below). So:

- A task counts as **fixed** only if the candidate passed all of at least 3 runs and the baseline passed
  at most half of at least 3 (`min_fix_rollouts`). Tasks where the two sides disagree get 2 extra runs
  each, so this is reachable.
- Tasks known to flip on their own (`flaky_tasks`, currently dijkstra-ties) never count as fixed or
  regressed. They still count in the pass-rate CI.
- A cost win needs at least a 15% cut (`min_cost_reduction`).
- `cris regate` compares each candidate with the baseline the round started from (saved in the round's
  `base/` folder), using only the runs both sides have.

## Results so far

**GLM round 1** (2026-11-27, GLM-5.3, 15 evolve tasks × 2 runs):

| Harness | Passed | Mean steps | Median time | Output tokens / run |
|---|---|---|---|---|
| Seed | 27/30 | 12.6 | 232 s | 22.9k |
| **Write-first overlay (adopted)** | **30/30** | **9.1** | **136 s** | **18.5k** |
| Write-first + temperature 0.6 | 30/30 | 8.7 | 134 s | 19.9k |

- **Root cause found:** GLM spends its time budget deliberating and stress-testing instead of writing the
  deliverable. In every failure the target file was untouched when it hit the 600 s timeout. It also read
  its own harness config and tried web searches.
- **The fix:** a GLM overlay that treats the docstrings as the full spec, writes a complete implementation
  in the first few tool calls, verifies once and briefly, and then stops. See `harness/overlays/glm.md`.
- **The verdict:** *promising*, not *accepted*. With 13 of 15 tasks already passing, only 2 tasks could
  move. The token saving (−19%) had a CI of [−37%, +3%]. The overlay was adopted by hand and recorded as
  such in memory.

**Held-out check** (2026-11-30, 15 held-out tasks the optimizer never saw × 2 runs):

| Harness | Passed | Mean steps | Output tokens / run |
|---|---|---|---|
| Seed | 28/30 | 10.8 | 26.5k |
| **Write-first overlay** | **29/30** | **9.7** | **18.8k** |

The gate says **accepted**: no task got worse, and tokens fell 28% (CI −42% to −10%). Only one task
(glob-match) flipped, so this is an efficiency result, not an accuracy one.

**Noise floor** (2026-11-30): the *unchanged* seed harness, run twice more on the evolve tasks.

| Seed harness | Passed | Mean steps | Output tokens / run |
|---|---|---|---|
| First 2 runs | 27/30 | 13.0 | 23.8k |
| Next 2 runs (nothing changed) | 29/29 | 13.6 | 27.3k (+16%, CI −4% to +46%) |

With nothing changed, dijkstra-ties went 0/2 → 2/2 and lcs-diff 1/2 → 2/2. Those are the same two tasks
round 1 credited to the write-first overlay.

**What we know now:**

- **Round 1's pass-rate gain (27/30 → 30/30) was chance.** dijkstra-ties is a flaky task.
- **The efficiency gain is real.** Steps and tokens fell on evolve and on held-out, against a noise floor
  that moved them the other way. The adopted overlay does the same work with about a quarter fewer
  tokens.
- **The gate was too easy to impress.** It has been tightened (see the gate section above), and the
  results are recorded in the shared memory, with dijkstra-ties and lcs-diff marked as flaky.
- **The tasks are too easy to show accuracy gains.** GLM passes 90–100% of them either way. Harder tasks
  come before the next optimize round, and before Kimi's first round, in which the proposer will see
  GLM's history.

## Tasks

`tasks/<id>/` holds `task.yaml` (prompt and split), `repo/` (what the agent sees), `checks/` (hidden
pytest, copied in only after the agent finishes) and `reference/` (a known-good solution that is never
copied into the workspace).

| Split | Count | Purpose |
|---|---|---|
| `evolve` | 15 | The loop optimizes against these |
| `heldout` | 15 | Only for checking generalization |
| `smoke` | 8 | Easy tasks for checking the pipeline |

The tasks are multi-file bug hunts (one with a misleading bug report), dense specs (INI parser, JSON
Pointer, semver ranges, a JSON-schema subset) and regression requirements. Some have traps: a binary
search that hangs, O(log n) limits, laziness on infinite iterators, and float rounding.
`cris validate` checks that each seed fails its checks and that seed + reference passes. Every check has
a 10 s per-test alarm, so a hanging solution fails instead of stalling the run.

## Repository layout

```
harness/                 what is being optimized (current accepted version)
  base.md                shared system-prompt core
  overlays/<model>.md    per-model additions (HTML comments are stripped)
  models/<model>.yaml    model id, steps, temperature
  plugins/cris-params/   OpenCode V2 plugin that applies temperature (agent frontmatter can't)
  .history/<hash>/       snapshot of every accepted version (local, gitignored)
tasks/                   evolve / heldout / smoke tasks
sim/sim.jsonl            the shared memory: root causes, attempts and verdicts, tagged by model
docs/crsi-loop.svg       the diagram above
cris/                    runner, evaluate, gate, optimize, stats, sim, validate, cli
runs/                    rollouts, results cache, round logs (local, gitignored)
config.yaml              models, rollouts, concurrency, budget cap, gate thresholds, proposer/selector
```

## How a single run works

1. Copy `tasks/<id>/repo` into a fresh temp dir, then `git init` it and commit a seed.
2. Render the harness into `<ws>/.opencode/` as agent `cris-<model>`.
3. Run `opencode run --agent cris-<model> --format json --auto --archived "<prompt>"` with `PWD=<ws>`.
   OpenCode resolves the project from `$PWD`, not from the process's working directory.
4. Copy the hidden checks in and run pytest. The score is 1 only if every check passes.
5. Save `events.jsonl`, `diff.patch` and `checks.txt` under `runs/rollouts/`, and append the record to
   `runs/results.jsonl`. Results are cached by (task, model, harness hash, run index), so an unchanged
   harness is never re-run.

Runs use whatever credentials OpenCode has for the model's provider (`opencode auth list`).

## Models and providers

A model is a file in `harness/models/<key>.yaml`, plus its key in `config.yaml` under `models`:

```yaml
model: <provider>/<model-id>   # any id `opencode models` lists
steps: 40                      # max agent steps per run
temperature: null              # null = provider default; set by the cris-params plugin
```

- **Credentials:** run `opencode auth login` for the provider, or set the provider's API-key environment
  variable (for example `ANTHROPIC_API_KEY` or `OPENROUTER_API_KEY`). A local or self-hosted
  OpenAI-compatible server is configured in OpenCode as a custom provider.
- **Adding a model:** create the YAML file, add its key to `config.yaml`, and create an empty
  `harness/overlays/<key>.md`. Its first optimize round sees everything already in the shared memory.
- **Mixing providers is fine.** Results, harness hashes and memory records are keyed by the cris model
  key, not by the provider.
- **The proposer and selector** are configured separately (`optimize.proposer` / `optimize.selector`
  in `config.yaml`). The default is the `claude` CLI, but any command that reads a prompt and prints a
  reply works.

## Commands

```sh
uv sync
uv run cris tasks                                    # list tasks
uv run cris validate                                 # check the task set itself
uv run cris eval --model glm --split evolve          # score the current harness
uv run cris optimize --model glm --rounds 1          # one improvement round
uv run cris compare --model glm --base harness/.history/<hash> --split heldout
uv run cris report                                   # pass rate per model x harness x split
uv run cris sim                                      # read the shared memory
uv run cris regate <round>                           # re-score a past round from cache (no API calls)
uv run cris adopt <round> <cand>                     # apply a candidate by hand
uv run python scripts/heldout_noise.py               # held-out check + noise floor for GLM (90 runs)
uv run cris render kimi /tmp/look                    # inspect a rendered agent
uv run pytest                                        # cris's own unit tests
```

## Budget and safety

- **Every provider limits you somehow:** per-token billing, rate limits, or a subscription usage cap.
  `eval.max_rollouts_per_command` stops any command before it schedules more runs than its cap, and
  `eval.concurrency` keeps parallel runs under rate limits.
- **What a round costs:** about `evolve tasks × runs × (1 + kept candidates)`. That is 15 × 2 × 3 = 90 runs,
  plus a few extra runs where results disagree, plus the other models when a shared file changes.
- **The optimizer never spends the evaluated models' budget.** The proposer and selector run through
  their own command (by default `claude -p` with tools disabled), so they only reason over the prompt.
- **Token counts come from the runtime's events,** so the cost-based gate works the same whether a
  provider bills per token or not.

## Roadmap

1. ~~Held-out check of the adopted GLM overlay~~ and noise floor: done 2026-11-30 (see results).
2. Harder evolve tasks: a baseline around 50–70% gives the gate room to see improvements.
3. Kimi round 1. If Kimi shows the same root cause, the write-first rule moves into `base.md`.
4. More models (MiniMax, Qwen, DeepSeek) and carry-over when new versions ship.
5. Plugins the optimizer can use: tool-call repair (`ctx.tool.hook("execute.after")`) and a completion gate.
6. Track selector accuracy in memory (the predicted keep/drop vs the measured verdict).
