# Handoff: review and next breakthrough (October 11, 11:40 Berlin)

## Prompt for the new thread (paste as-is)

> You are taking over the Learn2Design-2026 research in this checkout
> (`/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026`; use it, not a fresh clone:
> much evidence is uncommitted or gitignored). Read `AGENTS.md`, then
> `docs/research/2026-10-11-handoff-fable.md` (this file) end to end, then the files it links
> as "read first". Your job: (1) review and understand the challenge, the evolution of our
> methods and reasoning, what moved the score and what did not; (2) reason from first
> principles about where the remaining ~0.37 gap to rank 1 comes from and propose concrete,
> testable breakthrough candidates; (3) keep the Galvani GPUs filled: runs from the previous
> thread are still going, and free slots appear at the times listed below. The human
> authorizes you to schedule new runs into free capacity (≤36 concurrent jobs) through the
> existing controller tooling, after stating the decision-changing check for each. Cancelling
> released jobs needs the human's explicit OK for exact job IDs; uploading to Codabench needs
> explicit approval. Realign the plan every ~12 hours on new data. Report outcomes honestly,
> with two seeds and an outcome-blind cohort before calling any jump.

## 1. The challenge (official contracts)

- Optimize a gravitational-wave-detector-like interferometer (differometor, via the dfbench
  `Objective`) for a hidden topology string within **14,400 scored seconds** on one H100 80 GB.
  Score per run = best *feasible* logged loss; final score = mean over **10 private hidden
  topologies**. Lower is better; negative is valid. Final deadline **October 15 AoE**; only the
  last submission counts; top-10 must publish code; issue #17: must beat the best organizer
  baseline to be eligible. Evaluator: jax 0.9.0.1, dfbench 0.3.3, differometor 0.0.5.
- Loss = mean over 50 log-spaced frequencies (20 Hz–5 kHz) of log10(S/S_ref) against the Voyager
  reference; −0.54 means about 3.5× better than the reference across the band on average.
- Legal: public context, public dataset/donors, pretrained policies, alternate mappings,
  penalties, gradients/Hessians, custom JIT loops via `Objective.value_function(_aux)` with
  `log_evaluation(..., aux=aux)` (aux is required for feasibility to count). All work after
  `start_logging()` is charged. Read: [submission](../submission.md), [scoring](../scoring.md),
  [Objective API](../dfbench/Objective-API-Reference.md).

## 2. The competition and the bound

Round 3 (official, same 10 seed pairs for all; `run_data/official_round3/1dc4d6e7d0ff/round3/`
has `seeds.csv`, `runs.csv`, `checkpoints.csv`):

| | 15 min | 30 min | 60 min | 120 min | 180 min | 240 min |
|---|---:|---:|---:|---:|---:|---:|
| Rank 1 judewallis | −0.075 | −0.239 | −0.350 | −0.490 | −0.506 | **−0.540** |
| Rank 2 giannischalk | +0.110 | +0.048 | −0.045 | −0.127 | −0.401 | **−0.444** |
| Rank 3 seament | | | | | | −0.238 |
| Our Round 3 entry (N/449, H100) | +0.495 | +0.450 | +0.390 | +0.311 | +0.219 | **+0.179** (rank 17) |
| MAL5-new, same cases, A100, 2 seeds | | | | | | **−0.170** |
| SPRINGFIRST v2, same cases, A100, 1 seed | +0.391 | +0.190 | −0.045 | −0.184 | −0.239 | −0.282 |

- **Rank 1**: ~2,200 logged evaluations (8 points every 40–87 s from a custom loop), final best
  always at 237.3–237.5 min (a fixed-time flush), feasible fraction 0.996, per-case SD 0.11 and
  nearly uncorrelated with case difficulty: a generic *floor*, not a lottery. 7/10 runs below 0
  at 15 min. Its edge is algorithmic, not throughput (see §4).
- **Rank 2**: our exact call signature and throughput (~9.6 evals/s), yet drops ~0.27 between
  120 and 180 min on **10/10** cases (worse cases gain more): a scheduled mechanism we lack.
