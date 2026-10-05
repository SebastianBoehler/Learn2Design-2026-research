# October 3 morning results and submitted timetable

This is the09:47 morning snapshot. [Noon results](noon-results.md) supersede its
running-stage state and incomplete repeat pair. Repeat timing estimates below
were corrected after discovering a double-applied Berlin UTC offset.

Verified at October 3, 09:47:49 Berlin. All four W1 GPU allocations and CPU
manager2937158 are RUNNING. Future CPU managers2937159/2937160/2937161 are
PENDING with October4/5/6 midnight eligibility. All five own qualifications pass.
Four full science arms have completed; the allocations continue to later stages.
[Exact scheduler and stage observation](../../../run_data/october3-20261003/observations/heartbeat-20261003T0748.json).

## Complete four-hour results

L1 topology517768070/baseca1c46456dbe88826ec32d86f3c066ff5e72dde5c62d71f2239077b70461eaf9.
Lower feasible loss is better. All initial arms use optimizer seed303001.

| Completed arm | Optimizer seed | Feasible endpoint | Actual participant return, Berlin |
|---|---:|---:|---|
| N — current submission | 303001 | **−0.0304064000** | October3 07:42:52 |
| SGR — exact repaired candidate | 303001 | 0.1548275672 | October3 07:43:06 |
| NP — no-probe control | 303001 | 0.1154975687 | October3 07:48:37 |
| N — separate repeat | 403001 | 0.0950825281 | October3 08:03:08 |

The140 result/runtime/trace/checkpoint/method-state/driver files total76,290,963
bytes and hash-match their remote counterparts. All nine completed stages
(five qualifications, four science arms) reproduce exactly under their own
frozen validator locally, with zero new Objective evaluations. The complete
158-file execution-source closure is retained separately at retained-v3.
[Retention and own-validator receipt](../../../run_data/october3-20261003/retention-20261003T0748/receipt.json).
[Reconstructed comparison](../../../run_data/october3-20261003/morning-analysis-20261003T0748.json).

N wins the first complete initial-seed case: SGR−N=+0.1852339672,
NP−N=+0.1459039687. SGR also loses to NP by0.0393299986 here. This differs
from SGR's two favorable fresh cases on October2; superiority is not universal.
One new topology cannot establish a population mean or reject SGR's family.
N's second seed is0.1254889281 worse than its initial result. Seed and allocation
both changed, so this is observed run variation rather than isolated seed causality.
SGR's matched repeat is still running and the repeat-pair comparison is incomplete.

SGR recorded5models,4physical trials,0accepted proposals and163.534scored seconds
of probe work. These counts do not establish that probes caused its loss.
The three initial arms' final bests arrived48.4/22.6/8.3seconds before budget end;
the repeat's best arrived19.4seconds before end. Preserve the full horizons.

**Keep the approved schedule.** The decisive evidence is broader fresh-case
replication and paired repeats. This first result strengthens their information
value; it does not justify changing methods, cancelling work or adding spend.

## Current and future timing

All times below use Europe/Berlin. Today N/SGR/NP run L2; their four-hour clocks
reach their horizons around11:47–11:53. The repeat lane runs SGR on L1 and reaches
its horizon around12:07. These are projections from recorded scored starts,
not guaranteed completion or validation times.

Healthy primary lanes should finish L3 around15:52–16:00 and L4 around19:57–20:05
if subsequent preparation resembles the observed4–5min. The repeat stream then
runs SGR(L2), N(L2), projecting final return around20:17. Actual Slurm allocation
limits end N/SGR at22:44:16/22:44:22, NP22:49:44 and repeats23:14:55 on October3.

| Wave | Exact submitted CPU manager | Earliest eligibility | Frozen validation deadline |
|---|---:|---|---|
| W1 | 2937158, RUNNING | October3 02:00; actual GPU starts03:24–03:30 | October4 06:00 |
| W2 | 2937159, PENDING | October4 00:00 | October5 10:00 |
| W3 | 2937160, PENDING | October5 00:00 | October6 14:00 |
| W4 | 2937161, PENDING | October6 00:00 | October7 23:14:59 |

Four CPU managers are durably submitted. Only W1's GPU jobs are currently
submitted/allocated. Each later manager admits its own GPU jobs after all prior
lanes pass full scientific validation and exact terminal accounting, then its own
infrastructure gate. Eligibility is fixed; scheduler start times are not guaranteed.
If allocated promptly, each wave fits within19h45, and W4 could finish on October6
even though the authorized deadline is October7. Delay allowance is not mandatory
idle time or additional experiment authority. A failure blocks later GPU admission;
healthy released siblings finish. Latest-start rules deny incomplete horizons.

Each wave contains12initial arms (N/SGR/NP ×4fresh topologies) and4paired-repeat
arms: N(case1),SGR(case1),SGR(case2),N(case2). Slot mapping rotates. Total64full
arms/16distinct fresh topologies, max4GPUs, approved ceiling311.266667GPUh.
Final45min is reserved for retention; authorization ends October7 23:59:59.
[Frozen schedule, role rotation and limits](schedule.md).
