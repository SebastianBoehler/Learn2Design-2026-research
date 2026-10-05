# October 2 three-method campaign: final retained results

**SGR wins both fresh cases.** Mean feasible endpoint loss across the two equally
weighted fresh topologies is **0.0372242839**, versus N **0.0565244128** and
NP **0.1179309155**. SGR minus N/NP is **−0.0193001289 / −0.0807066316**.
Lower loss is better. Selected J2 replication stays outside this fresh mean.

All **nine science arms** and **three separate qualifications** are complete,
remote/local hash-matched and independently reconstructed with each own frozen
validator. Reconstruction used **zero new Objective evaluations**. All **15 exact
registered jobs** are terminal and their queues are empty. The final GPU job ended
October 3 **00:10:50 Berlin**; its CPU manager ended **00:10:55**.

## Complete comparisons

N is the current submitted policy. SGR is the repaired physics-guided candidate.
NP is the actual SG native fork with probe/model/trial/archive/insertion disabled,
while exercising its hooks. All science arms entered with zero evaluations and
received **14,400 scored seconds**. Own 600-second qualifications precede science.
Matched seeds, topology/base identity and exact method ZIPs were retained.

| Case | Topology seed | Optimizer seed | N | SGR | NP |
|---|---:|---:|---:|---:|---:|
| Selected J2 | 263691908 | 301003 | 0.3466378844 | **0.3262221518** | 0.4102116863 |
| Fresh K2 | 1475218783 | 302002 | 0.1875068478 | **0.1605645516** | 0.3180064028 |
| Fresh K3 | 920637544 | 302003 | −0.0744580222 | **−0.0861159839** | −0.0821445719 |
| Fresh equal-topology mean | Two new topologies | One seed each | 0.0565244128 | **0.0372242839** | 0.1179309155 |

| Paired loss difference | Selected J2 | Fresh K2 | Fresh K3 | Fresh mean |
|---|---:|---:|---:|---:|
| SGR minus N | −0.0204157327 | −0.0269422962 | −0.0116579617 | **−0.0193001289** |
| SGR minus NP | −0.0839895345 | −0.1574418512 | −0.0039714120 | **−0.0807066316** |
| NP minus N | +0.0635738018 | +0.1304995550 | −0.0076865497 | +0.0614065027 |

SGR also beat N on the earlier J2 optimizer seed 101003:0.3432410081 versus
0.3945462163. Those two J2 seeds are replication on **one selected topology**,
not two fresh cases. The fresh mean contains only unfiltered K2/K3. Failed,
unstarted and omitted assignments have no invented endpoint or zero-loss entry.

![Complete fresh K2/K3 curves](october2-fresh-progress.png)

[Fresh curves, cutoffs and mechanism details](fresh-progress.md) and
[figure provenance](../../../run_data/october2-20261002/fresh-plots-provenance.json)
bind all six complete fresh arms. Negative K3 losses remain visible.

![Selected J2 seed replication kept separate](october2-j2-progress.png)

[Selected J2 evidence](j2-progress.md) and
[J2 figure provenance](../../../run_data/october2-20261002/J2-plots-provenance.json)
retain the distinct selected-case comparison.

## Updated understanding and limits

**The SGR policy result now extends beyond selected J2.** It improves both fresh
cases against N and NP. This strengthens the complete-policy evidence, but the
panel contains only two new topologies and one optimizer seed per fresh case.
CPU/node/runtime differences remain recorded. Hidden-case breadth and H100
transfer are untested. These A100 results are not official competition scores.

**There is still no demonstrated insertion benefit.** SGR accepted zero proposals
across all three science cases. J2 made five models and no physical trials; its
first event changed slot archives. K2 made five models and four feasible but
worsening trials at two distinct physical points. K3 made five models and no
physical trials. Captured optimizer arrays did not change across K2/K3 probe
windows. Charged time and controller/scheduling state can still affect continuation.

**The no-probe twin compares policies; it does not isolate probe causality.**
Every pair initially matches 130 value/feasibility batches, then diverges before
7200-second probes. K2 first differences occur around 126–128 seconds; K3 around
121–122 seconds. Matching early losses and seeds does not prove equal coordinates
or a common complete state. NP beats N on K3 but loses K2. SGR's wins do not
identify contributions from native execution, archive refresh, timing or geometry.

**Model fidelity, chart legality and cost are separate requirements.** K2 predicted
sensitivity gains 0.427443 / 0.256455 became actual gains−1.225316/−0.568812.
The last three trial records repeat one physical point. On K3, four linear-program
proposals were rejected before trial because chart indices 17 / 78 fell just below
the 1e−12 floor. The repaired guard executed and the horizon completed. This does
not identify the original unretained J1 failure or validate current-parent derivatives.
K3's `mechanism_executed:false` reflects its model-and-trial gate; its scientific
endpoint passed the own frozen validator.

**Cold derivative cost consumes the probe window.** First sensitivity gradient /
constraint Jacobian calls took 71.080 /61.352 seconds on K2 and 69.704 /61.625 seconds
on K3. They exceeded 60-second probe targets; total charged probe time was
171.167428 /144.388152 seconds. Target duration does not bound synchronized call
cost. These timings support cost-aware design, not a derivative-error diagnosis.

**Full horizons remain decisive.** NP led K2 at one/two hours but lost at four;
NP led K3 at three hours but lost to SGR at four. N K2 improved from 0.408588 at
two hours to 0.187507 at four, with its best 6.12 seconds before budget end. N K3
improved from−0.000805 to−0.074458 after two hours. Early rankings and plateaus
cannot identify final policy ordering or continuation-versus-restart value.

