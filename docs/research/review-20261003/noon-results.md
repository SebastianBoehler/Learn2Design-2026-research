# October 3 noon results: two initial topologies and one paired repeat

This preserves the12:17 snapshot. [Afternoon results](afternoon-results.md)
supersede its running-stage state and incomplete initial-panel coverage.

Verified October 3, 2026 at **12:17:22 Europe/Berlin**. All four exact W1 GPU
allocations and CPU manager2937158 remain RUNNING. Future managers2937159,
2937160 and2937161 remain PENDING with October4/5/6 midnight eligibility.
All five qualifications and **eight complete four-hour science arms** validate.
No allocation or wave has closed. Keep the approved four-wave schedule.
[Exact source-bound observation](../../../run_data/october3-20261003/observations/heartbeat-20261003T1017.json).

## Complete initial-seed comparison

Lower feasible endpoint loss is better. Initial optimizer seeds303001/303002
are shared across N, exact SGR and NP within L1/L2 respectively. Repeat seeds
remain outside this initial comparison. No missing endpoint is imputed.

| Fresh topology | N — current submission | SGR — exact repaired candidate | NP — no-probe control |
|---|---:|---:|---:|
| L1, topology seed517768070 | **−0.0304064000** | 0.1548275672 | 0.1154975687 |
| L2, topology seed227491392 | 0.3959430272 | 0.3848623297 | **−0.0292754080** |
| Equal-topology mean, two cases | 0.1827683136 | 0.2698449485 | **0.0431110803** |

N wins L1; NP wins L2. SGR narrowly beats N on L2 by0.0110806975, but
NP beats N/SGR by0.4252184352/0.4141377377. NP's favorable two-case mean is
dominated by this L2 margin. Removing either topology changes the winner.
Two initial topologies do not establish a stable population ranking or justify
changing the frozen method mix. Retain broader fresh coverage and repeats.

| Newly completed full arm | Actual participant return, October3 Berlin |
|---|---|
| N(L2), optimizer seed303002 | 11:47:31 |
| SGR(L2), optimizer seed303002 | 11:47:38 |
| NP(L2), optimizer seed303002 | 11:53:12 |
| SGR(L1 repeat), optimizer seed403001 | 12:07:33 |

L2 base hash17c34050985a9f9ddd8052df298f38b8d133c0bdb968f5b4bb37c19e14af8cdd.
L1 base hashca1c46456dbe88826ec32d86f3c066ff5e72dde5c62d71f2239077b70461eaf9.
Source, exact package, topology/base, optimizer seed and own validator identities
are preserved in the [reconstruction](../../../run_data/october3-20261003/analysis-20261003T1017/analysis.json).

## Separate L1 paired repeat

| Optimizer seed on the same L1 base | N | SGR | SGR minus N |
|---|---:|---:|---:|
| Initial303001 | **−0.0304064000** | 0.1548275672 | +0.1852339672 |
| Paired repeat403001 | 0.0950825281 | **0.0732217109** | −0.0218608173 |
| Mean within L1 across both seeds | **0.0323380641** | 0.1140246391 | +0.0816865750 |

The repeat reverses the N/SGR ordering. Their two-seed L1 average still favors
N. These are two observations within one topology, not two additional independent
topologies. Allocation differences also remain, so variation does not isolate
seed causality. L2's paired repeat is incomplete; do not mix its missing pair
into an unbalanced cross-topology seed average.

Exact SGR accepted **zero proposals across all three complete science arms**.
L1 initial/L2 initial/L1 repeat recorded5models each,4/5/4physical trials and
163.534/156.179/166.390scored seconds of probe work. NP recorded no such work.
These whole-policy comparisons do not establish probe or insertion causality.
SGR's L2 best arrived0.831seconds before budget end; its L1 repeat best arrived
4.037seconds before end. The full horizon remains decision-relevant.

![Complete retained four-hour curves, initial and repeat streams distinguished](../../../run_data/october3-20261003/analysis-20261003T1017/complete-curves.png)

Curves contain each strict improvement of the feasible minimum within14,400
seconds, preserving steps and the final endpoint. All eight reconstructed curve
endpoints exactly match their own frozen validations. Initial and repeat curves
remain distinct. [Vector figure](../../../run_data/october3-20261003/analysis-20261003T1017/complete-curves.pdf).

## Corrected timetable and continued authority

The morning estimate accidentally added the Berlin UTC offset twice for the
repeat lane. Its L1 SGR horizon was around **12:07**, not14:07. Its projected
final repeat return is around **20:17**, not22:17. Those estimates are corrected
in the [morning timetable](morning-results.md); frozen Slurm limits did not change.

| Current arm | Recorded scored start, October3 Berlin | Projected full horizon |
|---|---|---|
| N(L3) | 11:51:54 | 15:51:54 |
| SGR(L3) | 11:52:08 | 15:52:08 |
| NP(L3) | 11:57:43 | 15:57:43 |
| SGR(L2 repeat) | 12:11:57 | 16:11:57 |

Projected horizons precede participant return and validation. Later preparation
can delay subsequent stages. Primary L4 returns remain estimated around19:57–20:05;
repeat N(L2) around20:17. Actual Slurm allocation limits remain N22:44:16,
SGR22:44:22, NP22:49:44 and repeat23:14:55 on October3. These are limits,
not guaranteed finish times. Later GPU allocations are conditional on exact
previous-wave scientific validation/terminal accounting, infrastructure and queue
resources. The four submitted CPU managers and complete bounds remain in the
[frozen schedule](schedule.md) and [submitted timetable](morning-results.md).

The newly retained67files total66,653,442bytes. Their remote/local hashes match;
all four new own frozen validations reproduce with **zero new Objective calls**.
Together with the morning snapshot,207result/driver files cover13validated stages
(five qualifications, eight science arms). The158-file immutable source closure
is separately retained at retained-v3. Reuse that source for local replay.
[New retention receipt](../../../run_data/october3-20261003/retention-20261003T1017/receipt.json).

No rescheduling, retry, replacement, added spend, cancellation, upload, source
edit, commit/push or cleanup occurred. Submitted366 remains unchanged. Authority
still ends October7 23:59:59Berlin, including45minutes for final retention.

Repository audit passed2119tests with three expected fixture warnings. Artifact,
doctor,20-campaign graph, compilation and diff checks pass. All original,
corrected and retained source manifests and submitted366 ZIP hash-match.
[Audit receipt](../../../run_data/october3-20261003/noon-audit-20261003T1023.json).