- **Upper bound**: none proven. Public dataset best 3×3 design −0.399 (median +0.70); rank 1's
  best case −0.68; our best single endpoint −0.56 (T460626202). The organizer's CERN talk shows
  re-optimized designs at roughly −0.6 to −1.0 (axis only labelled "Loss"). Rank 1 is a target,
  not a ceiling.

## 3. Evolution and what actually moved the score

Read first: `STATUS.md` (newest entries on top), [research guide](../agents/research-approach.md),
`technical_report/main.tex` (living paper), [Oct 6 strategic review](2026-10-06-strategic-review.md),
[Oct 7 geometry handoff](2026-10-07-handoff-geometry.md), [Oct 8 MAL handoff](2026-10-08-handoff-mal.md),
[Oct 10 synthesis](review-20261010/SYNTHESIS.md), [Oct 11 block plan](review-20261010/overnight-block-20261011.md).

- Rounds 1–3: S (213, Round 2 +0.1786 rank 10) → N (366, uploaded as 449; Round 3 +0.179 rank 17).
- Oct 6–7: the gap is 0.4–0.7 and opens in the first 15 min; N's designs are local optima on the
  3.5 MW limit with squeezers decoupled; sigmoid saturation freezes donor coordinates.
- Oct 8 →: **MAL family** (multi-start audition + library of our own deep endpoints). MAL4/MAL5
  beat exact 449 by −0.28/−0.27 over 16 A100 contexts; MAL5−MAL4 ≈ −0.02 (unresolved).
- Per the history review, the **only fresh-panel jumps came from changing which starts enter the
  main loop**: public donor recipe −1.08; own deep-endpoint library ≈ −0.12; rotations + rungs
  −0.07. Curvature/Newton, geometry tweaks, restarts, MAL5 breadth, C/L/R/CR, library v4 never
  moved the mean (≈25 changes; none ≥0.15). Library v4 replacement *hurt* (+0.10).

## 4. Mechanistic knowledge (measured)

