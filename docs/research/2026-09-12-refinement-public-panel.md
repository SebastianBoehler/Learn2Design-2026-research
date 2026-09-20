# Full public-panel refinement benchmark and depth versus breadth

The user approved the balanced follow-up on September12: measure the promising
refine64 method over every released Round1 topology at four hours, and test two
new ways of spending additional refinement effort. This is EXP120, isolated at
run_data/exp120/prepared-repo. Current EXP118 remains frozen and running.

Refine64 has two positive one-hour public comparisons and one validated fresh
four-hour win: .2934077682 versus submitted213 .4135654786 on topology397. Its
second fresh full-budget comparison399 remains outstanding. Full4h397used14400
scored seconds, matching runtime/base/seed gates and4.33seconds startskew; this is
one fresh development win, not a ten-topology or hidden-rank result.

On publiccases2/3 at one hour, refine64's mean .3047291866 lies behind seven of
43published participants on those same cases/checkpoints. This numerical position
8 is only a two-case one-hour diagnostic. Published checkpoint values may be
sampled upper bounds; localA100 versus officialH100 differs. Never insert a fresh
single-case score into the final ten-case leaderboard. Evidence:
run_data/exp118/two-case-round1-diagnostic.json.

## Approved successor experiment

Two23h30one-A100allocations, maximumtwoGPUs including EXP118. Each new smoke uses
a verified afterokdependency on its matching EXP118sciencejob (2869122 or2869124);
each new science allocation follows its own smoke. Reservations append to the
shared usage ledger, retaining predecessor reservations until exact terminal
accounting. The two campaigns' rows do not represent four concurrent GPUs.

Run full4hrefine64 on publiccases2/3 first. Then evaluate deep64 (64candidates,
48gradient evaluations each) and wide128 (128candidates,24evaluations each) for
one hour on each of those two cases. Both spend3072refinement evaluatedpoints,
versus1536forrefine64, with all work inside the scored clock. More depth may find
basins that need sustained descent; more breadth may retain useful alternatives
that the shorter shortlist misses. Neither is assumed to improve performance.

Finally complete full4hrefine64 publiccases1,4–10. Total14science runs,44scoredGPUh,
47.166667allocationGPUh ceiling. Keep nominal4hoptimizer schedules even in1htests.
Fullpanel candidate is fixed: no switching to a new variant based on short results.
short-review.json reports both matched deltas for each new variant. Final
endpoint-review.json requires ten unique full4hcases and computes the mean and
numerical insertion position in the pinned official table, with runtime/base
limitations explicit. No automatic official submission or full-budget claims for
the new short variants.

There is no calendar admission cutoff; only allocation bounds. If successors
start promptly after118at~09:40Saturday, estimate short signals~16:00Saturday and
complete panel~08:30SundayCEST. Queue delay can change this. The saved portal
receipt lists Round2deadline SundaySeptember13 13:59CEST (19:59Shanghai). User has
not authorized replacing submission213. Packaging and a later upload decision
remain separate from this research queue.

Exact prospective source, runtime and evidence gates:
run_data/exp120/prepared-repo/lab/public_panel/preregistration.md.
Source708ffbdc9ba7037028c37a610f059fcc81fb75ab72ec7957d9847457398cdbef;
136focused/controller/dependency tests passed. Default refinement numerical output
matches frozen118 exactly on three deterministic CPU regression cases, and its
dynamic algorithm source is unchanged. This is implementation verification, not
an H100transfer or deterministic GPU performance guarantee. Actual dispatch and
job state belong in STATUS.md and the deployment pointer.
