# GS1 protocol: does global search first beat the submitted method on all ten Round 4 cases? (pre-registered November 28, 2026)

Written and committed before any scored GS1 run. Owner, November 28: "we should find a good global search approach …
let's push on that". Later the same day the owner lifted the GPU caps ("no GPU caps per run or campaign any more")
and allowed Galvani for topologies that start there, with each paired comparison kept on one cluster. Exploration only;
Codabench is not touched.

## Question

CT1 ([result](2026-11-28-ct1-result.md)) found that racing the whole library plus 256 fresh starts on the 10-frequency
grid until 40 % of the budget, then committing (arm `global`), ended 0.28 deeper than our submitted method (ctl, S2fTX
committing at 0.33) at four hours, deeper on 4/4. That rests on four Galvani cases (c1, c6, c8, c9). HX1 replicate 2's
rep2-long (coarse-grid screen of all transplants, then a long low-fidelity descent with a full-fidelity step every 24
steps) reached −0.627 at 30 minutes on fresh set 1. GS1 asks, on one cluster and all ten Round 4 cases:

1. How large is global40 − ctl at 15/30/60/120/240 minutes?
2. Does committing at 0.58 after the racing (global40-c58, both CT1 levers) add anything beyond global40?
3. Is 40 % near the right racing fraction (global25, global60)?
4. How does rep2-long do on Round 4 at 30 minutes and at four hours, against ctl on the same schedule?

## Arms (Leonardo `aifac_p02_1675` only, `boost_usr_prod`, QOS normal; ten R4 topologies with their official optimizer seeds)

All S2fTX/CT1 runs use H2H ctl's flags (`--k-steps 32 --commit-rows 4 --eval-equivalent --library assets/lib-v4.json`),
four runs per node, one A100 and 8 CPUs each (H2H's layout). Code: `lab/gs1/` (`gs1.sbatch`, `campaign.py`,
`readout.py`) around CT1's runner (`lab/ct1/`, sources hash-equal on Leonardo, Galvani and in this checkout:
algo a7abe63a, global_phase 308be35b, policy 5ac3f68b, runner 18a7b775; frozen steered-r14 1abced0f; fused2 s2ftx
2de01ef6, s2ft_base def2719d, fused_runner a712e53e, lib-v4 f0c9d97c; package 746892453742…).

| arm | budget | what runs | source |
|---|---|---|---|
| ctl | 4 h | S2fTX, commit at 0.33 if locked | **reused**: Leonardo H2H ctl curves (`data/h2h-20261105`), see below |
| global40 | 4 h | CT1 `global`: steered-r14 racing to 0.40, S2fTX from its 16 best distinct points, checks 0.40–0.58, commit below −0.3 (fallback at 0.58) | new |
| global40-c58 | 4 h | global40 with threshold −9, which never fires, so it commits at the 0.58 fallback (if anything is locked) | new |
| global25 | 4 h | racing to 0.25, checks 0.25, 0.33 … 0.58, threshold −0.3 | new |
| global60 | 4 h | racing to 0.60, single check at 0.60 (commit if locked) | new |
| rep2-long-4h | 4 h | `cands/followup/rep2-long.py` (c4e591e3…) through HX1's evaluator (`lab/hx1/evaluator.py` 8c7c6aff) | new |
| ctl30 | 30 min | S2fTX + lib-v4 on its own 30-minute schedule | new |
| rep2-long-30 | 30 min | the same rep2-long file at 1,800 s | **reused**: HX1 follow-up Round 4 second look (`r4-leo-b5…b7`, jobs 65367841–65367843, COMPLETED Nov 27; pulled and committed in d4d9a333, read there as −0.561) |

Also at 30 minutes: ctl30 on HX2 fresh set 2's tx-c5, tx-c6, tx-c8 and tx-c10, where HX2's Galvani ctl is missing.
Optional arm 6 of the brief: the cap was lifted, so both fraction variants (25 % and 60 %) run, giving three points of
the fraction curve instead of two.

*Why ctl is reused.* The H2H ctl runs (Nov 4–5, jobs 63286852–63292091) used the same package hash, flags, seeds,
partition, account and node layout. CT1 policy ctl is bit-identical to S2fTX on CPU (CT1 smoke 65346912); on GPU two
runs of the same seed already differ, so a rerun would be another draw, not a better control. Same-method noise is
about 0.1 per case at four hours (CT1: thr03 pseudo-replicates differed from ctl by −0.18, +0.05 and −0.01).

