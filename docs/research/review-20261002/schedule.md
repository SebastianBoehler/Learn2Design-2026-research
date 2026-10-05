# October 2 three-method schedule: completed

**All nine science arms and three qualifications completed and were retained.**
The final GPU job ended October 3 **00:10:50 Berlin**. Its CPU manager ended
**00:10:55**. No further runs are scheduled under this campaign.
[Final results and exact accounting](final-results.md).

## Actual scoring and terminal times

All starts below are October 2 Berlin. Every science arm entered with zero
Objective evaluations and received its full 14,400-second scored horizon.
The horizon ends four hours after the marker; validation and transfer follow.
The GPU allocation's terminal time is separately recorded below.

| Round | N — current submission | SGR — repaired physics-guided candidate | NP — no-probe control |
|---|---|---|---|
| Selected J2 | Start 10:50:15; validated 0.3466378844 | Start 11:52:16; validated 0.3262221518 | Start 11:57:31; validated 0.4102116863 |
| Fresh K2 | Start 14:54:45.977667; validated 0.1875068478 | Start 15:57:00.298926; validated 0.1605645516 | Start 16:03:57.271949; validated 0.3180064028 |
| Fresh K3 | Start 18:59:27.019530; validated−0.0744580222 | Start 20:01:38.172709; validated−0.0861159839 | Start 20:10:26.364798; validated−0.0821445719 |

| Method / exact GPU job | Actual allocation end, Berlin | Actual manager end | Original allocation limit, October 3 |
|---|---|---|---|
| N /2934118 | October 2 22:59:33 | 2934115: October 2 22:59:39 | 00:56:31 |
| SGR /2934203 | October 3 00:01:45 | 2934201: October 3 00:01:55 | 01:58:25 |
| NP /2934254 | October 3 00:10:50 | 2934207: October 3 00:10:55 | 02:03:54 |

All six successful science/manager allocations completed 0:0 before their bounds.
N/SGR retained the 02:00 hard finish; the user approved 03:00 for later NP.
The manager receipt window extended to 03:10. No extension was used.

| Case | Topology seed | Optimizer seed | Interpretation |
|---|---:|---:|---|
| J2 | 263691908 | 301003 | Outcome-selected second-seed replication |
| K2 | 1475218783 | 302002 | Consecutive unfiltered, outcome-blind draw |
| K3 | 920637544 | 302003 | Next unfiltered draw |

Matched base hashes, optimizer seeds and exact method ZIPs were preserved.
NP ran the actual SG native fork and hooks with model, LP, trial, archive refresh
and insertion disabled. This compares complete policies under equal scored
horizons; it does not establish equal work or isolate insertion/probe causality.
Selected J2 is excluded from the equal-topology K2/K3 mean. The optional fourth
seed-repeat block never ran; no result is imputed for it.

## Resource reconciliation and historical failures

Target: SSHmlcloud-galvani, cluster galvani, user gfh 527, account gehler,
partition a 100-galvani, QOS normal. Exact cluster/user/account/source/nonce
identities were verified before resource reads. All 15 registered jobs are terminal,
and their exact queues are empty. No unrelated jobs or processes were inspected.

The three successful method allocations used 44,882 /44,900 /45,116 GPU seconds.
Earlier allocated failures/infrastructure add 54 seconds. Total **134,952 seconds
=37.486667 GPU hours**, below the conservative 155,984-second ceiling and approved
60 GPU hours. CPU-manager elapsed time is retained separately and adds no GPU time.
Peak science GPUs: three. [All15terminal jobs](../../../run_data/october2-20261002/terminal-accounting.json).

Original SG 2934119/NP 2934120/R22934121 and binding infrastructure 2934135 failed
CUDA before Objective. Original/device/later NP infrastructure passed. Device
NP 2934204 expired DEADLINE with no allocation or evaluations. The later NP source
was explicitly approved; the separately prepared late two-lane source remains
unlaunched and unauthorized. No cancellation was needed or performed.

[Selected J2 comparison](j2-progress.md), [complete fresh comparison](fresh-progress.md),
[source-bound relaunch](relaunch.md), [historical CUDA failures](runtime-failure.md)
and [supported research directions](decision-brief.md) retain their distinct roles.
