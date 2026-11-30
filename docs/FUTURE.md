# FUTURE

Where cris stands, what would prove it works, and where a SIM/CRSI loop could be genuinely useful.

## Is it working so far?

**Honestly: not proven yet. We have one confirmed efficiency win, no accuracy win, and no evidence of
*recursive* improvement.**

> **Update 2026-11-30.** The held-out check and the noise floor (experiments 1 and 2) are done. The
> adopted overlay generalizes as an efficiency gain: on held-out tasks it passed 29/30 vs 28/30 with
> 28% fewer tokens (CI −42% to −10%), and the gate accepted it. But the noise floor showed that an
> unchanged harness also "fixes" dijkstra-ties and lcs-diff, so round 1's pass-rate gain was chance.
> The gate has been tightened. The table below is updated.

What round 1 and the follow-up checks show (GLM-5.3, 15 evolve + 15 held-out tasks × 2 runs):

| Claim | Evidence | Strength |
|---|---|---|
| The pipeline works end to end | 92 runs, 38 validated tasks, gate, memory, re-scoring | **Solid** |
| The diagnosis was right | GLM's failures all came from deliberating instead of writing; the trace evidence is unambiguous | **Solid**, but a human reading one trace would have found it |
| The fix improves pass rate | 27/30 → 30/30 on evolve, but an *unchanged* harness went 27/30 → 29/29 on the same tasks, flipping the same two (dijkstra-ties, lcs-diff). Held-out: 28/30 → 29/30 | **None**: within the noise floor |
| The fix makes GLM more efficient | Evolve: steps 12.6 → 9.1, tokens −19%. Held-out: steps 10.8 → 9.7, tokens −28% (CI −42% to −10%). The noise floor moved steps +5% and tokens +16% | **Solid**: it holds on unseen tasks and runs against the direction of noise |
| It generalizes | Held-out gate verdict: accepted (no task worse, reliably cheaper) | **Solid for efficiency** |
| Memory makes later rounds better | Only one round on one model | **Untested**: this is the core thesis |

Three caveats matter more than the numbers:

1. **Ceiling effect.** GLM already passed 90% of the evolve tasks. The loop can't show much when there is
   little to fix. The tasks are also synthetic single-module puzzles, not the work you'd actually hand an agent.
2. **Part of the fix repairs our own setup.** "Don't read `.opencode/`" fixes a distraction the harness
   rendering created. That's useful, but it isn't a model insight.
3. **The lesson is generic.** "Write first, verify briefly, stop" is good advice for most agents. That's
   evidence the loop finds *real* problems. It's not yet evidence it finds problems a person wouldn't find
   in five minutes.

So far the loop has automated trace-reading and A/B testing, which is useful. It has not shown that it
discovers non-obvious, model-specific behaviour, or that its memory compounds.

## What would prove it (and what would kill it)

Run these in order. Each has a clear bar.

| # | Experiment | Cost | Success bar | If it fails |
|---|---|---|---|---|
| 1 | ✅ Held-out check of the adopted GLM overlay | 60 runs | Not lower than the seed on held-out; ideally fewer steps | **Passed**: 29/30 vs 28/30, −28% tokens |
| 2 | ✅ Noise floor: rerun the seed harness on evolve | 30 runs | Tells us how many tasks flip on pure noise | **Done**: 2 tasks flip and tokens swing ±20–40% by chance; gate tightened |
| 3 | Harder, realistic task set (see application 1) | Authoring time | Seed baseline of 40–70% on both models | Stay on synthetic tasks and expect small gains |
| 4 | Kimi round 1, with GLM's memory visible | ~90 runs | The proposer reuses or refines a GLM lesson, or finds a Kimi-specific one GLM didn't have | If Kimi's fixes are generic too, per-model tuning adds little |
| 5 | Human control: a person spends 30 minutes writing an overlay from the same traces | ~60 runs | The loop's harness matches or beats the human one on held-out | If a human wins easily, the loop is a measurement tool, not an optimizer |
| 6 | Three rounds on one model | ~270 runs | Each round's accepted change adds on held-out, and later rounds cite earlier memory | Flat after round 1 means no recursion: the memory isn't compounding |

**Kill criteria:** if experiments 4–6 show no gain beyond the noise floor, stop optimizing harnesses. Keep
the evaluation and memory machinery for the measurement-shaped uses below (2, 3, 5), which don't depend on
the optimizer being clever.

## Where a SIM/CRSI loop is genuinely useful

The loop pays off when four things are true at once:

- **A cheap, automatic, trustworthy grader**, like hidden tests. Without one, every verdict is a guess.
- **Volume:** the same kind of work runs many times, so a 5% gain compounds.
- **A population:** several models, versions, repos or teams, so a lesson learned once transfers.
- **Drift:** models and codebases change, so tuning by hand goes stale.

Applications are ranked by how useful they'd be, weighted by how soon we could do them.

