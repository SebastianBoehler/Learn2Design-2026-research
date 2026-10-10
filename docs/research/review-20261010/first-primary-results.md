# Validated first daytime primary panel, October10

At20:40 Berlin, all24 original primary endpoints have complete retained histories
and immutable validated closures: eight fresh topologies, optimizer seed2026101001,
three policies, each with14400 Objective seconds. Loss is mean feasible endpoint
loss; lower is better. This is Galvani A100 development evidence.

| Policy | Mean endpoint loss | Difference from MAL4-old | Difference from MAL5-new |
|---|---:|---:|---:|
| MAL4-old |−0.15313193|0|+0.02182374|
| MAL5-new |−0.17495566|−0.02182374|0|
| L, bounded phase relocking |−0.14422969|+0.00890224|+0.03072598|

MAL5-new leads the three completed policies on mean loss and beats MAL4-old on
5/8 topologies. The small mean gain remains case-sensitive: omitting one topology
changes the paired mean range to−0.07607067 through+0.00448219. The largest
regression is+0.35790477 on topology620205948. This fresh panel supports keeping
MAL5-new as a comparator, but does not establish robust superiority over MAL4-old.

L beats MAL4-old on5/8 topologies yet has a worse mean. Its+0.32218804 regression
on620205948 outweighs several gains. Against MAL5-new, L wins only2/8 and loses
by+0.03072598 on mean; every one-topology-omission mean remains positive,
from+0.01747716 to+0.04021779. This bounded phase-relocking implementation has
not improved the complete four-hour policy on this primary panel. The measured
whole-policy contrast does not isolate a donor, basin, or charged-cost mechanism.

| Topology seed | MAL4-old | MAL5-new | L |
|---|---:|---:|---:|
|460626202|−0.51417849|−0.55895873|−0.52243709|
|1873008750|+0.33271823|+0.22750698|+0.35097465|
|620205948|−0.20624692|+0.15165785|+0.11594112|
|66072986|−0.28911854|−0.27034987|−0.28950512|
|245583147|−0.20666924|−0.41263445|−0.38779957|
|63579780|−0.23685566|−0.38162685|−0.37398423|
|1046259628|+0.20434270|+0.10087450|+0.19830280|
|625640390|−0.30904750|−0.25611473|−0.24533005|

The six early corrected C/CR endpoints also fully validate, but cover only three
primary topologies. All24 later C/R/CR requests still RUN at20:40 with exact owned
controllers and passing runtimes, none queued. Their full-budget exports remain
estimated22:34–22:40 plus overhead. No full C/R/CR panel comparison is available.
The21:00 review must retain those missing arms rather than impute them.

Two original topology repeats use optimizer seed2026101002 and stay separate.
All six endpoints validate at20:55 Berlin; the original retainer finished0.
Their separate two-topology means are MAL4-old−0.09768033, MAL5-new−0.11262778
and L−0.13875778. L beats MAL5-new on both repeats, unlike the complete primary
panel ordering. See [separate repeated-seed results](first-wave-closure.md).
Do not count ten independent topologies or pool this unbalanced partial repeat
panel. Original qualification failures and canceled zero-Objective requests remain
preserved. Submission449 stays current; no promotion, upload or new launch occurs.

Evidence: [validated primary receipt and exact closures](../../../.journal/day-review-20261010/individual-dispatch/validated-primary-results-2040.json),
[corrected early-six validation](../../../.journal/day-review-20261010/qualification-repair/validated-early-six-2025.json),
[original live accounting](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T183926Z/validated-state.json),
[corrected live accounting](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T183955Z/validated-state.json).
The primary receipt binds each result SHA-256 to its immutable validated closure
and frozen source aggregate26f3796f66f9f129a46bf82cd9f3d842085a86228592260dde5eb08aab0fd410.
Full-history validation checks source/package/runtime/seed identities, feasible
curves, bounded parameters, exact saved evaluation counts and the full budget.
