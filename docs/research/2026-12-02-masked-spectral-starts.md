# Masked spectral donor selection

The masked ranker found deeper endpoints than static source-loss ranking on two of four
held-out topology families. Its mean best feasible loss was 0.092 higher. It beat the
unmasked ranker on three cases and tied on one. The masked arm did not meet the pilot's
advancement rule.

The model was a 225-parameter network trained on 486 feasible atlas endpoints from 50
topology families. It used the shape of the donor's spectrum to predict the donor's
loss gap to its topology's best archived endpoint. The masked arm trained on full
spectra and spectra with one third hidden. It chose four whole donors per mask. The
unmasked ranker and static ranker used the same topology shortlist and transplant.
The lib-v5 comparator used the first 12 frozen transplants from the GM1 fresh check.
Fresh-3, fresh-4 and R4 quarter-turn families were excluded from the training and
atlas donor pool. The four test cases had already been used for GM1 research.

Each arm used 12 starts, 50 full-grid difo Adam updates per start, then 100 updates
on the four best starts. The dfbench reference rescored their saved endpoints.
All four endpoints in each arm were feasible. The arm comparison matches work in
gradient evaluations. Timings include compilation and concurrent local work.

| Case | Masked | Unmasked | Static | Lib-v5 | Masked − static | Power-share overlap vs static |
|---|---:|---:|---:|---:|---:|---:|
| f3-c2 | 0.083 | 0.108 | −0.265 | 0.384 | +0.348 | 0.000 |
| f3-c3 | −0.036 | 0.960 | 0.272 | 0.527 | −0.308 | 0.491 |
| f3-c4 | 0.403 | 0.403 | 0.530 | 0.667 | −0.127 | 0.000 |
| f3-c5 | 1.140 | 1.491 | 0.686 | 0.098 | +0.455 | 0.000 |

Paired mean changes for masked minus static, unmasked and lib-v5 were +0.092
[−0.218, +0.401], −0.343 [−0.753, −0.012] and −0.022 [−0.488, +0.706],
respectively. Intervals are descriptive bootstrap intervals over four topologies.
Both wins over static changed power routes by the overlap rule below 0.5. The
f3-c3 value of 0.491 is close to the cutoff. The pilot has no whole-policy
baseline repeat and measures only 150 updates.

Masking and the per-mask donor quotas changed together. The measured contrast
therefore applies to the combined policy. The model learned source-topology gap,
which is a proxy for the outcome of transferring the donor. A follow-up could
learn the actual gain after a target-side probe, using a fixed slot budget and
retaining strong static donors in both arms. A shared encoder could also predict
whether two probed starts reach the same endpoint route. Each head would need
labels that follow the same starting row through refinement.

Protocol, source, model weights, donor choices and exact per-case receipts are
retained locally under `.journal/2026-12-02-masked-starts/`.