A future causal comparison needs a common complete optimizer state, including
coordinates, moments, RNG and scheduling. Finite-scale prediction checks and
unique proposals also remain concrete research questions. These findings do not
authorize more compute or a submission change. [Supported guide lessons](../../agents/research-approach.md)
replace the earlier incomplete fresh-panel statement.

## Actual schedule and resource use

All scored starts are October 2 Berlin. K3 starts were N 18:59:27.019530,
SGR20:01:38.172709 and NP 20:10:26.364798. Each received its full four hours.
[All round markers and original bounds](schedule.md) distinguish scoring from
validation, transfer and allocation terminal times.

| Method | Exact GPU job | Actual allocation end, Berlin | GPU seconds | Exact manager / actual end |
|---|---:|---|---:|---|
| N | 2934118 | October 2 22:59:33 | 44882 | 2934115 /October 2 22:59:39 |
| SGR | 2934203 | October 3 00:01:45 | 44900 | 2934201 /October 3 00:01:55 |
| NP | 2934254 | October 3 00:10:50 | 45116 | 2934207 /October 3 00:10:55 |

The three method allocations consumed 134,898 GPU seconds. Historical allocated
failures/infrastructure add 54 seconds. **Aggregate 134,952 GPU seconds =37.486667 GPU
hours**, below the conservative 155,984 seconds =43.328889 hours and approved 60 hours.
This includes qualification, preparation, science and validation inside each
allocation. CPU managers add no GPU time; Slurm billing weights are not GPU counts.
Peak science GPUs: three. All allocations ended before their own limits.

## Exact terminal ledger

Target: SSHmlcloud-galvani, cluster galvani, user gfh 527, account gehler,
partition a 100-galvani, QOS normal. Cluster/user/account/source/nonce identities
were verified before resource reads. Only the registered jobs were inspected.

| Source lane | Exact job | Role | Terminal state / exit | GPU seconds |
|---|---:|---|---|---:|
| original | 2934115 | manager | COMPLETED / 0:0 | 0 |
| original | 2934117 | infra | COMPLETED / 0:0 | 10 |
| original | 2934118 | N | COMPLETED / 0:0 | 44882 |
| original | 2934119 | SG | FAILED /1:0 | 12 |
| original | 2934120 | NP | FAILED /1:0 | 5 |
| original | 2934121 | R2 | FAILED /1:0 | 5 |
| replacement | 2934134 | manager | FAILED /1:0 | 0 |
| replacement | 2934135 | infra | FAILED /1:0 | 2 |
| device | 2934201 | manager | COMPLETED / 0:0 | 0 |
| device | 2934202 | infra | COMPLETED / 0:0 | 10 |
| device | 2934203 | SG | COMPLETED / 0:0 | 44900 |
| device | 2934204 | NP | DEADLINE /1:0 | 0 |
| np | 2934207 | manager | COMPLETED / 0:0 | 0 |
| np | 2934208 | infra | COMPLETED / 0:0 | 10 |
| np | 2934254 | NP | COMPLETED / 0:0 | 45116 |

Original SG/NP/R2 and binding infrastructure failed CUDA before Objective, with
no science scores. The binding manager launched no science. Device NP expired
DEADLINE without allocation/evaluations. Original/device/later NP infrastructure
passed. Excluding cn 213 restored allocated visibility for new lanes, without
proving a hardware, ordinal, cgroup or binding cause. N completed on its original
node. The approved pending-infrastructure stop was unnecessary; no cancellation
occurred. The separately prepared late two-lane source remains unlaunched and
unauthorized. The fourth seed-repeat block never started and has no result.

[Exact accounting and all-terminal queues](../../../run_data/october2-20261002/terminal-accounting.json)
and [source-bound relaunch](relaunch.md) preserve failures and empty-result cases.
No new jobs, retries, replacements, source/seed/horizon changes, upload,
commit/push or cleanup occurred during this monitoring closure. Submitted 366
and every previous closed source/campaign remain preserved.

## Retained evidence and verification

Science raw inventories contain 93 files; qualification inventories contain 31.
Terminal manager/lane/infrastructure captures contain 230 files. All emitted raw,
runtime, method-state, driver/log and validation receipts are retained. No
checkpoint file was emitted. All 271 manifest files across the four executed
source bundles were checked against their frozen hashes. Algorithm ZIP identities
remain those in the exact assignments; N is still submitted 366.

| Frozen source | Source SHA256 |
|---|---|
| Original | `4ce73d8b8c8161b27876ecdf373e8fa6e1100a3a3bc391ffc3be7bd725694561` |
| Device-exclusion SGR | `b8756027857a5627f6cd64251c7d2ef67f9c0e9c86be97e1ef82aa1545f59bcb` |
| Later NP | `b67e00376d1571a612a3966502937d80197d443b31c2cb8a350f71a106330340` |
| Failed binding amendment | `0082dafe4fc98267c42055292fd2351e316f4cbc0a540ab9e80fe1c0424a2b9f` |

The [master retained closure](../../../run_data/october2-20261002/final-retention/closure.json)
binds all 12 arm/qualification closures, four control closures, frozen sources,
terminal accounting, analysis, figures and reports.
[Final comparison](../../../run_data/october2-20261002/final-comparison.json)
contains exact endpoints, paired differences, K3 event-array checks and matching
trace prefixes. [Closure checks](../../../run_data/october2-20261002/final-retention/checks.json)
record repository audit, source/receipt hash checks and report-link verification.
Repository audit: **2075 passed**, with three expected fixture warnings. Artifact,
doctor, current campaign graph, compilation and diff checks passed. The campaign
heartbeat pauses after retained closure verification.
