# Final-round retrospective and repository reset

User-authorized September 30, 2026. New project chat, **GPT-6.1 Sol / xhigh**,
as explicitly selected after clarifying that GPT-6.1 Astra is not available.
Start immediately. The user refined the request to **one to two hours exclusively for raw review,
literature research, challenge interpretation and concept visualization**. Use a
**two-hour review window**, measured from the new chat's actual start. Use a thread
heartbeat to continue substantial work across turns. Save checkpoints with
elapsed time and outstanding questions; do not manufacture findings or pad time.

## Objective and completion check

Before new final-round experiments, rebuild our understanding from the actual
challenge, executed code and raw measurements. Explain our Round 2 evolution
and all subsequent development through the completed September 30 repeats.
Produce a candid retrospective, verified implementation assessment, justified
cleanup findings and a small set of evidence-grounded next decisions. This new
chat is the continuing workspace; the user does not want to return to the parent.
The success check is that every consequential conclusion has a raw/code/official
source pointer and an explicit scope, and our next experiment choices could
change if the data contradict the inherited story. A plan alone is not completion.

Apply these exact skills:

- `/Users/sebastianboehler/.codex/skills/self-improvement/SKILL.md`
- `/Users/sebastianboehler/.codex/skills/.system/review-agent/SKILL.md`

The implementation review phase follows review-agent's read-only rule: inspect
the actual target, report reproducible actionable findings and residual gaps,
and do not edit or delegate while performing that review. During the first two hours, write analysis/report/visual artifacts but do not
change existing implementation, delete files or apply cleanup. Subsequent local
cleanup/fixes belong in this same chat as a separate phase, after the review.
Keep scientific uncertainty separate from confirmed software defects; explicitly
label pre-existing defects versus regressions introduced by the reviewed diff.

## Authority and current facts to verify

Work locally in `/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026`.
The checkout has extensive tracked/untracked work from multiple chats. Read
`AGENTS.md`; inventory and preserve the starting state before surgical edits.
Do not commit, push, discard another chat's changes, or perform broad resets.
Preserve raw, submitted artifacts, `.weco/`, completed source bundles, historical
gate verdicts and anything referenced by an active frozen manifest.

This phase authorizes local raw-data analysis, source/contract review, primary
literature research, meaningful read-only/local verification and cleanup analysis during the review.
It authorizes **no new Objective experiments, training, GPU/cloud resource
inspection or action, cancellation, retry, remote cleanup or submission upload**.
Proposed experiments and H100 qualification remain proposals needing later
resource authorization. Do not recreate the closed Round 3 monitors.

N is submission **366**, exact ZIP SHA-256:
`3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96`.
S is the previous-submission comparator, **213**; R is the experimental refinement
challenger. The adapted S comparator is not byte-identical to historical 213.
Portal acceptance has a retained receipt; the last recorded status was Submitting,
not an observed Round 3 score. Do not infer official execution from local success.

All four repeat jobs 2928373–2928376 completed 0:0 and retention is closed.
No live cloud polling is needed. Latest comparison is in the repeat final report;
its source is `4f9cb34cdaa036a717e2e96bf37accbe3f8acdac8e3a702348138d21b9a5dd38`.
N wins the five observed N/R pairs across three unique topologies. This is an
observation to reconstruct, not a required conclusion for the new review.
Initial-seed three-case mean N/R: -0.0374963753 / 0.1598434760.
Repeat-only F1/F3 mean: 0.0148093672 / 0.0657679601.
Within-topology averaged F1/F2/F3 mean: 0.0396932200 / 0.1557772220.
F1's repeat margin is much smaller; R improved nine seconds before its deadline.
Keep analyses separate; no S repeat/F3-S imputation. H100 transfer is unverified.

Round 3's deadline has passed. The official final deadline is October 15 AoE,
equivalent to October 16, 13:59 Berlin. Reverify upstream timeline and rules:
https://github.com/artificial-scientist-lab/Learn2Design-2026#timeline
The objective is mean best physically feasible logged loss under each topology's
four-hour budget; public rounds and final evaluation use different hidden cases.

## Evidence entry points, not a script for your conclusions

First read `STATUS.md`, `docs/submission.md`, `docs/scoring.md`,
`submissions/current/manifest.json`, `docs/agents/research-approach.md` and
`research_artifact/catalog/README.md`. The living paper is
`technical_report/main.tex`. Existing interpretations are hypotheses to check.

Use `research_artifact/catalog/experiments.json` and `current_campaigns.json`
to inventory all relevant runs and find their raw/source receipts. Local ignored
`run_data/` and `.weco/` contain essential evidence; `rg --files` needs appropriate
ignored-file options within specific roots. Do not mistake an empty default
search for missing data. Record missing records and sampling limits explicitly.

Useful starting pointers:

- `docs/research/2026-09-09-all-experiment-retrospective.md` and its linked
  experiment-group reviews: early progression and old hypotheses.
- `docs/research/2026-09-20-round2-results-review.md`:
  official Round 2 snapshot `run_data/official_round2/53c672eca12d/`, all
  600 participant runs and 3,600 published checkpoints. Published checkpoints
  are not full raw optimizer trajectories or competitors' submitted source.
- `docs/research/2026-09-19-thread-retrospective.md` and
  `2026-09-22-six-perspective-research-review.md`: intervening reasoning;
  trace claims back to sources instead of treating recommendations as facts.
- `docs/research/2026-09-27-astra-retrospective.md`,
  `2026-09-27-sunday-final-review.md`, `2026-09-28-night-refine-final-results.md`,
  `2026-09-28-night-mechanism-profile.md`: later complete curves/mechanisms.
