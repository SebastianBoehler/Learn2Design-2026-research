# Fast exact simulator and what it buys (October 16–17, 2026)

**Correction (2026-12-11).** The October 17 H100 fast-arm receipts could not be located for the audit, so the reported −0.497 mean and roughly 5× evaluation ratio remain unverified. The separately retained later Round 3 rerun logged 13.1× the reference evaluations and reached −0.581. [Claim ledger C1 and C5](../publications/preprint-202612/claim-ledger.md#post-deadline-tests)

Post-competition research. All numbers below come from raw run files; the evidence paths are given per section.
Code: `.journal/day-review-20261011/fastsim/` (v1), `fastsim/v2/`, `fastsim3/` (parity, objective swap, runner);
packaged as the standalone project `~/Documents/GitHub/differometor-fast` (local commit `1c2745e`).
Running log: `.journal/day-review-20261011/fable-log.md`, Oct 16 17:55 onward.

## 1. Where the reference simulator spends its time

The reference is differometor 0.0.5 as called by dfbench 0.3.3 (UIFO size 3, 50 frequencies, topology 1491006541).

- **Workload.** Signal systems are 765 / 696 / 696 wide, the carrier system is 296 wide, and each design is solved at 50 frequencies.
- **Profile, A100, value_and_grad at batch 8.** It takes 0.84 s, does 32 GFLOP, moves 274 GB of data and needs 25.9 GB of temporary memory. That is 0.12 FLOP per byte, so the call is memory-bound. The value pass alone takes 0.82 s.
  Source: `sb/bench/prof-a100/profile.json`.
- **Cause.**
  - `vmap(lax.switch)` over 19 component functions evaluates every branch: 632,700 component evaluations where 24,823 are needed.
  - Dense complex128 LU factorisations of the 765/696-wide systems run at all 50 frequencies, and the adjoint system is factorised again.
  - The 765 × 766 matrix is rebuilt densely for every frequency.

## 2. The fast exact backend

The changes:
- each component function is evaluated only on its own matrix entries;
- the matrix is kept as fixed entries plus about 1.8k changing ones;
- an exact elimination of uncoupled unit-diagonal rows shrinks the core from 765 to 396;
- the core is factorised once with a static-pattern sparse LU, ordered once per topology (2–2.5 % fill, 1,600–2,900× fewer multiply-adds than dense LU);
- that one LU serves the signal, adjoint and noise solves;
- complex gathers go through f64 views;
- iterative refinement is applied to the carrier solve (3 steps) and the core solves (2 steps), with a dense pivoted-LU fallback selected by a health screen.

## 3. Exactness

`fastsim3/README.md` and `results_parity_*`.

- **CPU, 75 topologies and 196 points, including 31 real deep designs.** Compared with an iteratively refined reference, the default engine is within:
  - random points: 2e-16 in loss, 2e-14 in gradient;
  - near-bound points: 5e-15 in loss, 4.5e-11 in gradient;
  - deep designs: 1.8e-10 in loss, 1.2e-7 in gradient. That is below the float64 conditioning floor at those points, 2.3e-6 in loss and 2.3e-3 in gradient.
- **Feasibility never differed.**
- **GPU (A100), 55 topologies plus 209 real deep designs, 6 shards.** 371 checks with 0 failures; the dense fallback is within 6e-9 of the refined reference in loss. Shard 1 wrote no summary, but its 57 checks were clean.
- **Accuracy issue in the reference.** Plain differometor loses up to **1.5e-3 relative loss and 6.9e-2 relative gradient** at near-resonance (saturated) points.
  - Cause: dark-port carrier amplitudes are about 1e-18 of the largest, and a plain LU returns them with O(1) relative error even though the matrix is well-conditioned (cond ≈ 90).
  - A double-double "truth" check (`fastsim3/truth.py`, `carrier_truth.py`) confirms the refined result.
  - On random points the reference is off by up to 7.4e-10 in loss and 2.4e-7 in gradient.

## 4. Speed and memory (H100, value_and_grad, designs/s; `fastsim3/results_bench_fast.json`, job 479903)

| Engine | Batch 8 | Batch 32 |
|---|---|---|
| differometor (reference) | 15.8 | out of memory (needs 100.6 GB) |
| fast, no refinement | 323 | 511 |
| fast, carrier refinement | 252 | 443 |
| **fast, default (carrier + core refinement)** | **204** | **334** |
| fast, dense fallback | 72 | 103 |

Temporary memory at batch 1 falls from 3.36 GB to 0.09 GB. Throughput at full accuracy is about **13× (batch 8) to 21× (batch 32, against the reference's best batch)** that of the reference.

In real 4-hour optimiser runs the evaluation count rose from about 180–200k to **820k–1.04M** on H100, a factor of about 5. The optimiser's own overhead caps the realised factor below the kernel speed-up.

## 5. What the speed buys: same method, same topologies, same seeds

Method: S2fT (the final competition package) run unchanged through `make_fast_objective`, a genuine dfbench Objective with the fast core swapped in. Topologies: the 10 official Round 3 cases with their official optimizer seeds, on H100, 4-hour budget.

| Engine | Mean over 10 cases | Evaluations per run |
|---|---|---|
| differometor (Ferranti r3s2ft-*) | −0.419 | 180–200k |
| fast engine (Ferranti fr3-c*-o) | **−0.497** | 820k–1.04M |

- **Paired difference:** −0.079 (SE 0.022), fast better on 9 of 10 cases, by up to 0.19 (case 1: −0.407 → −0.595; case 8: −0.391 → −0.563).
- **Self-checks:** on 3 runs, 8 logged batches each were replayed through differometor and agree within the conditioning floor.
- **More seeds, A100, fast engine:** S2fT −0.486 (seed 2026101701) and −0.509 (2026101702).
- **Doubled population** (32 chains, seed 2026101701): −0.501, which is −0.015 against the same seed with 16 chains.
- **Best of the 4 fast runs per case:** mean **−0.552**, below rank 1's Round 3 mean of −0.540; better than rank 1 on 4 of 10 cases. This is an upper-bound indicator, not a single-run score.
- **Reference points on these Round 3 cases:** rank 1 −0.540, rank 2 −0.444, rank 3 −0.238.

**Lesson that revises earlier guidance.** The earlier conclusion that post-commit steps buy about 0–0.01 per doubling was based on a 1.5–2× step difference (H100 vs A100). At about 5× more evaluations the unchanged method gains about 0.08 per run. Throughput is a first-order lever once it changes by a large factor. The record process across a few runs per topology then reaches rank-1 depth.

## 6. Caveats

- Only size-3 UIFO problems with 50 frequencies are verified. Other differometor setups are untested.
- The competition rules forbid our own simulator in submissions (all evaluation through the Objective), so none of this changes the submitted result. It changes what the method family can reach and what the benchmark could offer.
- Best-of-N numbers are not comparable to single-run leaderboard scores.
