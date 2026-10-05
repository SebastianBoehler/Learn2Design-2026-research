# Overnight proposal: broader evidence and two focused challengers

Planning only, September27 2026. User chose balanced new-method testing and
broader evidence;10:00 September28 Berlin is preferred, with modest overrun
acceptable. No campaign/source/job registration, GPU inspection or launch is
authorized or performed by this document. Four lanes supersede the older Monday
capacity preference for this proposed night only. All scientific runs stay14400s.

## Recommendation and budget

Use twelve full runs: four S controls and four runs each of two challenger
policies. Two cases are existing stress cases2/3; two are freshly sampled public
3×3 topologies. This spends32science GPU-hours on challengers and16 on controls.
Mechanics/setup/finalization are additional. New controls are shared by both
challengers and become reusable evidence.

The old S controls are retained and used as secondary evidence. Two new S runs
on cases2/3 answer a concrete uncertainty: did S's strong case3 result depend on
an unusually successful trajectory, and how variable is the apparent case2 gap?
One new S repeat per stress case is informative, not a variance estimate precise
enough to establish escape probabilities or statistical significance.

More topologies improve coverage and precision of an estimated mean; they do
not improve the algorithm or necessarily lower that mean. More repeats answer
variability on a case; more optimizer chains change the method and its compute
allocation. Keep these three meanings of sample/population count separate.
Each challenger here has four paired cases, only two fresh. The S bank grows
from four to six cases. Twelve allocations are not twelve independent cases.

## Proposed methods, not implemented or qualified

### S: submission213 as the common reference

Keep the scientific policy unchanged: donor initialization,16chains, positional
mixed correction clocks, selection and restart schedules. Use a common validated
observer/retention path for the three methods. Record instrumentation changes
relative to historical S. S itself already has dynamic search machinery.

### P: S plus power trials without population insertion

Question: can cheap physical refinement improve the recorded feasible result
without displacing the native candidates that supply later breakthroughs?

Run S's normal population. At25/50/75/90/97%of scored budget, if a feasible
global incumbent is near a power constraint, apply the measured source-power
operator to that incumbent. Evaluate through the real Objective. Retain any
better feasible result, but do not install it into a live chain or change that
chain's moments, age, native best-merit state or replacement choice. A separate
probe archive may supply a better incumbent for subsequent probes. Keep100s
total charged work, including host processing and persistence; no admission
after the allowance. Timing can still change native future trajectories.

The trigger times and cap are proposed design choices, not empirically optimal.
This differs from Sunday's A, which improved a same-deme parent and replaced a
due live slot; case2's admitted children never improved the existing global best
at insertion. P targets direct scored improvement and tests the lower-disruption
alternative. It does not promise non-regression: calls displace normal search.

Record each candidate's parent loss, prior global best, actual feasible gain,
charged cost and complete final endpoint. If useful direct gains are absent and
full results do not improve, do not expand P based on local acceptance counts.
P versus historical A is suggestive, not a clean same-trajectory insertion test.

### Q: S plus adaptive coupled optical refinement

Question: is source-only adjustment too restrictive when good designs require
coordinated changes to phase, coupling and power near physical limits?

Use the same independent refinement/archive pattern as P, with no live child
insertion. Propose joint parameter changes from public Objective sensitivity
and optical-power derivatives. Work in coordinates that avoid the previous
asymmetric clipping of normalized finite differences. Use a bounded local step;
compare predicted with actual response, reduce its radius after poor prediction
or infeasibility, and continue only from actually improved feasible trial points.
All actual physical constraints determine acceptance, including constraints not
present in a selected linear-model active set. Record model misses explicitly.

This is a new, proposed repair of the unqualified tangent direction, not a run
of today's failed B. The old derivative check and overwritten-timestamp defect
must both be resolved in new source. Bound total charged branch work at240s
(1.67%of four hours), including timed compilation, derivatives, rejected trials,
recording and any iteration. This allowance is a design proposal informed by
the previous100s probe cost, not a proven sufficient runtime bound. Use the same
five trigger opportunities as P while allowance remains. Freeze numerical step,
radius-update and active-set rules only after mechanics review, before full runs.

Q adapts to measured model accuracy rather than predicting which topology wins
or prematurely killing a slow optimization run. Better geometry is a hypothesis;
this night compares whole policies including their different costs.

