# First full repaired-SG result, October 1

At 20:07 Berlin, SGR J2 completed its full 14,400-second Objective horizon,
validated independently and advanced within exact job 2932864 to J3. Its
complete 13-file evidence inventory is hash-retained and reproduces under its
own frozen validator locally, with zero new Objective evaluations.

| Common J2 arm, optimizer seed 101003 | Validated feasible endpoint |
|---|---:|
| N | 0.3945462163 |
| B | 0.4008468009 |
| SGR | 0.3432410081 |

SGR minus N is **−0.0513052082**, and SGR minus B is **−0.0576057928**.
These are same-base/initial-seed full-horizon comparisons on one case. SGR is
a failure-informed exploratory amendment; J3/J4 are ongoing and its seed
robustness is unmeasured. Original SG failures remain separate incomplete
runs. No hidden-case ranking, H100 transfer or submission change follows.

SGR ran all three sparse events, recorded five models/five trials and charged
157.034 seconds of probe work. All five trial proposals were physically
infeasible and rejected; none entered the optimizer. No insertion or subsequent
child update occurred. The unsafe-LP rejection branch did not occur either:
all recorded LP steps returned status zero and passed the existing model guard.
The four third-event trials recorded the same predicted gain, negative actual
gain and minimum radius. This is evidence about this policy's proposal behavior,
not a reason to alter the frozen run.

The complete policy finished with a lower loss, but accepted geometry proposals
cannot explain that result because there were none. Probe calls, timing and
controller interactions are part of the policy; this comparison does not
isolate their causal effects.

Runtime provenance differs: N/B use an AMD EPYC 7302, SGR an AMD EPYC 7742.
The A100 accelerator class and all other compatibility-signature fields match.
Each lane passed its own runtime gate, but their compatibility hashes differ
through the CPU field. CPU-sensitive LP, compilation and shared-node throughput
remain possible confounders; cross-lane wall-time equivalence is unestablished.

J3-SGR scoring began **20:00:49 Berlin**, expected four-hour scoring finish
**October 2 00:00:49**, then independent validation. N/B J3 remain scoring
through **22:36:06 / 22:49:37** tonight. All three GPU jobs and CPU manager
remain RUNNING. Slurm owns advancement; no SSH connection is needed.
Accepted science totals 81 files across six arms in the two source bundles.

[Complete SGR J2 retention](../../../run_data/final-four-sgr-20261001/stage-retention/20261001T180805.342056Z/receipt.json),
[paired calculations, mechanism and runtime comparison](../../../run_data/final-four-sgr-20261001/analysis/J2-partial-20261001T1809.json),
[source-bound scheduler, validation and next-stage snapshot](../../../run_data/final-four-sgr-20261001/observations/20261001T180747.056395Z.json).