- `docs/research/2026-09-28-self-imposed-constraints-audit.md`,
  `2026-09-28-method-evidence-review.md`, `2026-09-30-clean-final-review.md`:
  examples of inherited filters, wrapper assumptions and unresolved claims.
- `docs/research/2026-09-29-deadline-final-results.md`,
  `2026-09-30-round3-final-results.md`,
  `2026-09-30-round3-repeat-final-results.md`: separate selected/fresh/repeat
  panels, exact executed packages and immutable raw validation closures.
- `docs/research/2026-09-19-literature-review.md` and
  `2026-09-22-review-sequential-decisions.md`: prior literature hypotheses.
  Reopen primary papers/code for claims; do not recycle abstracts or citations.

## Questions the work must resolve

1. Reconstruct the actual challenge and legal design freedom: loss/feasibility,
   public context/donors, gradients/Hessians, lifecycle, hardware and time costs.
   Distinguish official/API constraints, resource authorization, historical
   preregistration, method choices and diagnostics. Revisit inherited gates
   and verification habits; preserve evidence integrity without forcing every
   legal method through S's wrapper. The official mean has no universal win-count
   or worst-harm veto. Numerical reconstruction tolerance is not hash tolerance.
2. Build a raw evidence inventory before judging families. Compare complete
   endpoints, prefix reversals, first-feasible timing, feasibility rates,
   initialization quality, late gains, per-chain progress when available,
   proposal/refinement costs, compilation and abandoned/restarted state.
   Keep topology/base, optimizer seed, source, horizon, selection history and
   runtime distinct. Do not pool incomparable cohorts or conceal failed/missing
   cases. Do not silently tune/select on the same cases used for confirmation.
3. Explain breakthroughs, corrections and dead ends: what changed, what
   measurement or user correction forced it, why the earlier view was wrong,
   what bias/wrapper/process caused the misconception, and whether we repeatedly
   returned to it. Include learning failures and compute spent without improvement.
   Avoid a celebratory chronology or a claim that every unsuccessful experiment
   was valuable. Separate observed pattern, plausible mechanism and causal proof.
4. Determine bottlenecks supported by data, with rival explanations. Inspect
   initialization, basin coverage, continuation depth, moments/ages/RNG,
   physical feasibility and saturated mappings, timestep/precision effects,
   throughput and scheduling. More evaluations, more diversity and local gains
   do not automatically imply a better complete endpoint. A best-point archive
   is not complete optimizer-state continuation. Look for contrary cases.
5. Evaluate meta-learning/data potential: public optimized endpoints versus
   trajectories, duplicates/selection bias, transferable representations,
   initialization, learned updates, surrogates and allocation/continuation values.
   Identify what labels exist and what counterfactual labels are absent; avoid
   claiming observed logs reveal unchosen branches. Assess complete charged
   policy cost and held-out validation, not training/inference slogans.
6. Situate conclusions in relevant primary literature after raw analysis.
   Explain which assumptions transfer and which fail for signed feasible loss,
   finite deadlines, evolving optimizer states and heterogeneous topologies.
   Revisit plausible alternatives beyond our current architecture. Rank a small
   set of verification questions by decision value; do not launch them.
7. Identify confirmed clutter and stale active guidance. Map dependencies first;
   propose removing disposable duplicates/dead files when demonstrably unused, archive
   valuable historical narrative with indexed links, and preserve immutable raw.
   Reduce context poisoning by separating current instructions from historical
   verdicts. Keep new modules/docs focused, roughly below 300 lines. Do not
   add a large generic framework, speculative configuration or new universal gate.

## Deliverables and continuity

Keep an evidence-linked retrospective index with small supporting sections,
machine-readable analysis/plots as useful, and a concise decision brief answering
what we optimize, what works, what remains uncertain and what should be tested.
Include a misconception/correction table, raw coverage and comparability ledger,
actionable implementation findings, literature transfer limits and concrete cleanup candidates with reasons. Create concept visualizations explaining
the physical/search problem, policy state and time allocation; distinguish
measured plots from conceptual diagrams. Use interactive visuals when helpful. Save useful analysis scripts, rather than prose alone.

During the initial review, save reports and deduplicated local learning notes.
Prepare evidence-supported research-guide/STATUS/catalog updates for the later
cleanup phase in this same chat. Do not
inflate the always-loaded instruction surface with the entire retrospective.
Review any later cleanup diff read-only again. Run narrow meaningful checks and the
repo-required audit for implementation changes; distinguish passing tests from official-container
or H100 qualification. If system git/make is blocked by the Xcode license, the
bundled GitHub Desktop git and direct `.venv/bin/python` Makefile commands work.

The parent chat will install a scoped heartbeat for this new chat. Reuse it;
do not create duplicates. Keep a `.journal/` checkpoint with start/deadline,
elapsed time, completed evidence and next questions. Stay quiet while progress
is routine; notify meaningful findings, completion or required input. At the
review-window end, report achieved scope and remaining gaps honestly; do not
launch experiments automatically. Delete the heartbeat when work is complete,
or when the two-hour review window ends and the scoped retrospective is delivered.

## Created chat and continuity monitor

Chat: `01a0f284-1c80-7780-ba7a-5e0d10f8f4eb` on local host.
Heartbeat: `final-round-retrospective-review`, every 15 minutes, targeting that
chat directly. Creation and active work were confirmed September 30 at
15:32 Berlin. The new chat owns its measured start/deadline and should delete
this exact heartbeat after delivering the scoped two-hour review.