## Cases and four-lane timetable

C2/C3 are historical benefit/harm stress cases, not random fresh confirmation.
N1/N2 are placeholders until deterministic public-generator sampling, exact
duplicate/corpus/history checks and available graph-equivalence checks produce
a frozen seed/base manifest. Use permitted public context without scoring to
audit them. No selecting seeds by loss; topology428 remains excluded.

Illustrative allocation start20:30 Berlin. Each cell includes four scored hours
plus a15minute planning allowance for warmup/finalization; queue delays are unknown.

|Wave / approximate Berlin window|Lane1|Lane2|Lane3|Lane4|
|---|---|---|---|---|
|1:20:30–00:45|S / C2 repeat|P / C2|S / C3 repeat|P / C3|
|2:00:45–05:00|Q / C2|Q / C3|S / N1|P / N1|
|3:05:00–09:15|Q / N1|S / N2|P / N2|Q / N2|

Report around09:30–10:00 if preparation and scheduling allow. Three04:35
allocation ceilings total13h45 per lane: a20:30 first allocation could finish
at10:15 if all consume their ceilings, before extra queue gaps. A21:00 start
shifts that ceiling to10:45. No shortened science to meet10:00. This schedule
does not assert live capacity or that both implementations can qualify by20:30.

Freeze all methods, cases, schedules and gates before full results. Later waves
are not chosen from noisy first-wave winners. Shared S controls may start while
new methods qualify only after the complete prospective comparison is frozen.

If Q cannot qualify before the launch decision, the alternative to review before
any full endpoint is six S/P pairs: C2,C3 plus four new cases. That uses twelve
runs, grows the control bank to eight cases, and gives P six paired cases.
It must be recorded as the chosen design before dispatch, not silently selected
after observing losses. Never run an unqualified method to fill a lane.

## Readiness and morning decision

Before launch: new source and exact resource preregistration; complete unit/state
and accounting tests; source-bound zero-Objective infrastructure gate; mechanics
checks on C2/C3 for each new operator under nominal14400s schedules; proof of
finite derivatives and scale-consistent directional checks for Q; true feasible
trial logging; unchanged live state in P/Q; durable raw and failure receipts.
Short mechanics losses do not rank methods or reject their four-hour potential.

Repair future reconstruction validation first: exact raw hashes remain mandatory;
cross-platform transcendental recomputation needs a justified, tested numerical
comparison with separate supplemental receipts. Preserve Sunday's frozen code,
failed validations and raw. Distinguish outer/inner timing fields in Q.

Primary comparison uses each policy's overnight result minus the same case's
overnight S result. Report four individual deltas and their equal-case mean,
then separate the two stress cases from the two fresh cases. Compare historical
S separately; do not choose whichever baseline makes a challenger look best.
Missing endpoints leave the panel incomplete. No best-repeat selection.

A proposed−0.01 mean margin identifies a lead for broader confirmation, not an
official score rule or upload authorization. Report harm and influential-case
sensitivity, without inventing a win-count veto. One large win can legitimately
help the mean, but warrants replication. An ambiguous result keeps S and the
uncertainty; a loss does not get rescued by its best topology.

After a separately authorized launch, a30minute exact-ID heartbeat retains all
outcomes and notifies on material failures, wave completion or required action.
No automatic retry, requeue, resource expansion, cleanup or upload. The morning
report includes full timetables, actual cost, validation status, paired effects
and the next decision. No heartbeat has been created for this planning turn.

## Evidence and conceptual limits

- [Completed Sunday raw review](2026-09-27-sunday-final-review.md)
- [Why the previous tangent gate failed](2026-09-27-sunday-mechanics.md)
- [Topology sampling and control reuse](2026-09-27-control-reuse-and-sampling.md)
- [Existing dynamic-policy history](2026-09-07-meta-control.md): restarts and
  extrapolated ranking already exist; an adaptive label is not a new mechanism.
- [Freeze-Thaw](https://arxiv.org/abs/1406.3896) uses partial learning curves to
  decide pause/resume; [PBT](https://arxiv.org/abs/1711.09846) adapts hyperparameter
  schedules over a population. These establish distinct forms of adaptation in
  their studied settings, not evidence they improve this optical objective.
  Today's late breakthroughs argue for testing our complete four-hour policy
  rather than assuming early rankings can safely allocate the whole night.
