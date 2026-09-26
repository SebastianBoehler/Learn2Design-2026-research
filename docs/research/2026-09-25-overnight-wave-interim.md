# Overnight wave: validated 426/425 interim result

September 25, 2026, 06:37 Berlin. This is a provisional two-topology
development comparison. Full 423 arms were running at the 06:32 exact-job
observation; the campaign is not complete.

## Evidence and matched endpoints

The six four-hour A100 arms below completed Slurm `0:0` and each locally
passed `lab.overnight_wave.retention` source-specific checks of source,
assignment, base/fork, scored clock, Objective curve, method mechanism,
telemetry, file hashes, and raw arrays. Full directories are
`run_data/overnight-wave/retained-20260924/arms/{0,1,2,3,4,5}`; individual
receipts are `run_data/overnight-wave/retention-arm-{0,1,2,3,4,5}.json`.
Together they retain 2,083 files and 614.7 MB. Controls come from the frozen
`lab/quota_dev/controls.json` ledger referenced by `lab/overnight_wave/prior.json`.
The metric is the best physically feasible loss in 14,400 scored seconds;
lower is better. N is the native policy, U is fixed proposals, and S is
submission 213.

| Topology | P / job | M / job | T / job | N | U | S |
|---|---:|---:|---:|---:|---:|---:|
| 426 | 0.405114 / 2913782 | 0.404970 / 2913790 | 0.386294 / 2913798 | **0.159484** | 0.404380 | 0.282620 |
| 425 | 0.313491 / 2913784 | 0.074027 / 2913792 | 0.232773 / 2913800 | 0.185342 | **-0.032796** | 0.000662 |

Equal-topology means on these **two cases only** are P 0.359302, M 0.239498,
T 0.309533, N 0.172413, U 0.185792, and S 0.141641. Against the strongest
retained control *on each case* (N426, U425), P's mean harm is +0.295958,
M's +0.176154, and T's +0.246189. Their worst single-case harms are
+0.346287, +0.245486, and +0.265569 respectively. These selected-control
deltas are descriptive, not a preregistered statistical significance test.

## Mechanism reading

P and M used identical selected-start array hashes within each topology.
M's `select_keep_moments=True` flag and its scheduled selection events are
recorded and validated in full-run raw data. On 425, M improved over P by
0.239464, but **M already led by 0.165861 immediately before its first
selection at about 7,202 scored seconds** (0.185622 versus 0.351483). Thus
moment retention cannot explain the origin of that lead. On 426, M and P were
effectively tied (difference 0.000144), and both were far behind N. Different
timed trajectories and donor events mean the 425 endpoint gap does **not**
isolate moment retention as its cause or establish general benefit.

The paired selection-boundary snapshots verify that this was an active
mechanism, rather than just a configuration flag. At the first 425 selection,
M kept coordinates in eight slots and preserved their exact first/second Adam
moments and ages; P also kept eight slots' coordinates but reset all their
moments and ages. M retains moments on eight unchanged slots at both captured
selections on 425/426; P resets them on all unchanged slots (eight on 425,
eight or eleven on 426). This establishes implementation and state
continuity, not a causal endpoint benefit.

T used zero fixed proposals, as expected, and still reached 0.386294 on
426 and 0.232773 on 425. Removing the proposal screen did not create an
endpoint advantage over the best matched controls. T changes the initial
native populations as well as acquisition cost, so the experiment does not
attribute this outcome to the screen's time cost alone.

The raw Objective curves support the predicted **early** speed advantage:
T began continuation at 110–113 scored seconds, versus 988–1,012 for P/M.
At 900 seconds, best feasible losses were T 0.434 versus P/M 2.265 on 426,
and T 1.278 versus P/M 3.989 on 425. By four hours, T's lead over P/M was
small on 426 and M beat T on 425. This is a time-to-first-useful-search
result, not evidence that native-only seeding is the better final policy.

P426's exact-seed repeat was 0.405114 versus the prior 0.154376; acquisition,
selected starts, topology, seeds, and fork matched, but the continuation
diverged by step 2 and the prior winning donor lineage did not recur. See
[repeat analysis](2026-09-25-overnight-wave-426-repeat.md). That spread is
large relative to the small differences among P/M/T on 426, so avoid ranking
those methods from this one case.

## What the extra profiling changed

The new paired evaluated-state and event-boundary snapshots, lineage/donor
events, exact raw-file hashes, and scored timestamps let us distinguish
identical acquisition from divergent continuation, prove M's state-retention
branch executed, and measure T's early time advantage. Older scalar curves
and acquisition files could establish none of those state or ancestry facts.
The new recording made zero additional Objective calls. Its reported telemetry
capture time was roughly 27–34 scored seconds per arm; the separately reported
portfolio-audit timer overlaps this capture, so the two must **not** be added
as a measured overhead. Instrumentation remains part of the scored clock when
comparing to older runs. We still lack per-group
power, signed headroom/constraint activity and a device-level GPU trace.
Those omissions limit physical-bottleneck and low-level divergence diagnosis;
no missing old states can be reconstructed from seeds.

## Decision boundary

The current six arms give no basis to promote P, M, or T over submitted
method 213 or the strongest matched retained policy. The running 423 arms
will complete the preregistered three-case development panel and may change
the mean or identify a topology-specific mechanism. Even a three-case win
would require untouched-topology confirmation and hardware transfer before a
submission decision. No jobs, dependencies, or submissions were changed in
response to this interim result.
