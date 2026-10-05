# Independent physics and math review — October 3, 2026

Reviewer: delegated `physics_review`. This records the independent final report.
The original October 2 persona report predates the nine-arm completed campaign.

## Introduced finding

**[P2] End rejection when the minimum radius and parent cannot change.**
`lab/final_round_sg/policy.py` repeated deterministic proposals after a rejection
reached `MIN_RADIUS`. Both the no-proposal and rejected-trial paths continued.
K2 event 02 trial calls21/24/27 have identical physical points and proposal deltas.
Each predicts gain0.25645479784360153 and measures−0.568811762251612.
The two redundant iterations cost1.8219561576843262 scored seconds.
J2/K3 also repeat rejected minimum-radius LP candidates.

An independent in-memory reproducer generated four models/four trials at one
unique point, without simulator calls. The narrow correction ends unchanged
rejection at the floor and continues after accepted parent changes. It changes
future method timing and requires a new package identity and qualification.
The frozen SGR source and results must remain unchanged.

No other introduced physics correctness defect was confirmed in the reviewed scope.

## Raw findings

All nine own frozen validators reproduce. The reviewer independently checked
206 frozen-source files and93 science files. Exact endpoints, source identities
and seeds are in the [evidence map](evidence-map.md).

| SGR case | Models | Trials / unique points | Insertions | Probe seconds |
|---|---:|---:|---:|---:|
| J2, selected | 5 | 0 /0 | 0 | 137.052097 |
| K2, fresh | 5 | 4 /2 | 0 | 171.167428 |
| K3, fresh | 5 | 0 /0 | 0 | 144.388152 |

J2 event02 rejects coordinate98 for a1e−12 chart-floor undershoot of
2.0194839173657902e−28. K3 rejects indices17/78 with undershoot
3.4331226595218434e−27. Neither rejection is an observed physical infeasibility:
no Objective trial evaluated these points. The strict repaired guard behaves as
declared. This is a method limitation, not another confirmed regression.

K2's two distinct feasible points worsen sensitivity at both exercised radii:

| Radius | Predicted gain | Actual gain | Predicted /actual max utilization |
|---|---:|---:|---:|
| .00125 | +.4274427810 | −1.2253155470 | .9964287385 /.8231300027 |
| .0003125 | +.2564547978 | −.5688117623 | .9964287385 /.7438141262 |

Maximum power-prediction errors are .7908961386 and .5716182750 threshold units.
Physical feasibility, legal chart coordinates and finite-scale sensitivity
prediction therefore require separate checks.

The forward sensitivity Jacobian agrees approximately with the reverse gradient
times chart scales: maximum absolute discrepancies about5.06e−7/6.06e−5/8.54e−7
on J2/K2/K3, against row magnitudes2614/13397/2848. This is internal consistency,
not independent finite-difference validation. Several selected coordinates are
saturated; the .001 chart-scale floor can permit a move large relative to their
distance from a boundary. A small radius does not establish local fidelity.

J2's first event changes slot archives. K2/K3 events leave captured optimizer
arrays unchanged. Cold derivative calls exceed nominal60-second targets and are
charged. SGR's favorable endpoint evidence does not demonstrate insertion benefit.

## Recommendation and scope

The physics reviewer favors native continuation, a timing intervention,
archive refresh and a physics intervention from a common complete state.
Existing event snapshots explicitly are not validated resume checkpoints.
State restoration and elapsed-clock semantics must qualify before such a claim.
The coordinator's [cross-review](cross-review.md) distinguishes this causal
research proposal from the immediate complete-policy schedule.

Before attributing geometry benefit, check current-parent directional derivatives,
actual versus predicted sensitivity/power response and unique legal proposals.
Retain all admitted diagnostic samples in scoring, including worsening samples.
Insertion and subsequent native update need their own evidence.

Reviewed: current instructions/contracts/manifest/catalog; previous physics and
recent final/fresh/J2 reports; SG chart/model/policy/algorithm/records; repaired
geometry; NP wrapper; principal tests and changed power-profile/capture paths.
Raw scope: all nine endpoints and nine SGR JSON/NPZ events. Earlier campaigns
are contextual reports here. No cloud access, edits or simulator evaluations.
The reviewer inspected tests but did not run pytest; coordinator regressions
are recorded separately. Hidden-case generalization and H100 transfer remain untested.
