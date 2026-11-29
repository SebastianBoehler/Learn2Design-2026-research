# HX5 protocol: a tree search over global40's racing module with null-calibrated two-stage acceptance (November 29, 2026)

Pre-registration, committed before the null batches are scored (the infrastructure smoke is not scored). Code `lab/hx5/`
(`hx5_frame.py`, `hx5_runner.py`, `hx5_brief.py`, `hx5_tree.py`, `hx5_score.py`, `hx5_cases.py`, `hx5_cluster.py`,
`hx5_orchestrate.py`, `search.py`, `train_data.py`, `galvani/`); tests `lab/tests/test_hx5.py`; raw data, tree, journal and ledgers
`.journal/day-review-20261011/fused2/data/hx5-20261129/`.

## Owner decisions (November 29)

- HX5 approved: "for our harness ... I would also want to iterate, improve and queue runs again". Model calls capped at
  **30 USD**; no GPU cap, A100-hours logged. Galvani preferred (`gehler`, `a100-galvani`, QOS normal), at most 36 of our
  Galvani jobs across all campaigns (HX5 takes at most 32 and fewer when other campaigns' jobs are queued). Leonardo
  only `aifac_p02_1675` (not used unless stated as a deviation). Paired contrasts on one cluster.
- Design brief: base = global40 (GS1's best) with lib-v5; HX4's v3 family-choice brief; two-stage scoring that cannot
  select noise; fresh set 4 untouched until the end; about 20 rounds; stop after 8 consecutive rounds without a
  confirmed incumbent.
- Owner update (same day, before anything ran): (1) learned generative models are in the solution space: a method may
  train a model offline on lib-v5 and post-November endpoints (no Round 4 or fresh-set-4 orbit) and sample from it in the
  timed run; offline compute is logged separately; GM1's model is exposed once GM1 commits one. (2) The harness is
  AIDE/Weco-like: a solution tree with draft / improve / debug steps, the agent reads its own failures, and a running
  journal is fed back; acceptance stays the two-stage null-calibrated rule. (3) No external service other than the model
  calls already used.

## Why HX5 differs from HX4

HX4 kept the minimum of about 30 noisy paired scores and promoted it: its incumbents beat the same code on development
topologies by about 0.02, and on fresh set 4 they were level with or worse than the base. ST1 then showed the gap to the
leaders is a family gap (our endpoints sit at their family's floor at the 3.5 MW limit), and GS1 made global40 our best
method (−0.662 at four hours on Round 4). HX5 therefore (1) moves the search onto global40's racing module, the part that
decides which family a run commits to, (2) accepts a candidate only after a confirm stage on other topologies whose
interval excludes the measured same-code value, (3) replaces the fixed round sequence by a tree search with debugging and
a journal, and (4) allows learned priors.

## Frame: what the worker writes

- **Base:** CT1 policy `global` (lab/ct1, unchanged; sources hash-equal to GS1-G's) with steered-r14 (sha256 1abced0f…)
  as the racing module, global fraction 0.40, threshold −0.3, 256 fresh starts, H2H ctl's S2fTX flags
  (`--k-steps 32 --commit-rows 4 --eval-equivalent`) and `--library assets/lib-v5.json` (db2999a6…). This is GS1's
  global40 with lib-v5 in place of lib-v4.
- **The worker writes the racing module:** `search(ctx)` on HX1's Context, run from the start of the objective clock to
  0.40 of the budget; then the frozen hand-over (16 best distinct full-fidelity points) and S2fTX with CT1's commit
  checks. Optionally `prepare(train)`. Module checked by HX1's sandbox rules.
- **Runner additions (`hx5_runner.py`, identical for base and candidates):**
  - The racing's ctx.rng and fresh starts are seeded by (topology seed, optimizer seed). In GS1 they depended on the
    topology only, so the two optimizer seeds of a topology were not two draws of the racing (see the pool-replicates
    lesson).
  - `ctx.donor_diag` / `ctx.diag_cols`: HX4 v3's donor power table (ST1 diagnostics of every lib-v5 design on its own
    topology).
  - `prepare(train)` runs once per run *before* the objective is built: outside the official clock, wall time limit
    600 s, recorded in `<run>.hx5.json` as offline cost. Over the limit or an exception means the run has no value.
    Its return value is `ctx.prepared`. `ctx.gen` is None, reserved for GM1's model (a dated deviation will expose it).
- **Training set (`train_data.py`, `train-hx5.json.gz` and manifest):** lib-v5 plus the best feasible design of every
  post-November run (DL1's reader over GM1's source list), with quarter turns, loss ≤ 0.3. Excluded by C4 orbit: every
  Round 4 case, fresh set 4, and every HX5 development topology (screen and confirm sets). No scored target or its
  rotation is in the training data. The donor library seen in the run (lib-v5 minus the target's orbit) is part of the
  method, as in GS1.

## Brief (`lab/hx5/hx5_brief.py`)

HX1 head and problem; global40 and the racing contract; the two-stage score; evidence (ST1's family floor and marker,
GS1's racing-vs-annealing and replicate spread, HX4's schedule-edit null, FL1's fidelity facts); allowed moves (HX4 v3:
family diversity, routing moves, power-efficiency scoring with the donor table) plus learned priors via `prepare`;
retuning constants alone is not a valid proposal; BASE verbatim; HX1 related work and interface; answer format.
Same-code controls appear once measured.

## Tree search (`hx5_tree.py`, `search.py`)

- **Nodes:** code, parent, action, screen and confirm records, status, a journal note. Node 0 is BASE, the incumbent
  until a node is confirmed. Records `tree/nNN.json`, prompts and responses `cands/nNN.*`, journal `journal.jsonl`.
- **Worker:** Sonnet 5.5 through `claude -p`, stateless; prompt = brief + tree summary + journal + step text.
- **Expansion policy (fixed now), per slot; two slots run in parallel:**
  1. *debug* the slot's last node if it has no score (sandbox rejection, crash, timeout, prepare violation or no
     feasible value on any screen run) and fewer than 3 debug steps lead to it; the prompt carries its tracebacks and
     per-run feedback;
  2. else *draft* (from scratch, BASE as reference) while fewer than 3 drafts exist, or when the last 4 improve nodes
     since the last draft or confirmation produced no confirmed node;
  3. else *improve* the incumbent.
- **Journal:** after each screen, one short model call writes a 2–4 sentence note (what happened, one lesson). Confirm
  outcomes and sandbox rejections are journalled verbatim. The last 24 entries go into every prompt.

## Scores (`hx5_score.py`)

- **Run value:** best feasible loss on the run's objective clock at its budget; none if the run failed.
- **Paired score:** per topology the mean over seeds of (node − base reference), mean over topologies, percentile
  bootstrap 95 % CI over topologies (4,000 resamples, seed 20261128). A missing node value on any pair = no score.
- **Screen:** HX4's 12 development topologies (R3 c1–c5, c7–c9; fx-c1..c4), optimizer seed 1, **1,200 s**. Why not
  600–900 s: global40's racing gets 0.40 of the budget and steered-r14 uses the 10-frequency grid only when more than
  330 s remain; at 900 s the racing has 360 s, so the base would switch regime by topology. At 1,200 s it has 480 s and
  the same structure as at 30 minutes and four hours.
- **Confirm:** HX2's fresh set 2 (tx-c1..c10, never used for selection in HX3/HX4), optimizer seeds 1 and 2, 1,800 s.
- **Null batches (before any node):** the base runs twice on each stage. `ref` is the reference of every score; `null`
  is scored like a node and is the same-code value of that stage.
- **Screen gate:** confirm when the screen point estimate is below 0 and below the screen null's point estimate.
- **Acceptance (new incumbent):** the confirm CI's upper end is below min(0, confirm null point estimate), and the
  confirm score is below the current incumbent's confirm score (0 for BASE).
- All runs on Galvani A100s, cold clock (no compile cache), one A100 and 8 CPUs per run, GS1-G's CUDA 12 venv
  (read-only), source tree copied from GS1-G's executed tree (`galvani-source-identity.json`).

## Stop rules

The search stops after **20 nodes**, at **28.5 USD** of model calls, or when **8 consecutive nodes** (decided, after the
last confirmation) produced no confirmed incumbent. Pending confirms finish before the holdout.

## Holdout: fresh set 4

After the search, if an incumbent other than BASE exists: incumbent and BASE on HX4's fresh set 4 (f4-c1..c10, optimizer
seeds 1 and 2), 1,800 s, Galvani, same statistics, reported with effect size and CI (no further threshold). If no node is
confirmed, fresh set 4 stays unused. A four-hour Round 4 test is optional and needs a separate decision.

## Reporting

Per node: action, parent, title, screen score with CI and deeper count, gate, confirm score with CI, acceptance, A100-h,
USD (`progress.log`, `tree/`). At the end: the tree, the journal, the holdout, cost, commits, a proposed STATUS entry and
research-guide lesson.

## Interpretation limits stated in advance

- The screen is one seed per topology; its role is a cheap filter. Only the confirm stage can make an incumbent, and the
  confirm interval is over 10 topologies only.
- Many confirms at a CI bar still allow a false acceptance by chance (about 2.5 % per confirm under the null); the
  holdout is the unbiased estimate.
- 20–30 minute results do not speak for four hours. lib-v5 makes the base differ from GS1's global40 (lib-v4).
- One harness run; one worker model.

## Cost estimate

Null batches 64 runs (about 40 A100-h; Galvani jobs carry about 13 min of start-up outside the budget). Each node's
screen about 7 A100-h (more with prepare); each confirm about 15; holdout about 30. Total about 250–350 A100-h. Model calls
about 0.1–0.3 USD per node.

## Note (November 29, before any HX5 job): module rename

`make audit` failed at collection because `frame`, `brief` and `score` clashed with lab/hx4's modules of the same names
in one test session. The HX5 modules were renamed with an `hx5_` prefix (commit after 263795ce). No logic changed.
