# F2 result: donor transfer is supported on the synthetic market with a planted optimum (October 21, 2026)

Protocol and predeclared rule: [F2 protocol](2026-10-20-f2-market-protocol.md). Code: `lab/transfer/f2_market/`.
Raw: `lab/transfer/f2_market/data/primary/` (384 runs = 32 test instances × 4 arms × 3 seeds, budget 40k evaluations;
`summary.json`). Galvani V100 nodes, CPU JAX, Oct 20–21. **Deviation:** the archive has 54 of the planned 64 instances
(stage-A shards hit their 3 h limit on V100 CPUs); the merge used the 54 completed instances.

| arm | lock rate | RMST (evaluations) | median skill | out-of-sample gap |
|---|---|---|---|---|
| cold start | 0.021 | 38,834 | 0.622 | −0.048 |
| donor library | **0.312** | **26,348** | **0.777** | −0.047 |
| random restarts | 0.073 | 35,865 | 0.698 | −0.052 |
| shuffled donors | 0.021 | 39,406 | 0.643 | −0.045 |

Contrasts (per instance, 95 % CI): donor − cold lock +0.292 [+0.146, +0.448], RMST −12,485 [−18,713, −6,696];
donor − restarts lock +0.240 [+0.094, +0.406]; shuffled − cold lock +0.000 [−0.042, +0.042]; donor − shuffled lock
+0.292 [+0.146, +0.458]; skill: donor beats cold on 32/32 instances, shuffled on 31/32.

**Reading by the rule: transfer is supported.** (1) lock gain +0.29 ≥ 0.15 with CI excluding 0 and lower RMST;
(2) donors beat restarts; (3) shuffled donors give no gain, so the effect is structural, not value marginals. The
in- vs out-of-sample gap is the same in every arm, so the gain is not overfitting. Landscape context: cold start locks
in 2 % of runs (rugged, multi-basin), in contrast with O3 quantum-optics graphs (84 %, no transfer) — consistent with
the hypothesis that transfer gain is predicted by how rarely cold start finds the good basin.
