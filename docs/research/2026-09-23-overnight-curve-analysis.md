# Complete overnight improvement curves

Extracted September 23, 2026. Every strict incumbent improvement is retained in the
[source-bound scalar packet](evidence/2026-09-23-complete-incumbent-curves.json).
Remote extraction verified result/curve/event hashes, exact allocation identities,
scored origins, feasible endpoints and evaluation counts. Only scalar JSON was
transferred (4,003,143 bytes including redundant manifest metadata; reduced packet
126,777 bytes). No evaluation arrays were downloaded. Full local replay and
accounting closure remain pending; these are reused A100 development cases.

Lower is better. N is native; U is fixed proposals plus Adam. Neither is the
mixed-clock submission 213: a new schedule must include that separate comparator
where available or explicitly state its absence.

| Method/case | 5 min | 30 min | 60 min | 120 min | 180 min | 240 min | Last gain (min) |
|---|---:|---:|---:|---:|---:|---:|---:|
| N/423 | 0.527100 | 0.462378 | 0.447139 | 0.403145 | 0.367596 | 0.356683 | 238.02 |
| U/423 | 1.846510 | 0.527593 | 0.462334 | 0.120317 | -0.134810 | -0.206510 | 239.87 |
| N/424 | 0.416623 | 0.414463 | 0.258492 | 0.163463 | 0.155966 | 0.151675 | 239.50 |
| U/424 | 0.586417 | 0.413615 | 0.413522 | 0.407746 | 0.206020 | 0.187245 | 238.74 |
| RELAX/423 | 0.552549 | 0.485574 | 0.459483 | 0.435842 | 0.431772 | 0.430631 | 236.52 |
| RELAX/424 | 0.419371 | 0.368833 | 0.197748 | 0.182723 | 0.167685 | 0.158837 | 238.89 |
| EXCHANGE/424 | 0.411328 | 0.411328 | 0.411328 | 0.411328 | 0.387376 | 0.318798 | 239.85 |
| EXCHANGE/423 | 0.914792 | 0.498864 | 0.477479 | 0.463887 | 0.426323 | 0.402978 | 239.17 |
| SPG/423 | 2.011650 | 1.787041 | 1.787041 | 1.787041 | 1.787041 | 1.787041 | 20.32 |
| SPG/424 | 0.585551 | 0.580832 | 0.579580 | 0.554781 | 0.550001 | 0.547804 | 237.19 |
| MATURE/423 | 0.564106 | 0.489731 | 0.458703 | 0.440009 | 0.433997 | 0.431200 | 235.57 |
| MATURE/424 | 0.428196 | 0.421277 | 0.233727 | 0.192416 | 0.158349 | 0.156864 | 231.61 |

## Final paired effects

| Policy | Delta vs native 423/424 | Mean | Delta vs fixed 423/424 | Mean |
|---|---|---:|---|---:|
| RELAX | +0.073948 / +0.007162 | +0.040555 | +0.637141 / -0.028409 | +0.304366 |
| EXCHANGE | +0.046295 / +0.167123 | +0.106709 | +0.609488 / +0.131553 | +0.370520 |
| SPG | +1.430358 / +0.396129 | +0.913244 | +1.993551 / +0.360558 | +1.177055 |
| MATURE | +0.074517 / +0.005189 | +0.039853 | +0.637710 / -0.030381 | +0.303664 |

## Ordering and plateaus

Crossovers below use exact right-continuous incumbent curves at their recorded
scored seconds. Frequent tiny early switches are descriptive, not replicate evidence.
- U423: final change in ordering versus native at 74.827 min; remains ahead thereafter.
- RELAX424: final change in ordering versus native at 102.543 min; remains behind thereafter.
- MATURE424: final change in ordering versus native at 97.063 min; remains behind thereafter.
- EXCHANGE424: final change in ordering versus native at 30.290 min; remains behind thereafter.

## Mechanism observations and limits

- RELAX completed six/seven 512-sweep transition blocks and froze hopping near 120 min. Both cases still improved near four hours. This is not simply an early terminal plateau; accepted-trial causality requires retained-state replay.
- EXCHANGE completed 55/63 exchange decisions and 7,147/8,097 gradient sweeps. Decisions are not counts of successful swaps. Case 424 held its early incumbent through two hours and later resumed substantial progress; late progress still did not catch either final control.
- SPG accepted 4,506/58,400 (7.72%) trial slots on 423 and 3,291/66,304 (4.96%) on 424, despite five scheduled restarts each. SPG423 made no incumbent improvement after 20.319 min. SPG424 continued small improvements until 237.190 min. This supports investigating rejection and step scaling; it does not identify a physical cause or reject all constrained-coordinate methods.
- MATURE executed birth near 62 min and admission near 122 min, with at least one full hour of trial lifetime (3,600.65/3,601.56 seconds). It completed 7,212/8,092 sweeps. Its protection/admission events activated but did not beat native; offspring-specific attribution remains deferred to raw replay.
- Native and fixed remain complementary on this pair. Fixed423 is behind at one hour and ahead at two; RELAX424 illustrates the reverse. No early-loss elimination rule is justified by these traces.
- No new method dominates native or fixed across both cases. Different update/noise/state policies and numerical trajectories confound single-component explanations. A new test should discriminate a new hypothesis, include robust controls and retain full four-hour arms.

The frozen raw files override this derived summary. Event traces establish activation,
not counterfactual benefit, kernel timing or a measured optical landscape.
