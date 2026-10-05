# ML and strategy review before Round 3

September 27, 2026. Local evidence review and recommendations only. No cloud,
Objective evaluation, model training, deployment or submission action.

## Decision

Keep S213 unless a complete challenger earns replacement. The most defensible
immediate candidate is **S plus the measured source-power operator**, retaining
S's initialization, mixed correction clocks and ordinary population machinery.
This is an interaction hypothesis, not a demonstrated improvement. Reserve a
minority of Sunday for a genuinely different constraint-geometry operator if
its public-API mechanics are ready. A learned allocator is not deadline-ready.

## What I verified

Read the current status, contracts, submission manifest and research guide;
then the [mathematics audit](2026-09-27-astra-mathematics-review.md),
[F/U results](2026-09-27-fresh-panel-fu-results.md),
[H results](2026-09-27-fresh-panel-h-results.md), relevant historical catalog
entries and prior ML reviews. Recomputed all sixteen S/H/U/F four-hour feasible
minima from local `curve.json` rows, retaining only finite feasible values at
`seconds <= 14400`. All matched the reported endpoints. Independently compared
SHA-256 of the four S `selected-starts.npz` and H `power-starts.npz` pairs:
each pair is byte-identical. This is a narrow raw audit, not a new complete
validator or simulator replay. H3 remains provisional after finalization failed.

| Policy | Four-case mean | Delta from S | Interpretation |
|---|---:|---:|---|
| S | .159086 | — | Complete retained reference |
| U | .239771 | +.080685 | No replacement case here |
| F | .237404 | +.078319 | No replacement case here |
| H, including provisional H3 | .150196 | −.008889 | Mixed and incompletely validated |

H's three validated power stages cost 51.849, 54.962 and 56.947 seconds in
total per run. The first retained models have shapes 139×5, 148×6 and 136×7:
many physical constraints, but only 5–7 source-power coordinates. This measured
cost cannot be assigned to a proposed all-coordinate derivative operator.

## The important learning problem

An allocator must predict an action's effect on the final feasible incumbent,
conditional on topology, evaluated parameters, optimizer state, remaining time
and population. Its target is not current loss, immediate accepted improvement,
feasibility frequency or whether a donor lineage eventually wins.

The corpus has useful endpoint supervision for proposal distributions. It lacks
the alternative continuations needed for action values; see the
[data audit](2026-09-21-learning-data-readiness.md). Recent logs add actual
states and lineage, but observing a chosen action and its return does not reveal
what continuing the displaced chain would have achieved. Selection and restart
rules censor those alternatives. More cadence frames reduce descriptive gaps;
they do not create those counterfactual labels. Outcome-triggered frames also
overrepresent successful moments and must be separated from regular samples.

Four recent topology contexts cannot support a source-count router or a learned
choice between S and H. Their hindsight complementarity is real, but allocating
time to both changes their learning-rate trajectories, restarts and maturation.
Even the observed best-of-S/H two-hour prefixes have a worse mean than S at
four hours; the mathematics audit computes this without assuming a free oracle.

The next missing data should follow the decision. For **submission choice**, we
need repeatable complete-policy endpoints. For **operator attribution**, we
need matched intervention/no-intervention continuations from the same state,
with elapsed time and subsequent cost accounted for. For a **learned controller**,
we would later need sufficiently diverse action contrasts and topology/lineage
grouped evaluation. The latter is a separate research program, not Sunday work.

## Lessons that should change our behavior

1. Baseline reproduction and using the actual submission as a comparator gave
   more useful direction than repeatedly beating a weaker local optimizer.
   EXP092–095 and EXP109/112 document that progression. The historical per-case
   best over many methods is an attainability envelope, not one runnable control.
2. Endpoints, local mechanisms and explanations are different claims. F's
   donors survived and H's steps improved sensitivity; neither fact establishes
   a better complete policy. Identical H/S starts directly contradict the earlier
   explanation that H simply lacked S's donor initialization.
