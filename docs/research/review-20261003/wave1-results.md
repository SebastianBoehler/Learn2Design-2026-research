# October 3 W1: complete and retained

Verified October 3, 2026 at **20:17:18 Europe/Berlin**. All four W1 GPU lanes,
infrastructure and CPU manager are COMPLETED with exit0:0. All **16 full science
arms and five separate qualifications** reproduce locally under their own frozen
validator. W1 finished; the four-wave campaign remains active. Future CPU managers
are queued. **Keep the approved schedule.** Four initial topologies and two repeat
pairs do not establish a stable population ranking.
[Exact observation](../../../run_data/october3-20261003/observations/heartbeat-20261003T1817.json).

## Initial four-topology comparison

Lower feasible endpoint loss is better. Each topology shares its initial optimizer
seed across N/SGR/NP. These are full14,400-second endpoints. Repeats remain separate.

| Topology | N — current submission | SGR — exact repaired candidate | NP — no-probe control |
|---|---:|---:|---:|
| L1, seed303001 | **−0.0304064000** | 0.1548275672 | 0.1154975687 |
| L2, seed303002 | 0.3959430272 | 0.3848623297 | **−0.0292754080** |
| L3, seed303003 | 0.4102387357 | **0.3142093005** | 0.4175564262 |
| L4, seed303004 | **0.2750691941** | 0.4100308765 | 0.4094046820 |
| Equal-topology mean | 0.2627111392 | 0.3159825185 | **0.2282958172** |

NP's mean leads N by0.0344153220. SGR loses to N by0.0532713792. N wins two
topologies; SGR and NP each win one. Win counts do not replace the mean target.
Removing L2 changes the mean winner to N: N0.2183005099, SGR0.2930225814,
NP0.3141528923. Removing any other topology preserves NP's lead. Every
leave-one-topology-out mean favors N over SGR, within this four-case initial panel.
This is evidence for retaining the anchors and broader coverage, not a submission
change, hidden-case prediction or causal claim about disabling probes.

L4 topology seed2084831767; base hash
ffbb278040b066f897dd35a518dfc905647968e661dad385ddf8be79fb02c4ba.
All16 curves reconstruct the exact validated feasible endpoint without new
Objective evaluations. N's L4 best arrived28.802 seconds before budget end;
SGR's initial L2 best arrived0.831 seconds before budget end. Keep full horizons.
[Exact reconstruction and sensitivity](../../../run_data/october3-20261003/analysis-20261003T1817/analysis.json).
[Complete curves PNG](../../../run_data/october3-20261003/analysis-20261003T1817/complete-curves.png)
and [PDF](../../../run_data/october3-20261003/analysis-20261003T1817/complete-curves.pdf).

## Separate paired repeats

| Topology and repeat seed | N | SGR | SGR minus N |
|---|---:|---:|---:|
| L1, seed403001 | 0.0950825281 | **0.0732217109** | −0.0218608173 |
| L2, seed403002 | 0.2835777551 | **0.1697277920** | −0.1138499631 |

SGR wins both repeat pairs. L1 reverses its initial ordering; L2 preserves it.
Average the two seeds within each topology before assigning equal topology weight:
L1 favors N0.0323380641 over SGR0.1140246391; L2 favors SGR0.2772950608 over
N0.3397603911. Their equal-topology two-seed means are N0.1860492276 and
SGR0.1956598499, a0.0096106223 N advantage. The corresponding initial-only
L1/L2 means are N0.1827683136 and SGR0.2698449485. Repeats narrow this observed
gap; they do not add topologies. NP has no second-seed result. Do not pool these
repeat-only or two-seed subset means with the four-topology initial mean.
Allocation/runtime differences remain; this does not isolate optimizer-seed variance.

Exact SGR accepted **zero proposals across all six complete science arms**.
L4 recorded five model evaluations, zero physical trials and130.209346 scored
probe seconds. NP recorded zero models/trials/probe seconds on every case.
Whole-policy endpoints do not prove insertion benefit or isolated probe causality.
Gdistinct remains unqualified and outside dispatch.

## Actual terminal accounting and retained closure

| W1 task | Exact ID | Actual terminal time, October3 Berlin | Allocated GPU seconds |
|---|---:|---|---:|
| Infrastructure | 2937162 | 03:24:14 | 22 |
| N | 2937163 | 19:56:42 | 59,546 |
| SGR | 2937164 | 19:56:43 | 59,541 |
| NP | 2937165 | 20:02:25 | 59,561 |
| Paired repeats | 2937166 | 20:16:33 | 60,398 |
| CPU manager | 2937158 | 20:16:34 | 0 |

Aggregate actual use is **239,068 GPU seconds =66.407778 GPU hours**, including
infrastructure, qualifications, science and validation. It is below W1's
280,140-second reservation. All five GPU accounting rows allocate one GPU;
the manager allocates none. Infrastructure ended before science allocation starts.
The peak was four GPUs. Terminal Slurm IDs can age out of scontrol/squeue;
their full exact identity-bound accounting remains preserved.

The final stage snapshot retains60 files and four new own frozen validations.
The four stage snapshots contain334 unique result/driver files. Terminal retention
contains184 allocation files, including105 overlapping driver files and79 new
control/runtime/log/closure files: **413 unique retained evidence files**, plus
the158 frozen execution-source files. Every transfer hash matches. Read-only replay
of the own frozen manager's previous-wave gate passes for all four lanes; own
infrastructure terminal/runtime/hash checks pass. The manager records no failed
lanes or errors. Retention/reconstruction made zero new Objective calls.
[Final stage receipt](../../../run_data/october3-20261003/retention-20261003T1817/receipt.json).
[Terminal retention, exact accounting and frozen succession replay](../../../run_data/october3-20261003/wave1-terminal-retention-20261003T1817/receipt.json).

## Remaining submitted timetable

| Wave | Exact CPU manager | Scheduled eligibility, Berlin | Frozen science finish bound, Berlin |
|---|---:|---|---|
| W2 | 2937159 | October4 00:00 | October5 10:00 |
| W3 | 2937160 | October5 00:00 | October6 14:00 |
| W4 | 2937161 | October6 00:00 | October7 23:14:59 |

These three managers are already submitted and PENDING. Eligibility is not a
guaranteed CPU or GPU start. They own source-bound succession without desktop SSH.
W1 now satisfies W2's predecessor scientific/terminal gate. Each successor still
requires its own infrastructure qualification, GPU resources and latest-start
checks. Methods rotate across slots; full horizons and the four-GPU ceiling apply.
No future GPU IDs exist yet. No additional wave, retry or replacement is authorized.

Campaign ceiling remains311.266667 GPU hours,64 full science arms and16 fresh
topologies. W1 completes16 of64 arms and four of16 topologies. Final45 minutes
are reserved for retention; authority ends October7 23:59:59 Berlin. The heartbeat
remains active while the remaining waves are queued/running. Submitted366, old
failed/cancelled source and all raw remain preserved. No upload, cleanup, commit
or push occurred. [Frozen schedule](schedule.md); [deployment identities](relaunch.md).

Repository audit: **2,123 tests passed**, with three expected fixture warnings.
Artifact, doctor, current campaign graph, compilation and diff checks pass.
[Verification receipt](../../../run_data/october3-20261003/wave1-audit-20261003T1818.json).
