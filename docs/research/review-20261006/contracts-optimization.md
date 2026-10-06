# MTB local engineering closure

October 6, 2026. Implementation follows the parent's explicit method decision,
after the independent Elias, Jonas and Nadia reviews. Those reports describe
the pre-change draft and retain its objections. No cloud launch, source freeze,
real Objective call, submitted-artifact change or cleanup occurred in this review.

The chosen hypothesis is the **whole batched-continuation/recovery policy**,
not curvature efficacy. Earlier QN already had caps and safeguards and lost
complete comparisons. Correctness repairs do not erase those observations.
The parent's [sixth-lane protocol](sixth-lane-protocol.md) describes this distinction
and separately owns the four-case admission/scheduling changes.

## Implemented method and package behavior

- L-BFGS directions are capped at the live radius and never enlarged to it.
  Secants require finite arithmetic and normalized positive curvature. An invalid
  stored model or non-descent direction clears memory in the next state, including
  rejected trials. The measured Armijo/radius policy is not a quadratic trust-region
  subproblem solver.
- The initial gradient shortlist requires16 distinct coordinate vectors with
  feasible finite loss and finite nonzero gradients. Exact duplicate points and
  zero/invalid derivatives cannot consume initial slots. This does not certify
  sixteen physically different attraction basins or recover starts outside top64.
- A stalled live incumbent may renew. The separately measured global feasible
  archive continues to protect its best visited point. Healthy renewal admission
  does not itself establish a later improvement from the renewed trajectory.
- Ordinary packaged `MyAlgorithm.optimize(supplied_objective)` creates a fresh
  private evidence directory. The research worker can still declare its exact
  directory. No second Objective, private parameter access or generated optimizer
  module is introduced. Reusing one packaged instance across two fake cases passes.
- Qualification productivity requires a post-screen feasible gain, accepted
  curvature and a later accepted step using a valid nonempty secant model. A reset
  invalid model cannot increment the continued-curvature count. Dense qualification
  replay reconstructs these counts from retained transitions.

## Implemented replay and budget checks

The former blanket64eps tolerance is removed. Same-runtime transition arithmetic
must agree exactly, including dtype and signed zero; exact nonfinite categories
are retained. Another-runtime replay is a separate validation question. GADE's
frozen gate is unchanged.

Call receipts require complete cardinalities, ordered offsets/timestamps, exact
raw loss/feasibility and recorded padded coordinates matching the declared trial.
Winning-call points, loss, feasibility, offset and timestamp survive even when
the remaining requested block cannot fit. The returned archived coordinate is
bound to that winning receipt and the exact raw minimum/evaluation count.

The shared raw trace records scalar/batched loss and feasibility, not independent
parameter histories. Coordinate identity therefore comes from source-bound method
receipts; it is not a second simulator evaluation. No replay calls the Objective.
Science remains sparse: first32/every32 local transitions, all renewals and final
state. This checks retained transitions and consecutive copied states; it does
not reconstruct every unsaved intermediate science update.

## Verification and remaining gates

`lab/tests/test_trust_basin_method.py` covers small steps, ill-conditioned secants,
memory reset, accepted pair continuation, invalid derivative rejection, initial
uniqueness, stalled-incumbent renewal, immutable feasibility arrays, partial
requests, one-ulp replay rejection, receipt cardinality and winning-point tampering.
It also builds/extracts the real package and runs its normal entry point twice
in an isolated process without research setters, and replays a dense600-second
fake qualification with actual recovery and productive curvature continuation.

These are analytic/fake-Objective tests. They qualify implementation behavior,
not GPU runtime, productive optical derivatives or four-hour endpoint quality.
Own allocated infrastructure and own real productive qualification remain required
before science. Full repository audit and frozen source/package readback remain
the parent's admission work. All existing campaigns and N366 remain protected.
