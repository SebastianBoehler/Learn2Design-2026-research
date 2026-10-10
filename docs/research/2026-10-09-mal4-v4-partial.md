# October 9: first matched MAL4 library-v4 endpoints

Observed **22:32 CEST (Berlin), October 9, 2026**. All five surviving original
x14 MAL4-v4 science workers completed successfully. Two belong to fresh panel 8
and have matched MAL4 controls; three belong to panel 7 and require separate
interpretation. Full result, terminal and controller receipts were retrieved and
validated. No replacement endpoint is available at this cutoff.

## Decision and incomplete coverage

**MAL4-v4 loses both completed panel-8 comparisons.** Its mean loss increases
by **+0.3876741466** versus MAL4. This is a substantial warning against assuming
the enlarged library improves MAL4. Keep MAL4 as the scientific recommendation;
submission **449 stays current**. No upload is authorized or performed.

Only **2/8 planned matched contexts** are complete. The other six v4 originals
failed on cn213, retain missing endpoints, and have queued registered replacements.
These two survivors are not a representative random subsample: availability
depends on scheduler placement and failure. Do not extrapolate their mean to
all eight topologies, declare the entire v4 policy inferior, or forecast a rank.
MAL5 versus MAL4-v4 remains **0/16 complete**, with all 16 contrasts unresolved.

## Matched four-hour endpoints

Optimizer seed **20261014**, equal topology weighting, lower loss is better.

| Topology | MAL4 job | MAL4-v4 job | MAL4 loss | MAL4-v4 loss | v4 − MAL4 |
|---|---:|---:|---:|---:|---:|
| 321114008 | 2951697 | 2951712 | -0.481961625 | -0.099803285 | +0.382158340 |
| 375474331 | 2951699 | 2951713 | -0.370181328 | +0.023008625 | +0.393189953 |

Mean losses: MAL4 **−0.4260714764**, MAL4-v4 **−0.0383973297**.
The exact449 controls on these same two contexts average **−0.0992887239**;
MAL4-v4 is worse than them by **+0.0608913942**. This comparison uses the same
contexts, rather than comparing the partial v4 mean against the full MAL4 panel.
Both v4 best times are late: **14,274.989231** and **14,374.843394** scored seconds.
Jobs completed at **22:20:38** and **22:20:46**, respectively, both exit **0:0**.

The frozen logs report v4 audition costs of **1,699/1,768 seconds**, versus
MAL4's **1,627/1,692 seconds**. Selected slot lists differ, and logged best audition
merits are slightly worse with v4 (0.480 versus 0.473; 0.426 versus 0.407).
Candidate-library counts are 166 versus 145. These observations are consistent
with changed selected starts and less refinement time. They do not isolate the
cause: survivor selection, wall-clock schedules and runtime differences also
affect the complete policy. Do not infer that more donors guarantee a better
audition or that the extra 72–76 seconds alone explain the endpoint losses.

The full curves reinforce the need for endpoint confirmation. On T375474331,
v4 is slightly better at 60 minutes (+0.381282 versus +0.384073), but loses by
0.393190 at four hours. Evaluation counts are similar: 118,600 versus 118,708.
On T321114008 the counts are 124,200 versus 124,076, yet endpoints differ greatly.

## Separate panel-7 references

At optimizer seed **20261013**, MAL4-v4 losses on T1887827596, T2058859115 and
T415253520 are **−0.1541120784, +0.1506644021, +0.0884034638**. Their differences
against matched x13 MAL3-v4 are **+0.0055548052, +0.1311284746, −0.0817259368**.
This changes the optimizer policy at the same library version. There is no
matched MAL4-v3 arm on these contexts. Keep these three references outside the
primary panel-8 library comparison; they cannot attribute a v4-library effect.

## Source identity and validation

The executed MAL4 and MAL4-v4 modules have the same SHA256:
`5377ee6f02a45cec3abe64caad0cbc77125619e43bf42625d8722f5e6fdfdc22`.
Library SHA256s differ: MAL4
`23dc809717e1d1e475b4818de46ca09104e6eaddefeee7ebcf2094e5085c24f7`;
v4 `5636975e93075938dee0ccc902245efeca9e108720bb0df90c64e8f82dd51ecf`.
Frozen x14 source SHA256:
`ee05bc8da8038001e2f9ec2a8734d86addb5b80285b45405b9d67bbedfdbcaa5`.
Exact449 source and submitted ZIP identity remain in
`submissions/current/manifest.json`.

Raw lives under `run_data/policies-20261007/raw/r3diag-x14-20261009/tasks/`,
in the exact task directories named by the table's topology, arm and optimizer
seed. Validation checks hashes, source/script/nonce/job identity, successful
terminal/controller outcomes, actual seeds, 14,400-second budgets, finite timely
feasible curves and their minimum endpoint losses. Original frozen workers lack
the newer replacement runtime-admission probe; A100 results do not qualify H100.
Per-task identities and endpoint hashes are retained in
`.journal/claude-continuation-20261009/check-current-20261009T203235158277Z.json`;
partial metrics in `x14-v4-partial-verdict-20261009T203235.json` beside it.

Original job counts: **48 completed, 20 running, 14 failed, 13 pending**.
All 14 replacements remain queued; CPU-only manager2952629 runs. All 33 active
protected originals still exclude cn213. No new failures or scheduler changes.
The eight-hour x16 diagnostic and twelve-hour x17 harvest remain separate from
four-hour comparisons. Preserve original failure lineage and use each eventual
replacement once, without best-of-retry selection or loss imputation.
