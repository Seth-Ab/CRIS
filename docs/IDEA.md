**I’d keep CRIS narrow as an experiment and make it more ambitious in the question it asks.** Right now it asks, *“Can we find a better harness for GLM?”* Your own results suggest a more interesting question: **“Can an agent discover when its own best advice becomes bad advice?”**

I also think there’s a standalone application here that would make a great demo, even for someone who has never heard of an agent harness: **playable patch notes for games.**

## The opportunity hiding in your first CRIS result

Your shared memory records a striking failure. On `dijkstra-ties`, GLM spent its budget running increasingly elaborate checks in a scratch directory while the actual deliverable sat untouched. Your write-first overlay got GLM to edit early, verify briefly, and stop. The README reports **27/30 → 30/30** on the evolve runs. The gate called it *promising*, you adopted it manually, and the held-out check was still pending in the revision I read. That distinction matters because the overlay bundles several ideas, and two tasks accounted for the improvement. [CRIS at the revision I read](https://github.com/Seth-Ab/CRIS/tree/ab4658ed52629d8021a4363ea3c8f255b31d23be)

Now imagine giving that same agent a bug report that confidently blames the wrong module. **Writing early and verifying briefly might be exactly how it fails.** You already have multi-file tasks and a misleading bug report in the suite. That gives you a way to investigate the boundary of your first lesson using the project you have today. [CRIS task suite](https://github.com/Seth-Ab/CRIS/tree/ab4658ed52629d8021a4363ea3c8f255b31d23be/tasks)

That’s the part of the paper I’d build on. The memory belongs to the process that *improves* the agent. It keeps the reason for a change, the prediction, and the observed outcome so a later optimizer can reconsider it. In one case, an inherited completion check verified that commands had run, but the new task also required distinguishing a feasible solution from an optimal one. The old reasoning helped the optimizer figure out what to change. Across ten paired coding runs, carrying the improvement history produced a mean **2.36-point advantage** over carrying the harness alone. The authors tested compatible interfaces, and coding was the only domain with independent repetitions. [arxiv.org](https://arxiv.org/html/2611.18856v1?utm_source=chatgpt.com)

## 1. The CRIS expansion I’d actually build: make it challenge its own lessons

Whenever CRIS adopts a rule, let it propose **two tasks that look similar but should favor opposite behaviors**. For write-first, I’d start with this pair:

| Task | What CRIS should predict before running it |
|---|---|
| Implement a graph function in a named file with a complete docstring and an empty stub. | Editing early should improve completion under a time limit. |
| Fix the same user-visible graph behavior, but the named function is correct and a caller violates its contract. | Tracing the caller before editing should prevent a plausible fix in the wrong place. |

Run the seed, the current overlay, and a conditional version on both. Keep independently authored cases out of the optimizer’s view. If the predicted reversal shows up on fresh cases, CRIS has learned something more valuable than “GLM likes to write first.” It has learned **which observable feature should change the workflow**: whether the location and contract of the required change are already established. If the reversal never appears, that’s evidence that the simpler rule travels farther than you thought.

**The demo I’d want:** click a rule in `base.md` and see the task that motivated it, the strongest known counterexample, and which models reproduced either result. Imagine seeing that evidence *before* promoting a GLM rule into the shared harness. I’d build this before adding a third model.

## 2. My favorite standalone idea: playable patch notes

Imagine a small competitive game. Players complain that the fastest opening wins too often. A designer reduces the opening resource bonus. Early rushes decline, but now defensive players can stall indefinitely. Three patches later, someone proposes increasing the resource bonus again.

Your tool lets the designer **play the match that motivated the original change**, then replay the same opening under the proposed rules. It also retrieves the defensive matchup that got worse last time. The designer can take over at turn five and try to prove the tool wrong.

That changes what a patch note can be. “Reduced starting resources from five to four” becomes **an experiment you can enter and play**. The improvement memory stores the designer’s intent, the expected effect, representative matches, surprising side effects, and the game version where each observation held. When a new card or map arrives, the system can pick the old matchups most worth rerunning.

Simulation-based multiplayer balancing already has research behind it, including work that optimizes a game toward a designer’s desired matchups. The angle I’d explore is **preserving the history of balance decisions across versions and making the evidence playable**. That gives both designers and players a reason to interact with the result. [IEEE Xplore](https://ieeexplore.ieee.org/document/9231762/?utm_source=chatgpt.com)

**A first prototype is surprisingly small.** Build a deterministic drafting game with a dozen cards and three bot strategies. Give it two balance patches. Show one opening side by side under both versions, with a **“take over this turn”** button. Then introduce a thirteenth card and see whether the system can predict which old balance problem deserves a rematch. That last step is where the paper’s idea earns its place.

## 3. Three other directions I’d take seriously

| Idea | What someone could actually do with it |
|---|---|
| **A forecasting notebook that revisits discarded ideas** | An economist drops a seasonal adjustment because it worsens forecasts. Two years later, the notebook detects that the conditions behind that decision have changed and proposes a dated, out-of-sample rematch. With your econometrics background, you could make the central question unusually rigorous: *Can the history of failed forecasting decisions improve the choice of what to test next?* |
| **A rehearsal room for multi-agent teams** | Feed it a real ticket that two coding agents previously mishandled. Replay it under three arrangements: split by file, split by interface, or one implements while one reviews. Preserve where coordination broke down and what the handoff cost. On the next ticket, it can recommend whether a second agent is worth involving at all. This fits your Claude/Codex workflow and gives your Mac mini a concrete job running the replays. |
| **An interview that learns which question was worth asking** | In your activity-discovery project, two children might both tap “I like building things,” while one likes inventing and the other likes following a precise design. Compare two follow-up questions and record which one actually changes the recommendation in a way the child later endorses. The improvement history belongs to the interview designer and can carry forward when the activity catalog changes. |

**My pick for you:** build the counterexample experiment inside CRIS first. You already have the failure trace, a provisional intervention, and a reason to suspect its limits. If you want a fresh project with a memorable public demo, I’d pick playable patch notes. The moment someone takes over an old match and finds a strategy that overturns the system’s explanation, they understand why keeping a history of experiments matters.
