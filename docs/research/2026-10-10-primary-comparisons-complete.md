# October10: complete primary library and MAL5 comparisons

Observed **06:39 CEST (Berlin), October10,2026**. Both primary comparisons
are complete and validated. MAL4-v4 loses to MAL4 by **+0.0982133820** mean loss
on all eight panel8 topologies; four improve and four worsen. Every mean obtained
by omitting one topology still favors MAL4. Do not promote library v4 for MAL4
from the earlier partial results or from the different MAL3 comparison.

MAL5 beats MAL4-v4 by **−0.0628828142** across all16 matching contexts,
12/16 better. However, its direct comparison with recommended MAL4 remains
only **−0.0206646717** on eight contexts,6/8 better, and omission of one topology
reverses that mean. Keep MAL4 as the recommendation and submission449 current.
MAL5 is a plausible alternative; these results do not establish robust superiority
across fresh MAL4 cohorts or official H100 evaluation.

## Complete primary evidence

Lower loss is better. Each topology has equal weight; no failed loss is imputed.
Panel8 uses optimizer20261014; panel9 uses20261015. All scored budgets are14400s.

| Candidate minus control | Complete / planned | Mean difference | Better cases | One-topology omission range |
|---|---:|---:|---:|---:|
| MAL4-v4 − MAL4, panel8 | 8/8 | +0.0982133820 | 4/8 | +0.0420073337 to +0.1495980558 |
| MAL5 − MAL4-v4, panel8 | 8/8 | −0.1188780537 | 8/8 | −0.1354473188 to −0.0757204192 |
| MAL5 − MAL4-v4, panel9 | 8/8 | −0.0068875747 | 4/8 | −0.0306502670 to +0.0089389057 |
| MAL5 − MAL4-v4, combined | 16/16 | −0.0628828142 | 12/16 | −0.0777050866 to −0.0390095688 |
| MAL5 − MAL4, panel8 | 8/8 | −0.0206646717 | 6/8 | −0.0744050311 to +0.0156370876 |

These omission ranges are sensitivity checks, not confidence intervals.
The panel8 library mean losses are MAL4−0.1242037748 and v4−0.0259903928.
The full library panel has zero missing endpoints: two successful originals and
six qualified registered replacements. Its six failed parents remain explicit.
Combined MAL5-v4 contains all16 MAL5 originals, ten v4 originals and six v4
replacements. Controller timeouts remain separate failures, not successful outcomes.

The three final panel8 v4 arms resolve the earlier missing comparisons:

| Topology | V4 job | V4 endpoint | Matching MAL4 job | V4−MAL4 | MAL5−v4 |
|---|---:|---:|---:|---:|---:|
| 1171731913 | 2952639 | +0.2930082002 | 2951692 | +0.4916557207 | −0.1361378768 |
| 1562310386 | 2952636 | −0.3630727071 | 2951694 | −0.0654207222 | −0.0028931983 |
| 1649665822 | 2952635 | +0.1624750179 | 2951695 | +0.0493545554 | −0.0582001165 |

On the identical complete panel8, the arithmetic is explicit:
**+0.0982133820 library change −0.1188780537 MAL5 change = −0.0206646717 net**
versus MAL4. Much of MAL5's gain against v4 therefore compensates for v4's
regression on this panel. This decomposition is a full-policy comparison;
it does not isolate donor identity or prove an independent causal search effect.
Panel9's near-tie also prevents treating the combined gain as uniform improvement.

## Complete exact449 comparisons

MAL5−exact449 is complete **16/16**,mean **−0.2696174791**,14/16 better;
one-topology omission means−0.2942000620 to−0.2218135432.
The final control2952643 on T1032896791@20261015 completed06:38:10,
loss+0.2908160380; matching MAL5 gains−0.0629928945. Zero endpoints remain missing.
The two recovered exact449 controls are2952640 on T1760850142,loss+0.3516340511,
and2952641 on T1768802637,loss+0.3595302443.
MAL5 gains−0.7348210761 and−0.9866765174 against them respectively.

V4−exact449 on complete panel8 is−0.0748746757,6/8 better;
on panel9 it is8/8,mean−0.3385946541,6/8 better,zero missing controls.
Combined v4−449 is−0.2067346649 on16/16,12/16 better.
These comparisons do not replace the direct library contrast against MAL4.
The eight-context MAL4−449 baseline remains−0.1730880577,6/8 better.
Do not compare MAL5's16-case mean with MAL4's different24-case historical mean
as if they measured the same cohort; the direct shared panel remains decisive.
No four-hour reference is inferred from the long jobs, and no leaderboard rank
or official hardware qualification is inferred from these A100 results.

## Recovery receipts and scientific limits

Nine additional replacements now validate: six v4 and three exact449, including
three panel7 v4 references outside the primary cohorts. Full frozen identities,
failed-parent lineage, source/script/package command, CUDA allocation, separate
seeds,14400s budget, feasible curves and local receipt hashes pass.
All14 replacements and74 original science endpoints validate: **88 total**.
Each replacement is used once; no best-of-retry selection or loss imputation.
All42 original source hashes and prior durable receipts remain unchanged.

Initial readback preceded final controller receipts for2952641/2952642.
Read-only reobservation retrieved the real terminal/success outcomes and their
hashes. No raw file was overwritten and no controller success was synthesized.
All17 affected completed x15 workers retain separate observer accounting closures;
19 known controller timeouts and14 original worker failures remain preserved.
CPU-only manager2952629 completed06:38:32,exit0:0. Its result, terminal and
successful controller receipts hash-check against its exact frozen identity and
manifest; all14 child task/parent mappings and controller returncodes validate.
There is no new failure or scheduler mutation.

First feasible loss≤0.35 appeared at4084.67 scored seconds on T1171731913,
1664.61 on T1562310386 and3215.82 on T1649665822. Their final bests occur at
14203.47,14356.93 and14263.34s. T156's capped audition completed1/3 rungs
but still reached a deep endpoint; rung completion and audition merit are not
substitutes for full-budget loss. Retained key phases and final80 phase entries
cannot recover missing full candidate-batch history. Future experiments should
save complete history; these frozen workers remain unchanged.

Retrospective: enlarging the library helped MAL3 on x13 but worsened MAL4 on
x14. Selection, search cost and later optimization interact; more candidates do
not guarantee a better policy. MAL5 restores much of the loss against v4 here,
but a weak reference can make that restoration look like a larger advance.
Use matched full-budget controls and retained candidate history to separate those
questions before changing the recommendation.

## Remaining timetable

All14 replacements and their CPU-only manager are complete and validated.
Original95:77complete,14 preserved worker failures and four long workers RUNNING.
None are queued. Estimated results, **October10 Berlin time**, from actual starts:

| Workers | Purpose | Estimated results, October10 Berlin |
|---|---|---|
| 2951815/2951816 | Eight-hour MAL5X diagnostics | Around09:05 |
| 2951817/2951818 | Twelve-hour MAL4-v4 harvest | 13:14–13:19 |

Long jobs retain normal priority and cn213 exclusions. Their endpoints require
separate8/12-hour budget/curve/source validation and never enter four-hour
performance aggregates. A finite tested-pool miss does not prove physical impossibility.
Submission449 remains current; no upload or push occurred.

Full raw receipt identities and paired endpoints:
`.journal/claude-continuation-20261009/primary-comparisons-complete-20261010T043924377671Z.json`
and `recovery/check-results-20261010T043924377671Z.json` beneath that journal.
Raw replacements remain in
`run_data/policies-20261007/raw/claude-recovery-20261009-1838/tasks/`.
