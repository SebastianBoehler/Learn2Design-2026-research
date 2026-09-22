# PROJECTED-SEARCH-003: third geometry lane

The user explicitly added a third independent lane with two four-hour runs,
423 then424, alongside the separately frozen RELAX/EXCHANGE two-lane schedule.
Only this additional two-arm lane is authorized here. At most three science
GPUs in aggregate, no automatic retry/expansion, heartbeat, cleanup or submission
change. Earlier two-lane source40f8e534af9596685ea46ce07f4a246806d1c3d11fceca3cb40809a54d37d808
and its authorization/receipts remain unchanged.

## Question and controls

Does a different coordinate geometry with inexpensive spectral steps and
nonmonotone admission search more effectively than logit-space Adam or L-BFGS?
Both physics and mathematics reviewers proposed this branch. QN's plateau does
not establish that sigmoid saturation caused it. This is a prospective test of
a complete alternative policy, not confirmation of that explanation.

Use exactly the same public Objective,1024-point native screen,16initial logit
vectors, topology/optimizer/proposal identities and four-hour scored budget.
Optimizer seed199682+topology, proposal seed200682+topology. Native source and
423/424 controls are pinned in prior.json; complete fixed+Adam references in
strong-reference.json. Cases are reused development cases, not untouched tests.
The native numerical guard is unchanged: exact parameter/fingerprint/feasibility/
start/identity fields, scalar initialization absolute tolerance1e-12,relative0,
identical nonfinite categories and full stable/default merit ranking. Reconstruct
each run's own endpoint exactly. Previous raw-array transfer remains independent.

## Normalized-coordinate spectral projected policy

Operate sixteen independent chains using normalized physical coordinates
u=sigmoid(x), with x still passed to the ordinary public logit-mode Objective.
At the evaluated point compute g_u=g_x/[u(1-u)], where g_x is the actual public
gradient. This is a chain-rule change in the optimizer's coordinates, not a
new simulator or surrogate. Use the actual u for this derivative, not a clipped
stand-in. No private model access, new raw callable, custom JIT or preclock work.

Preserve native initial x exactly, including a few u outside the proposed
interior box. For nonzero moves project proposed u to[1e-12,1-1e-12]. Exact
physical endpoints0/1 are NOT explored; this tests normalized interior geometry.
A zero gradient produces no move and retains its existing x. Nonpositive or
nonfinite sigmoid Jacobian, nonfinite gradients, or overflow fail explicitly.
Log transformed-gradient norms and displacement for later conditioning analysis;
small logit gradients alone do not imply stationarity in physical coordinates.

Initialize each spectral step so the first normalized displacement is at most
.02 in infinity norm. For accepted displacements and newly evaluated gradients,
use the positive-curvature Barzilai–Borwein step(s·s)/(s·y), clipped[1e-6,1e2];
otherwise retain the previous scale. Propose clip(u-alpha*g_u,box)-u, cap its
infinity norm at.05, then reproject the trial to the box and map back by logit.
Reprojection handles native initial points slightly outside the interior box.

Each sweep requests all16 current gradients, then all16 trial values. These are
four full gradient batches4 and two full value batches8, with no active-mask
padding or inner backtracking. Accept a finite trial only if its total loss is
at most the maximum of the last8 accepted losses plus1e-4*g_u·displacement.
On rejection retain the current state and halve alpha for the next sweep.
The separate per-chain rejection floor is min(1e-16,initial_alpha), retained
until restart; it never increases a rejected initial step below the BB floor. Recompute gradients at accepted coordinates on the next
sweep; never reuse an old-point gradient as though evaluated at a new point.
The best feasible archive includes all actually logged trials, accepted or not.
Box projection does not enforce power feasibility: actual aux flags determine
the scored result. Scalar total loss drives local acceptance.

At60/90/120/150/180min after the recorded local-search start, restart the four worst eligible chains using their
feasibility-first best archive ordering. A lineage must have lived at least60min.
Use previously unused finite-merit candidates from the original1024-point screen
in stable merit order; mark already selected native starts used. Preserve the
other twelve chains' full states. Reset the replaced lineages' step/history/
gradient-memory state explicitly. The last event is180min after local-search start, triggered on its first
completed sweep. Consume each event once. If fewer than four are eligible,
record a skip rather than deferring or replacing an immature lineage. No new
events follow that final scheduled event.
Do not invent a score for a proposed or unevaluated state.

This bounded one-trial policy differs from published full spectral projected
gradient line search. Its convergence assumptions are not established for this
finite-budget constrained simulator. Population restarts are an additional
whole-policy change; a win cannot be attributed solely to coordinates.

## Exact scope and decision

Galvani/mlcloud-galvani, gfh527/gehler, a100-galvani,normal. Science1A100,4CPU,32G,
04:35 allocation each,14400 scored seconds each. Own zero-evaluation infra probes
1GPU,2CPU,8G,00:05. Probe0 has no dependency on the two other lanes; science0 after
probe0; probe1 after successful science0; science1 after probe1. Maximum allocation
9h20GPU including probes. No shortened arms or substituted topologies. Slurm
dependencies own continuation without the laptop. Queue/setup delay is not scoring.

Freeze all scientific/controller bytes only after focused tests and independent
review. Tests include analytic chain-rule examples, accepted-state secants,
nonmonotone history, positive/nonpositive curvature, projection, full batch shapes,
restart survivor/reset invariants and partial gradient/value budget exhaustion.
Retain and replay exact evaluated points, gradient/value calls, update clocks,
acceptance, step sizes, restart provenance, losses/feasibility and full curves.

Report4h paired effects against native and fixed+Adam, early/full cutoff curves,
useful-gradient and trial-value throughput, accepted/trial ratio, restart benefit
and normalized/logit-gradient diagnostics. Compare wall-clock costs directly:
the additional value calls may outweigh improved step geometry. Frozen native
screening gate: mean delta<=-.01 and worst harm<=+.02. A native-only pass does
not establish strongest-policy superiority; report paired fixed+Adam mean too.
No automatic promotion or continuation. A later matched-coordinate ablation and
untouched topology panel would be needed for mechanism and generalization claims.

Source-specific archive/identity, exact accounting once under the shared usage
lock, and raw/controller/log retention follow docs/operations/mlcloud.md.
The reused deployment helper may use a landscape-search directory prefix;
PROJECTED-SEARCH-003 experiment/source/nonce/job identities remain authoritative.