*Why rep2-long-30 is reused.* Same frozen file (sha256 checked in `campaign.py`), same evaluator, budget and seeds,
same cluster; it is rep2-long's own 30-minute run.

*Clock caveat.* HX1's evaluator clock includes engine construction and compile (about 2–4 minutes on Leonardo); the
S2fTX/CT1 curves start at their objective clock. rep2-long is therefore read slightly conservatively. Not corrected.

## Galvani (modest, owner-allowed; never paired across clusters)

Two arms on the four cases where CT1 has a Galvani ctl and global (c1, c6, c8, c9), through CT1's Galvani lane
chain (`lab/ct1/galvani/`, unchanged; queue `gs1`, at most 3 lanes, task file `plan/galvani-tasks.txt`):
`g40rep` (global40 again: a same-method replicate of CT1's Galvani global) and `g40c58`. Paired only with CT1's Galvani
runs: g40rep − ct1-global is the run-to-run spread of the global arm itself; g40c58 − ct1-global and g40c58 − g40rep
repeat question 2 on a second cluster. R4 c2/c3/c5/c7/c10 hang before warmup on Galvani and are not run there.

## Readout (`lab/gs1/readout.py`, committed with this protocol)

- At 15, 30, 60, 120 and 240 minutes: mean best feasible loss per arm and per case; paired differences with bootstrap
  95 % CI over cases (4,000 resamples, seed 20261128) and the number of cases where the first method is deeper:
  every 4-h arm − ctl and − seament/asuka/wzyfromhust (official Round 4 checkpoints, H100, conservative upper bounds);
  global40-c58, global25, global60 and rep2-long-4h − global40; rep2-long-30 − ctl30; ctl30 − ctl at 15/30 min.
- By construction the global arms have no full-fidelity merit before their racing hands over full-fidelity rows
  (about 0.2–0.5 of the racing window); their early marks are missing, not zero.
- Per CT1 run: commit time, rule or fallback, best and lead at commit, distinct locked lineages, racing best.
- Galvani block as above; HX2 block: Leonardo ctl30 on the four tx cases next to HX2's Galvani arms (cross-cluster,
  descriptive only).
- Effect sizes with intervals, no pass/fail cut. Differences of about 0.1 or less per case are within the same-method
  noise floor and are read as "not resolved", whatever their sign.
- A run that fails is reported missing. A run lost to infrastructure (never started, node failure) may be resubmitted
  once before the readout and is labelled; nothing is rerun because of its score.

## Launch and limits

- Smoke (not scored): Leonardo debug job 65408556: global40-c58 on c1 and global60 on c9 at 1,080 s (racing path), rep2-long
  on c1 at 600 s, ctl30 on c9 at 300 s; checks launcher, kinds, flags and output paths.
- Main: `campaign.py submit leo-4h` (13 node jobs, 4:40 limit, lines ordered by case so a node runs several arms on the
  same topology) and `submit leo-30` (4 jobs, 1:05 limit). Expected about 215 A100-h on Leonardo (50 × ~4.25 h + 14 ×
  ~0.75 h) and about 37 on Galvani (8 × ~4.6 h). No cap (owner); hours are booked in `gpu_ledger_*.json` and reported.
- Never touched: HV1 65300645–65300650, all `r11e*` jobs, `fusion-fulltargets045`, the HX3 delegate's jobs and any other
  job not recorded in `data/gs1-20261128/jobs.json` or the Galvani `gs1` queue. Account `aifac_p02_1675` only, never 1636.
- Data: `.journal/day-review-20261011/fused2/data/gs1-20261128/` (plan, jobs, raw, ledger, readout).

## Launch record (November 28, after the protocol commit bb746f26)

- *Smoke 65408556* (debug, 4 A100, COMPLETED 0:32): all four kinds ran to `success`. global40-c58 on c1 raced to
  −0.31, then committed at the 0.58 fallback as designed (best −0.58 at 1,080 s); global60 on c9 handed over at 0.60
  with nothing locked, so it did not commit; rep2-long c1 at 600 s −0.29; ctl30 c9 at 300 s +0.05. Raw `raw/smoke-b0/`.
