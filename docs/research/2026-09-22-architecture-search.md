# Two architectural hypotheses from three expert reviews

The approved experiment tests two complete algorithms on423 and424, using
fully retained native controls. It asks whether local curvature exploitation
or continued basin discovery improves complete four-hour performance. It does
not assume Adam has reached a ceiling: fixed proposals already produced a large
423 gain while leaving Adam intact, and harmed424.

The kernel reviewer emphasized fixed batch shapes, actual compilation and
synchronization costs, and independent batched L-BFGS rather than sequential
single-incumbent polishing. The physics reviewer checked this against the
actual interferometer model and public Objective interface: sharp resonant
response, coupled optical parameters and power feasibility motivate measuring
curvature, but do not justify invented symmetries or access to private matrices.
The ML reviewer emphasized post-refinement basin value and long-lived search
lineages; early proposal loss alone previously misranked useful starts.

We combine these as two separate policies:

| Policy | Hypothesis | Mechanism evidence |
|---|---|---|
| Eight independent logit L-BFGS chains | Local curvature can turn evaluations into deeper refinement more efficiently | Armijo acceptance, exact accepted-gradient secants, curvature admission, restarts and useful evaluations per second |
| Eight persistent Adam anchors plus eight scouts | Continued exploration can find valuable basins without erasing mature trajectories | One-hour minimum scout lifetime, complete survivor state, refined-archive parents, two replacement cohorts and descendant improvement |

Common initialization is exactly matched to native, including the full1024
screening points and16 selected starts. Population width is part of the policy
comparison, so QN gains would not isolate the mathematical update from the
eight-versus-sixteen chain allocation. Both retain every scored trial, full
curves and proposal/state histories. Short prefixes are diagnostics; neither
valid first-case loss cancels its second case.

These are designed policies, not trained meta-learning. The data are intended
to make later cost-aware algorithm selection or learned basin utility possible:
condition on public topology/parameter features and early trajectory evidence,
predict improvement after a fixed remaining refinement budget, and evaluate
on topologies excluded from policy/model development. Current endpoint files
alone do not identify counterfactual allocation benefit.

Both new lanes start immediately after their own infrastructure gates; existing
U420 is explicitly allowed as a temporary third lane. Each new lane has two
four-hour scored runs with scheduler dependencies. Queueing/setup extend the
wall-clock timetable. The user authorized this schedule; GPU totals are
accounting, not a standing cumulative cap. No heartbeat is enabled.

The exact protocol, decision thresholds and runtime contract live in
[preregistration](../../lab/architecture_search/preregistration.md).
The reviews include terminology grounded in primary research:
[kernel](2026-09-22-kernel-redesign.md),
[physics](2026-09-22-physics-redesign.md),
[ML](2026-09-22-ml-redesign.md), and
[independent implementation review](2026-09-22-architecture-adversarial-review.md).
These sources motivate hypotheses; none establishes a hidden leaderboard rank.
