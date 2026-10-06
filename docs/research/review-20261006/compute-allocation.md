# Additional lane: complete-horizon admission

October 6, 2026. Mateo Silva is a fictional HPC allocation reviewer archetype.
No independent cloud observation or scheduler mutation was made in this review.
Decision-changing check: can the complete registered lane fit the actual GPU
allocation, actual CPU supervisor lifetime and science/retention cutoffs?
An idle-looking GPU or a projected existing-job return cannot pass that check.

## Current capacity evidence

The parent-provided [exact capacity receipt](../../../run_data/sixth-20261006/capacity-review-20261006T1032.json)
is stamped **October6 12:28:15.611519 Europe/Berlin**. The filename's1032 is not the
observation timestamp. It verifies galvani/gfh527/gehler/a100-galvani/normal and
records no scheduler mutations. All usable GPU slots were allocated. cn209/cn213
had one GPU free but all CPUs allocated; cn210 was reserved. Drained nodes are
unavailable. The lane asks for one GPU, four CPUs and32GiB jointly.

Original W4 and GADE remain unchanged. The parent estimates original W4 GPU
release near19:20 today. This is a projection, not a retained terminal outcome
or reservation for this lane. Other users can consume released capacity.
The approved extra GPU is a resource ceiling, not guaranteed start time.

## Complete-lane arithmetic

The existing draft budgets1500seconds for qualification (1440worker+60validation),
16800seconds per full science stage (16200worker+600validation), and900seconds
of lane overhead. Each science Objective horizon remains14400seconds. These
caps preserve preparation/finalization room; they do not authorize extending
Objective science. Infrastructure adds its own240GPU seconds before the lane.

Absolute science finish isOctober7 19:15 Berlin; retention ends20:00.
The45-minute retention allowance stays intact.

| Full science cases | Scored science hours | Complete GPU lane cap | Total GPU cap including infrastructure | Absolute latest GPU start |
|---|---:|---:|---:|---|
|5|20|24h00m|24h04m|Oct6 19:15|
|4|16|19h20m|19h24m|Oct6 23:55|
|3|12|14h40m|14h44m|Oct7 04:35|

Five cases cannot rely on a19:20 W4 release: even the absolute19:15 admission
has already passed by that projected release. A sooner external slot could fit,
but none is presently observed. Four cases preserve a bounded complete experiment
with several hours of conditional queue room after that projection. Three cases
are a possible separate prelaunch plan if later evidence forces redesign; do not
silently shorten a released four-case plan or start partial horizons.

## Actual CPU lifetime is a second deadline

The draft CPU manager has108000seconds (30hours), with240seconds reserved before
its supervisor expires. Its effective science finish is the earlier of the absolute
19:15 cutoff and **actual manager start+29h56m**. Pending time before manager start
does not consume Slurm elapsed lifetime; infrastructure/science queue time after
manager start does. The driver correctly requires the entire lane to fit that
recorded supervisor finish.

For a **hypothetical October6 13:00 manager start**, effective science finish is
October7 18:56. All latest starts move19minutes earlier:

| Cases | Latest GPU start | Latest infrastructure start with zero queue |
|---|---|---|
|5|Oct6 18:56|Oct6 18:52|
|4|Oct6 23:36|Oct6 23:32|
|3|Oct7 04:16|Oct7 04:12|

These are computed conditional limits, not schedules. Recompute them from the
manager's actual retained start record. Infrastructure queue delay reduces the
remaining slack. GPU queue delay after admission can also invalidate the lane;
the GPU driver must reject before Objective evaluation if complete fit fails.
A valid submission to Slurm does not establish start or productive qualification.

## Recommendation and useful evidence

Freeze four complete science cases only after the new method's independent
mechanics/runtime/source gates pass. State case identities and selection before
launch. Select from the fixed proposed order or explain any deliberate deviation;
all available historical outcomes are already exposed. Reusing exact N anchors
saves four contemporaneous control allocations but leaves initializer/date/runtime
confounding. These runs estimate contextual whole-policy outcomes, not an isolated
component effect or hidden-population rank. Three cases instead of four reduces
breadth; an additional optimizer seed adds replication rather than another case.

Keep single-attempt infrastructure/science dispatch, own source/nonces/root,
no-clobber control records, complete-lane and per-stage admission, durable CPU
supervision, and retained exact terminal/source/accounting checks. No retry,
replacement, cancellation, extension, cleanup or upload is implicit in this review.
Exact capacity and fresh actual job state remain the parent's authorized actions.

Mechanism diagnostics justify their time only if they decide qualification or help
interpret results. A few useful checks of finite displacement, accepted descent
and productive continuation can avert wasting a full lane on a frozen method.
Thousands of diagnostic events that do not change a decision displace scored
search and enlarge retention. Learning-policy training and inference also need
explicit cost accounting; amortization across hypothetical future tasks is not
current competition benefit.

## Reproducible check

[Computed source-bound scenarios](../../../run_data/sixth-20261006/compute-review-20261006.json)
record the capacity receipt SHA-256, absolute and hypothetical supervisor deadlines.
`lab/analysis/bounded_lane_schedule.py` does local arithmetic only and explicitly
marks capacity unobserved and queue duration unbounded. Three tests protect full
four-case caps, CPU lifetime tightening, timezone and retention prerequisites.
With six statistical tests, nine focused tests pass in0.27seconds. The parent
owns the required full repository audit before deployment.