- *Leonardo main* (QOS normal): leo-4h-b0…b12 = 65409202–65409221, leo-30-b0…b3 = 65409224–65409228 (`jobs.json`).
- *Galvani* (CT1 lane chain, queue `gs1`, 3 lanes): g40rep-r4-c1 3175460, g40c58-r4-c1 3175461, g40rep-r4-c6 3175462;
  later lanes launch themselves.

## Addendum: arm anneal40 (November 28, owner request; committed before any anneal40 run is scored)

Owner request, relayed: add "anneal40", global40 with the racing replaced by a physics-style global stage at the same
budget split, then the same commit and refinement. HX1's Langevin and flooding results were single 15-minute agent
attempts; this is the built-for-purpose test. Question: does a properly built annealing stage match or beat racing?

- *Code:* `lab/gs1/anneal.py` (sha256 57a9b291…, pinned in `lab/gs1/runner_anneal.py`), run through CT1's runner
  unchanged with policy `global --global-frac 0.40 --threshold -0.3`; only the racing module is swapped (its hash is
  recorded as `ct1.global_phase.steered_sha256`). Everything after 0.40 (16 distinct hand-over points, checks
  0.40–0.58, S2fTX refinement) is global40's.
- *Start:* global40's start set: lib-v4 transplants outside the target's C4 orbit plus the same 256 resonant fresh
  starts (tunings at resonance), capped at 1024 and padded to 64 as in steered-r14.
- *Stage 1 (low fidelity, until half of the window after the 10-frequency engine compiles):* all chains in parallel on
  the 10-frequency grid. z ← z − lr·(Adam direction) + σ(t)·N(0, 1) on non-tuning coordinates, tunings frozen as in the
  racing, per-row Adam step counts. Evaporation: the racing's cuts, after every 50 steps at lr 0.1 keep max(128, n/2)
  by the block's best while more than 128 remain; then blocks of 40 steps at lr 0.06.
- *Stage 2 (full fidelity, rest of the window):* the racing's re-rank to 64, its lr 0.12 → 0.015 and tuning steps ×
  0.3, with the same noise and water cycle. Kept so that the arms differ in dynamics only, not in the fidelity schedule.
- *Temperature:* T = σ², geometric from σ0² to σ0²·1e-4 over the 0–0.40 window (σ ends at 0.01·σ0).
- *Calibration (R3 c2, not Round 4; Leonardo debug job 65414690, not scored):* RMS per free coordinate of the first ten
  low-fi Adam steps (lr 0.1, no noise) of the start pool: 0.069, 0.060, 0.056, 0.053, 0.051, 0.049, 0.047, 0.046,
  0.045, 0.043; median 0.0496. **σ0 = 0.05.**
- *Water cycle:* every 100 s the worst 16 chains (running best) restart at the best 16 plus 0.1·N(0, 1) on non-tuning
  coordinates, Adam state and step count reset (rep2-long's refresh).
- *Runs:* the ten R4 cases on Leonardo (`plan/leo-ann.txt`, three node jobs, 4:40 limit), paired with H2H ctl and GS1
  global40 on the same cluster. One smoke on R3 c2 at 1,080 s (debug, not scored) runs alongside. No Galvani leg.
- *Readout:* `lab/gs1/readout.py` adds anneal40 to the Leonardo table with anneal40 − global40 and anneal40 − ctl
  (and − leaders) at 15/30/60/120/240 min, paired bootstrap CIs, no pass/fail cut; ≈0.1 per case is the noise floor.
- *Launched (after f17f7507):* smoke ann-smoke-b0 65415625 (debug); leo-ann-b0…b2 = 65415636, 65415643, 65415649.
  Readout fix: only `leo-*` batches enter the readout (the calibration batch name broke the arm parser).

## Addendum: GS1-G on Galvani (November 28, evening)

The decisive arms (ctl, global40, anneal40, rep2-long-4h) moved to Galvani as a self-contained ten-case block with a
CUDA 12 venv that removes the Galvani warmup hang: [GS1-G addendum](2026-11-28-gs1-galvani-addendum.md).