- **Variance**: topology SD of means 0.27; run-to-run noise ≈0.10–0.17 per case, heavy-tailed
  (basin lottery: near-identical setups end 0.36 apart). An 8-topology paired panel resolves
  only ≈0.135; use ≥2 seeds per case and outcome-blind cohorts. [Panel review](https://claude.ai/artifact/Wj9H9gJtcER1MSGMAV7QoV).
- **Ranks form late**: within-topology policy rank at 35 min vs 4 h ρ≈0.01; 2 h 0.39; 3 h 0.76.
  Short screens are kill gates/mechanics checks only.
- **Inside a run**: the median chain plateaus near +0.4 for ~2 h; 1–3 chains carry the score.
  Audition takes 26–60 min (MAL5 hits its 3,600 s cap in 5/10). All bests land in the last
  ~9 min (LR anneals to the deadline) but late gains are small.
- **Throughput is saturated** (probe 2954688–91): logged and raw batch-8 both 8.3–9.2 evals/s on
  A100; batch ≥16 and batch-8 HVPs exceed 40 GB; fused `lax.scan` no faster; each new raw JIT costs
  75–150 charged s. Batch-8 is ~0.11 s/eval, compute-bound.
- **Optical-spring motif** (Mara, CPU re-evaluation): deep designs = two 4 km arms with 200 kg
  mirrors near the 3.5 MW limit + two facing 0.01 kg mirrors, R ≥ 0.99, 0.1 m apart, 0.1–1.2 MW.
  Making those two mirrors heavy turns −0.56 into +2.56. All 19 motif-free runs ended ≥ +0.11.
  Hard topologies (T1873008750, T1046259628) rarely admit motif starts.
- **Tuning period** is 180°/cos α (mirrors 180°, beamsplitters ≈254.6° at 45°); verified in source.
- **Not the mechanism**: frequency-grid exploitation (dense re-scoring changes ≤0.002);
  squeezing on finished designs (sealed ports are dark or core-sealed; ±0.01).

## 5. Experiments in the last 24 h and verdicts

| Experiment | Jobs | Verdict |
|---|---|---|
| Six-policy panel (MAL4-old/MAL5-new/L/C/R/CR × 8 + repeats) | 60 runs | All within noise; C/L mechanisms never admitted (0/240 children) |
| Raw `value_function` throughput probe | 2954688–91 | No gain |
| Fork kill gates: re-lock / tuning ×0.1 / early cooldown from identical states | 2954825–48 | 0/72 contrasts ≥0.10; plateau is not a step-size artifact |
| Motif injection into finished motif-free designs | 2954917–23 | Negative (slightly worse than own controls) |
| MAL5-new on official Round 3 seeds (2 seeds) | 2954746–55, 2955314–23 | −0.113 / −0.227; two-seed −0.170 |
| SPRINGFIRST v1 (constructed motif skeletons, no audition) | 2954993–3008 | Leads at 15 min, loses at 4 h (+0.111 vs MAL5 seed 1) |
| Squeeze-on probe (scan, then 800 Adam steps) | 2955437–48 | −0.002 vs control |
| **SPRINGFIRST v2** (protected motif, half library-routed starts) | 2955163–72, 2955175–78, 2955537–48 | **−0.036 vs MAL5-new over 26 topologies (SE 0.052, 16/26)**; Round 3 −0.112, fresh −0.065, primaries +0.087 |
| SPRINGFIRST v3 (dataset donors) screens | sf3screen-643f6c63 | Equal or worse than v2 → dropped |

Readouts: `.journal/day-review-20261011/paired-4h-0815.md`, `forks/fork-readout.md`,
`springfirst/screen-readout*.md`; v2 builder notes `run_data/day-review-20261011/springfirst-v2/README.md`.
Retained raw (hash-verified) lives under `run_data/day-review-20261010/deployments/<deployment>/retained/`,
e.g. `day-review-20261011-w1-24ea781d` (MAL5-new Round 3 + fresh), `day-review-20261011-m5seed2-72a5492f`,
`day-review-20261011-sf2long-e1f87bad`, `day-review-20261011-sf2confirm-ea41b7c5`.

## 6. Live runs and free capacity (as of 11:36 Berlin)

QOS normal caps at **36** concurrent jobs. 34 running; `fusion-fulltargets045` (2955114) is
another thread's pending CPU job: never touch it.

| Jobs | Arm | Purpose | Ends ≈ |
|---|---|---|---|
| 2955828–2955837 | SPRINGFIRST v2, seed official+1000003, Round 3 | Two-seed v2 vs two-seed MAL5 | 12:35 |
| 2955989–2955995 | v2 on 7 new topologies `default_rng(20261012)`, opt 2026101201 | Outcome-blind pairs | 13:30 |
| 2956117–2956123 | MAL5-new on the same 7 | Paired controls | 14:20 |
| 2956384–2956393 | MAL4-old, Round 3 official seeds | Safety-net choice (MAL4 vs MAL5 on rank 1's cohort) | 15:40 |

**Free slots: 2 now, +10 at ~12:35, +7 at ~13:30, +7 at ~14:20, +10 at ~15:40.** Fill them.

## 7. How to launch, retain and read (tooling that works)

All campaign rules: [ML Cloud contract](../operations/mlcloud.md) (alias `mlcloud-galvani`,
cluster galvani, user gfh527, account gehler, partition a100-galvani, QOS normal, 1 A100 40 GB,
2 CPU, 32 GB, `galvani-cn213` excluded). Generic one-package deployment, any mix of 2,100 s
screens (`kind: qualification`) and 4 h science (`kind: science`):

```bash
# 1. write .journal/day-review-20261011/<name>-jobs.json:
#    {"name","label","package_zip","authority","jobs":[{"stem","kind","topology_seed","optimizer_seed"}]}
TAG=$(python3 -c "import secrets;print(secrets.token_hex(4))")
PYTHONPATH=. .venv/bin/python .journal/day-review-20261011/deploy_generic.py prepare <jobs.json> $TAG
# 2. remote root: ssh mkdir -m 700 <remote> <remote>/packages; rsync or remote-cp the zip to remote_zip
# 3. infra gate:   .venv/bin/python .journal/day-review-20261010/gap-fill/launch_gate_gapfill.py <reference.json>
#    wait for <remote>/tasks/<infra>/individual-terminal.json, rsync it to <local>/tasks/<infra>/
# 4. stage:        PYTHONPATH=. .venv/bin/python .journal/day-review-20261011/deploy_generic.py stage <reference.json> <local-infra-dir>
# 5. dispatch:     .venv/bin/python .journal/day-review-20261010/gap-fill/launch_workers_gapfill.py <reference.json>
# 6. retain:       .venv/bin/python .journal/day-review-20261010/gap-fill/retain_gapfill.py <reference.json>
# 7. read:         .journal/day-review-20261011/paired_4h_readout.py <out.md> NAME=<retained-dir> ...
```

- Each job goes through a held `srun`, identity verification and release; no retries.
- Science runs release without a qualification gate in these deployment copies.
- Extra jobs simply queue on `QOSMaxJobsPerUserLimit`.
- Results and histories are exported only at job end; a cancelled job keeps nothing.
- **Do not** reuse the frozen qualification verifier for non-engineering seeds: it hard-codes
  375474331/2026101003.
- Packages:
  - MAL5-new `run_data/structgen-20261009/mal5-v4c4/package.zip` (`44b6bd48…`).
  - MAL4-old `run_data/structgen-20261008/mal4-v3c4/package.zip` (`00c17cac…`).
  - SPRINGFIRST v1/v2/v3 `run_data/day-review-20261011/springfirst{,-v2,-v3}/package.zip` (`3401e6c0…`/`74347fa4…`/`5f3b8df9…`).
  - Fork/motif/squeeze probe packages sit under `run_data/day-review-20261011/`.
- Package template for a new method: copy one of these. Set the coordinate map with
  `set_space_mode(True, sigmoid, tight 1e-12 inverse)` and warm up before `start_logging()`.
  Read the topology from `obj.problem_spec` after logging starts. Use logged batch-8
  `vmap_value_and_grad_aux`, the per-chain gradient clip 1.0, and `phase_log` JSON lines.
- **Smoke-test on CPU first**: about 10–15 min per compile, which caught real bugs tonight.

## 8. Open directions (ranked by evidence)

1. **Rank 2's 120–180 min switch** (uniform −0.27 on 10/10 at our throughput). Candidate switches
   to test from retained 120-min chain states with the fork harness
   (`.journal/day-review-20261011/forks/`): re-centre all chains on the best (exploit), restart
   from the best design with fresh moments and a high-then-cool LR, penalty/constraint switch,
   coordinate re-parameterization. Kill gate: ≥0.10 median gain from identical states.
2. **First-hour start quality** (rank 1 at −0.35 by 60 min; v2 −0.05, MAL5 +0.20). v2's
   library-routed starts with a protected motif reach ~0 sooner; the bottleneck is the start
   source (library donors 10–12 characters away; dataset donors shallow). Ideas: harvest our
   own deep endpoints per *skeleton class* and transfer by component alignment; learned motif
   placement; Urania-style prune → reoptimize.
3. **Variance reduction inside a run**: the score is the best of 1–3 lucky chains; hedge basin
   capture (more distinct skeletons, protected diversity) rather than tuning the mean chain.
4. Hard topologies (T1873008750, T1046259628): positive for every method; supply-limited.

## 9. Pending decisions for the human

- Safety-net upload: MAL5-new vs MAL4-old (MAL4-old Round 3 result ~15:40). Both beat 449 by
  ≈0.29 on identical cases. Validate with the official run-local validator; upload needs the
  human's explicit approval. Submission 449 is still current.
- Nothing from the last 24 h is committed. Large evidence lives in gitignored `run_data/` and
  `.journal/`; keep this checkout.
