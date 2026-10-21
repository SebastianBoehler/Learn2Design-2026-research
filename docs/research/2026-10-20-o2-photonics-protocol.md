# O2 photonics transfer testbed: predeclared protocol (October 20, 2026)

Written before any archive or test-instance result. The only runs so far are a pilot on the
reserved calibration instance (1270/1290 nm), used to set the step size, binarisation schedule and
budget, plus CPU smoke tests with tiny budgets. Testbed context:
[transfer testbeds](2026-10-19-transfer-testbeds.md), row O2. Code: `lab/transfer/o2_photonics/`.

## Question

Does the pipeline (archive of solved instances → donor transfer → prior-ranked successive-halving
audition → parallel Adam refinement) transfer to a second optics family whose vocabulary is pixels
and dielectric, not UIFO components?

## Family and simulator

- invrs-gym 1.6.2 `ceviche` wavelength demultiplexer (WDM), the lightweight geometry: a 3.2 × 3.2 µm
  silicon (ε = 12.25) design region in oxide (ε = 2.25) on a 40 nm grid (80 × 80 design pixels),
  ceviche 2D FDFD, adjoint gradients through agjax. Installed in `.venv-o2` (jax 0.10.2), separate
  from `.venv`.
- **Instance** = channel pair (λ1, λ2): λ1 must exit port 2 and λ2 port 3, with the invrs-gym
  window: ≥ −3 dB in the target port, ≤ −20 dB back-reflection and crosstalk, at both wavelengths.
- **Lock** = the *binarised* design meets the window (invrs `eval_metric ≥ 0`). Grey designs do
  not count. The fixed threshold is therefore `eval_metric = 0`, the spec boundary.
- Instance lists are frozen in `instances.py`: 24 archive pairs and 8 test pairs drawn once with
  seed 20261020 from λ1 ∈ 1230…1350 nm, |λ1 − λ2| ∈ {20, 30, 40, 60} nm, both orders. No test
  pair appears in the archive in either order.
- Design parametrisation (all arms): latent θ → sigmoid → Gaussian blur (σ = 1 px) → tanh
  projection (η = 0.5, β ramped 4 → 48 geometrically, reaching 48 at 60 % of a chain's nominal
  length, then held) → invrs border pixels. Adam, lr 0.1. There is no hard length-scale constraint, so results are not invrs leaderboard entries.

## Arms (equal evaluation budget)

One evaluation is one simulation call: value+gradient, or a forward-only check of the binarised
design (every 5 Adam steps). Audition evaluations count against the budget.

| Arm | Start pool | Selection |
|---|---|---|
| cold | `parallel` = 4 grey starts (θ ~ 0.2·N(0,1)) | none, budget split evenly |
| restarts | 12 grey starts | successive halving: 12 → 6 by start design, → 4 after 40 Adam steps; refine the 4 |
| library | 12 prior-nearest donors from the mirror-augmented archive | same audition, refine top 4 |
| shuffled | the same 12 donors, free pixels permuted per donor | same audition, refine top 4 |

For a given seed the restarts pool contains the cold arm's 4 starts plus 8 more (common random
numbers). Prior = L1 distance of channel pairs. Mirror augmentation: a donor for (a, b) mirrored across the
input axis is a donor for (b, a); the mirror check in `fidelity.py` must confirm this exactly.
The shuffled library keeps each donor's identity, prior rank and fill fraction, destroying
spatial structure (same construction as the UIFO `shuffle_library.py` control).

Budget: **B = 4800 evaluations per run** (4 chains × 1200), the same for every arm; audition
costs about 300 of them. Test grid: 8 test instances × 4 arms × 5 optimizer seeds (0–4) = 160 runs.
Archive: 24 instances, one `restarts` run each at B = 4800, seed 1000, all stored including misses
(the library ranks by prior distance only; donors that missed the spec stay eligible).

Pilot basis (reserved instance only, `lab/transfer/o2_photonics/checks/pilot1.txt`, `pilot2.jsonl`):
single chains of 800 steps never locked (best −0.10); lr 0.1 beat 0.05 and an earlier β ramp beat a
late one; at 1200 steps 1 of 3 chains locked (702 evaluations), the others ended at −0.07 and −0.52.
So B = 4 × 1200 is expected to give cold start a lock rate strictly between 0 and 1.

