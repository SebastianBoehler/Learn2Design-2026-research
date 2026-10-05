# October 2 complete fresh-case comparison

**SGR wins both fresh cases.** All six K2/K3 endpoints are retained and
independently reconstructed with their own frozen validators. The equal-topology
mean is SGR **0.0372242839**, N **0.0565244128**, NP **0.1179309155**.
SGR minus N/NP is **−0.0193001289 / −0.0807066316**. Lower loss is better.
This is a complete-policy result on two fresh topologies, with one optimizer
seed each. Keep the selected [J2 replication](j2-progress.md) separate.

| Fresh case | N — current submission | SGR — repaired physics-guided candidate | NP — no-probe control |
|---|---:|---:|---:|
| K2 | 0.1875068478 | **0.1605645516** | 0.3180064028 |
| K3 | −0.0744580222 | **−0.0861159839** | −0.0821445719 |
| Equal-topology mean | 0.0565244128 | **0.0372242839** | 0.1179309155 |

All three methods received full 14,400-second horizons with zero entry evaluations.
No missing score is imputed. All exact method jobs and CPU managers completed 0:0.
The final manager ended October 3 **00:10:55 Berlin**.
[Final report, retention and exact accounting](final-results.md).

![Complete fresh-case curves](october2-fresh-progress.png)

[Figure provenance](../../../run_data/october2-20261002/fresh-plots-provenance.json)
binds six closures and the current figures. [Curves and cutoffs](../../../run_data/october2-20261002/fresh-comparison.json),
[paired K2 review](../../../run_data/october2-20261002/K2-comparison.json) and
[complete final reconstruction](../../../run_data/october2-20261002/final-comparison.json)
use retained traces without Objective calls. Earlier partial plots remain under
[the first K2 endpoint snapshot](../../../run_data/october2-20261002/K2-N-retention/plots-at-first-endpoint/fresh-progress.md)
and [the pre-final snapshot](../../../run_data/october2-20261002/K3-SG-retention/plots-before-final/fresh-progress.md).

## Matched complete K2 evidence

Topology seed **1475218783**, optimizer seed **302002**, base hash
`6feb895c067355c135c9078f5c3d905165b5eb30f6814bf4c5c86d283ec9f435`.
Actual scoring starts were N 14:54:45.977667, SGR 15:57:00.298926 and
NP 16:03:57.271949 Berlin. Each entered with zero evaluations and completed
its full 14,400-second scored horizon. Lower feasible endpoint loss is better.

| Scored cutoff | N | SGR | NP |
|---|---:|---:|---:|
| One hour | 0.4279228030 | 0.4282159131 | **0.3599382466** |
| Two hours | 0.4085875064 | 0.4258837419 | **0.3540463699** |
| Three hours | 0.2012168000 | **0.1726638856** | 0.3255356543 |
| 216 minutes | 0.1895265676 | **0.1634421350** | 0.3201264761 |
| Four hours | 0.1875068478 | **0.1605645516** | 0.3180064028 |

NP led at one and two hours but lost by four. SGR and N both improved strongly
after two hours. N's best value arrived at 14,393.878853 scored seconds,
**6.12 seconds before its budget ended**. Early rankings and plateaus remain
insufficient for full-horizon selection; this does not identify restart value.

| Complete endpoint evidence | N | SGR | NP |
|---|---:|---:|---:|
| Best scored seconds | 14393.878853 | 14308.676832 | 14369.441609 |
| Timely value samples | 120968 | 118415 | 121224 |
| Feasible samples | 94535 | 93627 | 96956 |
| Late exclusions | 0 | 0 | 0 |

Signed paired differences: SGR−N **−0.0269422962**, SGR−NP
**−0.1574418512**, NP−N **+0.1304995550**. The fresh mean combines K2 with K3 and excludes selected J2.
Two fresh topologies do not establish hidden-case generalization or H100 transfer.

## Matched complete K3 evidence

Topology seed **920637544**, optimizer seed **302003**, base hash
`9a0b734b2ad15aae99a0263dad5eefcddeb96e2c01f6c0e886aadb39832fec2e`.
Actual starts on October 2 Berlin: N 18:59:27.019530, SGR20:01:38.172709,
NP 20:10:26.364798. All three complete endpoints reproduce independently.