### 1. A harness tuned to *your* repository (highest value)

**What:** mine the repo's own history for tasks. Each fix-commit that adds or changes tests becomes a task:
the parent commit is the starting repo, the commit message or linked issue is the prompt, and the commit's
tests are the hidden checks. Then evolve the `AGENTS.md`/OpenCode harness per model against that set.

**Why it's useful:** it fixes the biggest weakness above, since these tasks *are* your real work, at real
difficulty. The memory turns into a living, evidence-backed list of "how agents should work in this repo".

**Effort:** moderate. Commit mining, environment setup and flaky-test filtering are the hard parts. It
reuses the runner, gate and memory as they are.

### 2. Cost routing: the cheapest model that passes

**What:** the results already hold, for each model, pass rate, tokens and time per task type. Add a router
that sends each new task to the cheapest model whose harness reliably passes that type of task, and
escalates only on failure.

**Why it's useful:** it saves money and API budget from day one, even if harness optimization turns out modest.
The data is a side effect of runs we already do.

**Effort:** low to start: tag tasks by type, then query `runs/results.jsonl`.

### 3. Model-upgrade CI

**What:** when a provider ships a new model version (GLM-5.4, Kimi-K3.2), cris automatically runs:

- the seed harness,
- the carried-over harness (`carry_over`),
- one optimize round.

It reports regressions and the adapted overlay before you switch models.

**Why it's useful:** upgrades currently mean finding regressions in production. The paper's carry-over
result (it helps mid-tier models, slightly hurts the strongest) is exactly what this would measure on your
workload.

**Effort:** low. It's a scheduled job over existing commands.

### 4. Adversarial task generation, pointing the loop at the eval

**What:** run the loop the other way. The memory lists known root causes ("deliberates instead of writing",
"stops before running tests"). Have Claude write *new* tasks that target those weaknesses, keep the ones
that separate models or harness versions, and validate them with reference solutions (`cris validate`).

**Why it's useful:** it keeps the eval from saturating, which is the ceiling problem we just hit. A
generator of discriminating tasks is valuable on its own, for choosing models and for regression suites.

**Effort:** moderate. The task format and validation already exist.

### 5. A public "model quirks" knowledge base

**What:** publish the shared memory as a dataset. Each entry has the model, the root cause, the evidence
(trace excerpts) and the measured fix with its CI. For example: "GLM-5.3 over-deliberates on spec-heavy
tasks; a write-first overlay cut steps 28%."

**Why it's useful:** anyone running open models in coding agents hits these quirks. Evidence-backed,
reproducible entries are rare, and cris produces them as a by-product.

**Effort:** low, once there are enough entries across several models.

### 6. Fixes that prompts can't express: plugin evolution

**What:** let the optimizer write OpenCode plugins, which the V2 hooks allow. Examples:

- tool-call repair for a model that emits malformed edits,
- a completion gate that refuses to finish while the tests are red,
- per-model context trimming.

**Why it's useful:** some failures are mechanical, and no amount of prompting fixes them reliably. Code
fixes are also easier to verify and reuse across models.

**Effort:** moderate. Generated TypeScript needs sandboxing and a type-check before it runs. The selector
must check it against the real plugin API, which it got wrong in round 1.

### 7. Other agent domains with a real grader

The same loop works anywhere a program can check the output:

- **SQL and analytics agents:** check against known query results.
- **Infrastructure-as-code agents:** `terraform validate` / `plan` diffs against expected.
- **Document-to-schema extraction:** check against a labelled set.
- **Spreadsheet or formula agents:** check computed values.
- **Data-cleaning scripts:** property checks on the output.

**Why it's useful:** these are high-volume, repetitive jobs where cheap open models are attractive and a
per-model harness can close the gap.

**Effort:** a new task pack and grader per domain. The core is unchanged.

### 8. Improving the improver (meta-level)

**What:** use the memory to grade the optimizer itself:

- How often does each proposer prompt style produce accepted changes?
- Does the selector's keep/drop agree with measured verdicts?

Then evolve the proposer and selector prompts with the same gate.

**Why it's useful:** this is where "recursive" stops being a label. It's only worth doing once 1, 4 and 6
generate enough rounds to measure.

**Effort:** low code, but it needs many rounds of data.

## Recommended path

1. ~~**Now (cheap, decisive):** experiments 1 and 2, the held-out check and the noise floor.~~ Done:
   round 1 was real for efficiency and chance for accuracy.
2. **Next:** build application 1, real-repo tasks. That fixes the ceiling and relevance problems at once.
   Then run experiment 4 (Kimi) on those tasks.
3. **In parallel, low effort:** applications 2 (routing) and 3 (upgrade CI). They are valuable even if
   harness optimization stays modest.
4. **Decide after experiment 6:** if memory compounds across rounds, invest in 4, 6 and 8. If it doesn't,
   cris becomes a measurement and routing system, and that is still useful.
