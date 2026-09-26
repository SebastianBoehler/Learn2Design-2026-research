# Raw-data coverage and search geometry, September 24

This is a synthesis of the retained four-hour development panel, not a claim
that every historical experiment byte has received a causal analysis. The
read-only census at `run_data/raw-synthesis-20260924/science-census.json` scans
33 complete science arms from six retained campaigns on four known topologies
(423–426). It checks each recorded endpoint against the feasible Objective
curve, counts evaluations, and records the best feasible incumbent at one-hour
intervals. The 29-arm, 8.22 GB full-retention receipt (26 science arms and three
pilots) separately checked source, clock, endpoint and retained-array integrity.
Four earlier fixed-control arms and three Q arms extend those 26 science arms
to 33. Older `run_data/exp*` campaigns are outside this systematic census. The
subsequent [second wave](2026-09-24-second-wave-results.md) completed after this
census was frozen and is reported separately.

| Method | 423 | 424 | 425 | 426 |
|---|---:|---:|---:|---:|
| Native N | .356683 | .151675 | .185342 | **.159484** |
| Fixed proposals U | **-.206510** | .187245 | **-.032796** | .404380 |
| Submission 213 S | — | — | .000662 | .282620 |
| Origin quota Q | .011132 | — | .128569 | .388637 |
| DE | .423113 | .175260 | .428494 | .421481 |
| COUPLING | .162523 | .183139 | .276289 | .414730 |
| JOINT | .106787 | .406404 | .354012 | .390410 |
| RELAX | .430631 | .158837 | — | — |
| EXCHANGE | .402978 | .318798 | — | — |
| SPG | 1.787041 | .547804 | — | — |
| MATURE | .431200 | .156864 | — | — |

Lower is better. The table deliberately leaves missing cases blank. Four known
topologies, usually one optimizer seed each, cannot estimate the official mean
over ten fresh hidden topologies. The 33 rows are policy runs, not 33 independent
topologies or a controlled factorial experiment.

## Findings supported by raw records

1. **Long-run value differs from starting merit.** U425 reaches .243 at two
   hours and -.033 at four; Q425 is slightly ahead at two hours (.234) but ends
   at .129. U423 improves from .120 at two hours to -.207 at four. Thus a
   two-hour cutoff would misorder some methods at the scored horizon.
2. **A proposal screen can help or harm by where it allocates refinement.**
   U evaluates 8,192 fixed proposals after the same 1,024-point native screen.
   Its selected 16 starts all come from proposal island 0 on 423, 424 and 426.
   That concentration yields the best 423 result but loses badly to native on
   426. A low initial proposal loss does not identify future optimization value.
3. **Forced admission diversity is not a free hedge.** Q and U have
   array-identical native screens and proposals on each matched case. Q changes
   which 16 starts enter local search: four native plus three per proposal
   island. Only 3/2/3 of U's 16 starts survive on 423/425/426. Q improves on
   native at 423/425 but loses to the best available complete control on all
   three. Wider source coverage coincided with lower final performance here;
   whether displacement of particular starts caused it is unresolved.
4. **The other rewrites activated their mechanisms, but did not win the fresh
   425/426 pair.** DE made genuine replacements, yet its bounded logit moves
   and short local lives delivered no gain on that pair. COUPLING projected over 83% of
   donor reflectivities into a nearly saturated logit chart, and its first
   measured physical move was near zero. JOINT's uniform exploratory samples
   did not reach its selected refinement starts. RELAX, EXCHANGE, SPG and
   MATURE have only 423/424 evidence; their run horizons are preserved in the
   census/reviews rather than generalized into a family verdict.

The second-wave 2,400-second REFINE, PORTFOLIO and DRIVE pilot files
are mechanics evidence only. PORTFOLIO and DRIVE passed local source, raw-curve,
array and method checks. REFINE's strict cross-platform proposal replay
initially found 347/12,416 differences of at most 3.6e-15. A subsequent
2e-13 comparison tolerance let the full pilot and science mechanisms validate
locally without changing their frozen source or exact retained-array hashes.
Pilot losses must not be used to select a four-hour winner.

## Geometry: a concrete mental model, not a measured 2D surface

Imagine the roughly 200-dimensional legal parameter space as a landscape with
several narrow valleys. A candidate's measured starting height is its current
loss; the scored quantity is the lowest *feasible* height reached after four
hours of local travel. A point at height 2 in a shallow valley can lose to a
point at height 4 with a long downhill channel to -0.2. U tries 8,192 points
near four donor centers, then invests 16 local trajectories near its selected
points. Q spreads those 16 trajectories among origins. On 423, concentrating
around one donor region worked; on 426, native trajectories reached a lower
endpoint. The raw data support this allocation contrast, not the true shape or
number of optical basins. Euclidean distance between parameter vectors is not
an experimentally established basin distance.

There is also coordinate geometry. For a bounded reflectivity represented by
`R = sigmoid(z)`, the physical response to a logit step is approximately
`dR = R(1-R) dz`. Near `R = 1`, this multiplier approaches zero. COUPLING's
heavy projection toward saturated `z` values made its first physical
reflectivity movements about `3e-10`, versus about `.02` without that
projection in the measured diagnostic. A substantial optimizer step in `z`
therefore need not move the optical design. This is a concrete failure of that
implemented chart/projection; it does not prove that every physics-aware search
or bounded coordinate map fails.

## What remains unidentified

The retained N/U/S records do not contain every per-step gradient and ancestry
needed to assign a late win to one exact start or optical mechanism. Some local
exact replays differ at floating-point precision despite matching retained
source, hashes, curves and endpoints; 11/29 strict replays passed, 18 did not.
We have not exhaustively inspected all older experiment archives or measured a
true high-dimensional loss surface. The completed second-wave result adds one
known-case comparison; it does not yet identify a generalizable method.