3. Early ranking is an unreliable elimination target here. F leads S on lane 1
   at hours 2 and 3 and loses at four; U/F miss S's much earlier lane-3 gain.
   A measured delay and a missed region require different hypotheses. Neither
   establishes that all early losers should receive more compute.
4. Execution variability is decision-relevant. P426's .154376/.405114/.375429
   endpoints defeat its original .005108 superiority claim as reliable evidence.
   That observed spread is not a universal error bar for every policy/topology.
5. Small-panel optimism and proxy substitution are recurrent failure modes.
   EXP099/100's feature/scaling work was surrogate evidence, not a four-hour
   search gain. EXP062 remains a short-horizon finding with its original gate,
   not a full-budget rejection of learned proposals. New labels should preserve
   those scopes rather than rehabilitate or reject entire families by analogy.

## A bounded Sunday/Monday allocation

Planning assumption: four lanes, at most eight Sunday four-hour arms and two
or three Monday arms; reuse the existing S bank, with no new controls. Queue,
setup and retention add time beyond the two Sunday four-hour scoring waves.

| Window | Four complete arms |
|---|---|
| Sunday wave 1 | S-plus-power on lanes 0, 1, 2, 3 |
| Sunday wave 2 | Same candidate repeats on lanes 2, 3; tangent candidate on lanes 2, 3 |
| Monday | Same S-plus-power repeats on lanes 0, 1; optional third decision-sensitive arm |

This allocates six Sunday arms to the main candidate and two to the distinct
idea. The two Monday arms complete two whole four-case main-candidate panels.
Freeze policy, lane choices and analysis before Sunday's first results. Lanes
2/3 are deliberately selected historical H benefit/harm extremes; the tangent
pair is a stress test, not a representative mean or a submission qualification.
If tangent mechanics are not ready at source freeze, spend its two slots on the
remaining main-candidate repeats. Do not delay the tested main implementation.

Report each complete replicate panel mean; then average repeat endpoints within
each case and average the four cases equally. Sunday's repeated cases must not
receive double weight. Require a practical improvement fixed in advance and
agreement of complete replicate panel directions before treating this as a
credible development gain. Report worst harm without inventing an official
harm veto. The frozen S endpoints remain single executions, so challenger-only
repeats cannot measure S's own variability. Adaptively reused public cases and
A100 execution also leave hidden-topology/H100 transfer unresolved.

## Implementation and novelty boundaries

The S-plus-power candidate must specify child coordinates, moments, age and
slot identity together. H's coordinate-lifetime code cannot silently replace
S's mixed clock rule. Keep the parent and global feasible archive, but recognize
that replacing another slot can still discard a future winner. Added work also
changes wall-clock learning rates: this preserves S's policy structure, not its
unobserved exact trajectory. Local acceptance is a mechanics gate only.

The distinct branch should test movement along active optical constraints,
including non-power coordinates, rather than another donor quota. The existing
SPG implementation projects into the parameter box; its four-hour loss does not
test this optical-constraint tangent operator. However, the documented Objective
has no `auxJacobian()` method. A legal implementation differentiates continuous
leaves of `value_function_aux()` after `start_logging()`, pays custom compilation
and derivative cost, then evaluates/logs actual trial feasibility. Boolean aux
leaves must not be mistaken for differentiable constraint functions.

Before scheduling that branch, settle bounded active-constraint selection,
derivative sign/coordinate conventions, singular or zero-direction handling,
and the maximum charged work. A small active-set VJP is worth considering;
a full roughly 150×190 Jacobian is not supported by H's 55-second cost evidence.
No retained Jacobian/rank/cost measurement currently makes the new branch ready.
Mechanics/cost diagnostics may reject a broken implementation; a short loss
prefix cannot reject its four-hour algorithm family.

The deadline favors one integrated candidate plus one bounded exploratory
question. It does not favor fitting a controller, adding several interacting
changes, or selecting a topology-specific rule from four observed outcomes.