| Scored cutoff | N | SGR | NP |
|---|---:|---:|---:|
| One hour | 0.0457821935 | **−0.0102863199** | 0.0057722840 |
| Two hours | −0.0008053946 | **−0.0445550036** | −0.0226978502 |
| Three hours | −0.0524909848 | −0.0569288467 | **−0.0596231970** |
| 216 minutes | −0.0617044575 | **−0.0767672213** | −0.0690923169 |
| Four hours | −0.0744580222 | **−0.0861159839** | −0.0821445719 |

NP's three-hour lead reverses before four hours. N gains 0.0736526276 after two
hours. SGR beats N by 0.0116579617 and NP by 0.0039714120 at the endpoint.
NP beats N on K3, despite losing K2; the fresh mean preserves both cases equally.

| Complete endpoint evidence | N | SGR | NP |
|---|---:|---:|---:|
| Best scored seconds | 14203.779829 | 14352.969234 | 14107.515478 |
| Timely value samples | 125880 | 122971 | 125864 |
| Feasible samples | 110528 | 107744 | 108401 |
| Late exclusions / derivative placeholders | 0 / 0 | 0 / 0 | 0 / 0 |

SGR made five models but **zero physical trials and zero insertions**. The first
two windows exhausted during 69.704-second sensitivity gradient and 61.625-second
constraint Jacobian operations. Total charged probe time was 144.388152 seconds.
The third event rejected four linear-program proposals before physical trial:
chart indices 17 / 78 fell just below the 1e−12 numerical floor. Three records repeat
the minimum-radius proposal. This exercises the repaired guard and completes the
horizon; it does not prove current-parent derivatives or finite-scale predictions.

All three events left the ten captured optimizer array families unchanged.
The method-state `mechanism_executed:false` reflects its model-and-trial gate;
the scientific endpoint still passes the own frozen validator. NP reports probe
disabled, zero models/trials/events/insertions, zero probe time and 7803 actual hook
calls. Every pair matches 130 initial value/feasibility batches, then differs
around 121–122 seconds, before probes. A favorable SGR endpoint with no inserted
child does not identify the contribution of probes, clock, archive or native path.

## Performance and mechanism remain separate

SGR recorded **five models, four physical trials at two distinct physical
points, zero accepted proposals**, and 171.167428 scored probe seconds.
All four trials were feasible but worsening. At radius 0.00125, predicted
sensitivity gain 0.427443 became actual gain −1.225316. At radius 0.0003125,
predicted gain 0.256455 became−0.568812; the last three trial records repeat
that same point. This repeats the observed finite-scale prediction mismatch
and wasted repeated trials; current-parent derivatives were not independently
validated, so their exact cause remains unresolved.

The first two probe windows exhausted during a 71.080-second sensitivity
gradient and 61.352-second constraint Jacobian, respectively. The third event
completed its four trials. All three events left the captured point, moments,
ages, RNG, archives, selection and global-best arrays unchanged. This differs
from J2's first-event archive change. Probe charge and runtime scheduling can
still affect continuation; unchanged captured arrays do not establish no effect.

Every method pair matches its first 130 value/feasibility batches, then differs
around 126–128 scored seconds, before the first 7200-second probe. Matching
losses and seeds do not prove identical coordinates or a common-state causal
intervention. NP reports probe disabled, zero models/trials/events/insertions
and zero probe seconds. The favorable SGR endpoint is a complete-policy result,
not evidence of insertion benefit or isolated probe causality.

## Retained closure and interpretation

All nine science arms and three separate qualifications are hash-matched remotely
and locally. Each own frozen validator reproduces its endpoint without Objective
calls. Retention preserves raw, runtime, method-state where emitted, source and
terminal driver/log receipts. No checkpoint file was emitted. See the
[master closure](../../../run_data/october2-20261002/final-retention/closure.json)
and [all-terminal accounting](../../../run_data/october2-20261002/terminal-accounting.json).

SGR's advantage now extends beyond selected J2 to two outcome-blind new topologies.
That strengthens the complete-policy evidence. It still supplies no insertion
benefit: all three SGR science cases have zero insertions. K2/K3 captured arrays
remain unchanged by events, while trajectories diverge before probes. A common
complete-state branch is needed to separate native execution, charged timing,
archive refresh and physical proposals. Those are research directions, not
additional authorized runs. H100 transfer and hidden-case breadth remain untested.
