# O3 quantum-optics graph transfer testbed: predeclared protocol (October 20, 2026)

Written before any archive or test-campaign result. Runs so far: the PyTheus parity check, a
difficulty calibration on archive-range instances (to pick the vertex count, budget and
threshold), and CPU smoke runs at 20k evaluations with a 6-instance archive on test index 0
and on archive instances. Those runs are excluded from every reported number. Context:
[transfer testbeds](2026-10-19-transfer-testbeds.md), row O3. Code: `lab/transfer/o3_pytheus/`.

## Question

Does the pipeline (archive of solved instances → donor transfer → prior-ranked successive-halving
audition → parallel Adam refinement) transfer to Krenn-lineage quantum-optics experiment design,
a family with a different vocabulary (graph edges = photon-pair sources) from UIFO?

## Family and simulator

- PyTheus (pytheusQ 1.2.21) state-creation objective, post-selected, real weights, no ancillas:
  vertices = photon paths, edge (i, j, ci, cj) = a pair source emitting mode ci into path i and cj
  into path j, weight in [−1, 1] (PyTheus bounds). The graph state is the sum over perfect
  matchings; fidelity F = |⟨t|ψ⟩|² / (⟨t|t⟩⟨ψ|ψ⟩). This is the standard Theseus four-fold
  post-selection model: higher-order emissions are ignored, as in PyTheus' `fidelity` loss.
- Reimplemented in JAX (`objective.py`, memoised perfect-matching recursion, float64), installed
  in `.venv-o3` with jax 0.10.2. Parity gate passed before this protocol
  (`evidence/parity.json`): max |loss_JAX − loss_PyTheus| = 4.4e-16 over 14 (n, d, target)
  cases with n ≤ 8, JAX gradients within 6e-11 of central differences of the PyTheus loss,
  no nonfinite gradient entries.
- **Vocabulary**: complete graph, n = 8 vertices, local dimension d = 3: 252 edge weights, the same
  edge keys for every instance, so donors transplant by edge key (identity map). Chosen by the
  calibration: n = 6 (d = 3) and n = 8 (d = 2) were solved by cold start within ~200 evaluations;
  n = 8, d = 3 left single random chains stuck at F = 0.95–0.99 on 2 of 4 calibration targets.
- **Instance** = target state. Planted family: the normalised state of a hidden sparse graph made
  of k random coloured perfect matchings with weights ±U(0.5, 1), k alternating 3, 4, targets
  with fewer than 3 kets skipped. Calibration on archive-range seeds (4 parallel cold chains,
  100k evaluations): k = 6 and 8 locked at F ≥ 0.999 in 12/12 runs within ~900 evaluations, so
  they were dropped; k = 3, 4 locked in 17/20 runs, with the misses concentrated on two targets
  (best F 0.83–0.98, one target stuck at 0.94391 for cold and restarts alike). F = 1 is reachable by construction; the hidden graph is
  never given to any arm. Archive specs use seeds from 0, test specs from 100000
  (`instances.py`); no test target equals an archive target (checked).
- **Lock** = best F ≥ 0.999 within the budget (primary threshold). Secondary thresholds 0.99 and
  0.9999 are read from the same curves.

## Arms (equal evaluation budget)

One evaluation = one candidate's loss (value or value+gradient). Prior scoring and audition
count against the budget. Adam, lr 0.02, projected onto [−1, 1] after each step.

| Arm | Start pool | Selection |
|---|---|---|
| cold | 4 random starts U(−1, 1) (PyTheus initialiser) | none, budget split evenly |
| restarts | 48 random starts | score all, top 16 → successive halving (100, 200 steps) → refine top 4 |
| library | 48 archive donors (F ≥ 0.99), random order if more | same pipeline |
| shuffled | the same donors, each donor's values permuted among edges of the same colour pair (ci, cj) across vertex pairs | same pipeline |

Every pool candidate (restarts, library, shuffled) receives N(0, 0.02) jitter, then clipping.
The shuffled control keeps each donor's weight histogram per colour pair and destroys the
vertex-pair structure. Donors whose spec equals the test spec are excluded (none expected).

Budget: **B = 100,000 evaluations per run.** Test grid: **24 test instances × 4 arms × 5 optimizer
seeds (0–4) = 480 runs**, paired by (instance, seed). Archive: 48 instances, one `restarts` run
each at B = 200,000, stop at F ≥ 0.99999, optimizer seed 7,000,000 + index, all stored
including misses; the library uses those with F ≥ 0.99.

## Metrics (fixed now)

Primary, per arm, pooled over the 120 (instance, seed) pairs:

1. **Lock rate** at F ≥ 0.999 within B.
2. **Evaluations to lock**, unlocked runs censored at B. Median and the paired difference against
   cold on the same (instance, seed). Wall-clock seconds to lock (compile excluded) reported
   alongside; evaluations are the primary unit because batch shapes differ by stage.

Secondary: best F at B; the 0.99 and 0.9999 lock rates; prior-score and audition-end fidelity
(does the library start closer?); per-k breakdown (k = 3, 4).

Risk stated in advance: the calibrated cold lock rate (≈ 0.85) is close to the 0.9 cutoff
below, so the lock-rate reading may be uninformative and evaluations-to-lock then carries the test.
The pipeline arms pay 48 prior evaluations plus a 1,600-evaluation first audition round before
refinement, so on easy targets they lock later than cold unless the start pool is already close.

## Decision rule (predeclared; same structure as O2)

Transfer is **supported** only if all hold:

1. library lock rate exceeds cold by ≥ 0.15 absolute, or library median evaluations-to-lock is
   ≤ 0.5 × cold's with lock rate not lower;
2. a paired sign test (library vs cold, censored evaluations-to-lock, ties dropped) gives
   p < 0.05 over the 120 pairs;
3. shuffled shows **no comparable gain**: its improvement over cold on the same metric is at most
   half the library's, and library beats shuffled in the paired test (p < 0.05);
4. library also beats restarts on the same metric (otherwise the gain is the audition, not donors).

If (1) and (2) hold but (3) fails: report "donor weight statistics help", not transfer. If
library and restarts tie: report "audition/multi-start helps". If cold locks almost everywhere
(≥ 0.9) the family is single-basin at this size and cannot show transfer; report that. If no arm
locks on most instances, the budget is too small; report that and do not read transfer.

## Fidelity gate for designs (before any lock or depth claim)

Every result stores an inspection of the best design (`inspect_design.py`): support size at
|w| > 1e-3, dynamic range, edges saturated at |w| = 1, fidelity after pruning to that support,
mean and minimum F under 1 % multiplicative weight noise, and PyTheus' own fidelity of the pruned
graph (its perfect-matching enumeration, independent of the JAX recursion). The headline lock uses
the unpruned JAX fidelity; the pruned-lock rate (pruned PyTheus F ≥ 0.999) is reported per arm
alongside. If pruned survival differs between arms by > 0.2, the comparison is re-read on pruned
locks. A JAX/PyTheus disagreement above 1e-9 on any pruned design voids that run.

## Not in scope here

Archive-size curve (0, 8, 24, 48 donors), symmetry-augmented libraries (vertex permutations and
per-vertex colour relabelling map solved instances to new targets exactly), complex weights,
heralded/ancilla setups and named states (GHZ, W, Dicke) as a test panel. Follow-ups only if the
primary reading is informative.

## Compute

CPU-only (batches of 4–48 states of 3⁸ amplitudes; GPU launch overhead dominates). Command lines
and the estimate: `lab/transfer/o3_pytheus/jobs.txt`.
