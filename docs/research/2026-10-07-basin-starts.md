# Which starts lead to good basins (October 7 evening)

Follows [the geometry findings](2026-10-07-geometry-findings.md): local, one-move,
curvature and restart variants of N cannot close the gap, so the basin entered in
the first minutes decides it. These probes measure N's start selection directly.
All runs on Galvani A100-40GB, retired Round 3 cases, N's optimizer seeds.
Raw: `run_data/basins-20261007/raw/` (b1 = N pool, d1 = corpus screen).

## Probes

- `lab/basins/start_potential.py` (b1, jobs 2947159–63): N's own start generator
  with a pool of 128 (its 96 Hamming-nearest donors + 32 uniform random), every
  start given the same 200-step Adam burst (N's clip, betas, lr 0.2 linear decay).
- `lab/basins/donor_screen.py` (d1, jobs 2947203–07): the 4096 best corpus designs
  (one per size-3 topology, by corpus loss) transplanted with N's code, value-
  screened on the target, the best 128 given the same burst.

## Results (best merit after 200 steps)

| Case | N's 16 by initial loss | N pool best (rank in N's list) | Corpus best (distance) | N 4 h A100 |
|---:|---:|---:|---:|---:|
| 1 | 0.613 | 0.482 (#43) | **0.335** (17 of 22) | 0.290 |
| 3 | 0.551 | 0.395 (#25) | **0.305** | 0.365 |
| 5 | 0.485 | **0.320** (#85) | 0.394 | 0.407 |
| 6 | 0.482 | **0.330** (#7) | 0.331 | −0.305 |
| 9 | 0.561 | 0.561 (#0) | **0.360** (15 of 22) | 0.401 |

- Initial loss barely ranks basin potential (rank correlation −0.00 to 0.57). On
  cases 3 and 5 N's best starts sit at donor ranks 25 and 85; N starts only from its
  top 16 (the 1024-point screen jitters those 16).
- After 50 steps the eventual best start is in the top 32 on all five cases; after
  100 steps in the top 16 on all five.
- Topology distance does not predict transfer: designs from unrelated topologies
  (distance 15–17) are the best starts on cases 1, 3 and 9. Corpus winners sat at
  initial-screen ranks 3–51 of 4096, so a value screen plus short bursts finds them.
- Uniform random starts are useless at this horizon (best ≥ 3.2).
- Best of both pools after only 200 steps: mean 0.330 over the five cases, versus
  0.538 for N's own selection and 0.394 for N's 4-hour A100 finals on these cases.

## Consequence and running tests

Two submittable variants of the clean package (`lab/submission_clean/build.py`):

- **N-SH** (s1, jobs 2947221–28): bursts all 96 donors 50 steps, keeps 32 for 50
  more, hands the best 16 to N's unchanged loop instead of the initial-loss screen.
- **N-SH2** (s2, jobs 2947256–63): additionally screens the 4096 best corpus designs
  by value and adds the best 64 (successive halving 160 → 48 → 16).

Both run 4 hours on cases 1–7 and 9 against the same-A100 N baselines. A burst win
is not yet a 4-hour win: case 6 shows N reaching −0.31 from a start that looked like
0.33 after 200 steps, so only full runs decide.