## Metrics (fixed now)

Primary, per arm, pooled over the 40 (instance, seed) pairs:

1. **Lock rate**: fraction of runs whose binarised best meets the spec within B.
2. **Evaluations to lock** (and parallel rounds = evaluations / 4, the wall-clock proxy for four
   workers), runs without a lock censored at B. Summarised as the median and as the paired
   difference against cold on the same (instance, seed).

Secondary: best `eval_metric` at B; elapsed seconds; the donor that produced the best design.

## Decision rule (predeclared)

Transfer is **supported** only if all hold:

1. library lock rate exceeds cold by ≥ 0.15 absolute, or library median evaluations-to-lock is
   ≤ 0.5 × cold's with lock rate not lower;
2. a paired sign test (library vs cold, censored evaluations-to-lock, ties dropped) gives
   p < 0.05 over the 40 pairs;
3. shuffled shows **no comparable gain**: its improvement over cold on the same metric is
   at most half the library's improvement, and library beats shuffled in the paired test
   (p < 0.05);
4. library also beats restarts on the same metric (otherwise the gain is audition, not donors).

If (1) and (2) hold but (3) fails: report "donor fill fraction or generic WDM statistics help",
not transfer. If library and restarts are tied: report "audition helps". If no arm reaches a lock
rate of 0.5, the budget is too small for the family; report that and do not read transfer.
`analyze.py` implements this decision rule as written.

## Fidelity gate (before any depth or lock claim)

`fidelity.py` on the archive designs: (a) gradients finite at random starts and the autodiff
directional derivative within 5 % of central finite differences; (b) mirror symmetry reproduces
transmissions with ports swapped to < 0.1 dB; (c) every locked design re-simulated at 20 nm and
10 nm. A lock that fails at 10 nm is reported as a grid lock. The headline lock rate uses the
40 nm grid (the optimisation grid, as in invrs-gym "lightweight"); the 10 nm survival rate per arm
is reported alongside. If survival differs strongly between arms (> 0.2), the comparison is
re-read on the 10 nm locks.

## Compute

ceviche solves with SciPy sparse LU on the CPU; GPUs do not accelerate it. Jobs run 8 worker
processes; see `lab/transfer/o2_photonics/jobs.txt` for command lines and the estimate.

## 20 nm rerun (predeclared 2026-10-22, before any 20 nm data)

The 40 nm campaign passed the transfer rule, but none of its 109 locked designs survives re-simulation at 10 nm
(grid locks; [result note](2026-10-21-o2-photonics-result.md)). The rerun asks whether transfer holds for designs
that are physical at the finer grid.

- **Changes.** Optimisation and lock check on the 20 nm grid (`--grid-nm 20`, 160 × 160 design pixels, ≈2.7 s per
  evaluation on one core vs 0.71 s at 40 nm), with a new archive solved at 20 nm by the same factory (same 24 archive
  instances, seed 1000). The runner refuses donors whose design grid differs from the target's.
- **Everything else is unchanged:** 8 test instances × 4 arms × 5 seeds, B = 4800, the same settings and the same
  decision rule (criteria 1–4 above).
- **Primary reading.** Lock rates on the 20 nm grid, plus 10 nm survival per arm (`analyze.py --fine`).
  - If 10 nm survival is ≥ 0.5 in the library arm, and survival does not differ between arms by more than 0.2, the
    20 nm verdict is a physical-transfer verdict.
  - If survival differs by more than 0.2, the rule is re-read on the 10 nm locks.
  - If no arm reaches a 20 nm lock rate of 0.5, report "budget too small at 20 nm" and do not read transfer.
- **Compute.** Galvani v100/2080 nodes (QoS gpunormal, separate from the A100 cap; the GPU stays idle). Archive: 3
  jobs × 8 workers. Tests: 16 jobs × 10 workers, after the archive. ≈25 h per wave, ≈4,300 CPU-core-hours. Nothing
  runs on the local machine.
