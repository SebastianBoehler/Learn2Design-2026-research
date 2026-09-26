# Flight research: three different routes to a better four-hour result

September 23, 2026. This is the reasoning behind FLIGHT-SEARCH-001, not a result
announcement. The [frozen protocol](../../lab/flight_search/preregistration.md)
controls execution; the [accepted job schedule](2026-09-23-flight-schedule.md) and
[STATUS](../../STATUS.md) record observed scheduling state.

All18science arms are accepted. All three ten-minute A100 pilots passed exact
mechanics replay; first full DE/COUPLING/JOINT arms entered scoring at
09:50–09:51Shanghai onSeptember23. Four-hour results are pending.

## What changed our thinking

We now have complete scalar improvement curves for all eight overnight arms.
RELAX, EXCHANGE, SPG and MATURE each lost to native Adam on both reused cases.
The [curve analysis](2026-09-23-overnight-curve-analysis.md) preserves the numbers,
source identities and evidence limitations. Full raw local replay remains pending.

The important lesson is about time and search structure. Fixed proposals on case
423 initially looked worse, overtook native after 74.8 minutes and finished much
better. RELAX on 424 initially looked better and finally fell behind after 102.5
minutes. Protecting a trial for an hour activated as designed in MATURE, but did
not establish benefit. SPG rejected over 92% of trial slots, suggesting costly
step/acceptance mismatch; this does not diagnose a physical cause.

We should therefore test complete search policies at four hours, preserve strong
comparators and reserve new cases. More elaborate population management alone is
not supported by these eight outcomes. They do not establish an Adam ceiling or
reject every method in these families.

![Measured overnight incumbent curves](figures/2026-09-23-overnight-curves.png)

## 1. DE: learn proposal directions from the population

**Hypothesis.** Good designs differ along combinations of coordinates. Independent
random perturbations may disrupt those combinations. Differences between existing
population members might provide more useful directions without fitting a model
or computing extra derivatives.

**Mechanism.** Start with 16 designs selected by the native initialization screen.
A child combines one parent's coordinates with a scaled difference between two
other population members, followed by crossover. Give that child 128 gradient
updates, evaluate its actual state, then compete against its parent with physical
feasibility first. Keep matching parameters and optimizer memory together. At
three hours, stop producing new children and spend the last hour refining the
surviving population.

**What we hope to see.** Children enter genuinely useful basins; a few surviving
lineages produce new best feasible designs, including late gains. Population
spread should remain useful rather than collapsing into redundant copies. The
main performance question is whether those gains repay the gradients spent on
losing children relative to native, fixed proposals and the submitted algorithm.

**What would weaken it.** Mostly rejected children, disrupted good parents, or
higher evaluation throughput with worse four-hour endpoints. Even a win would
not prove that difference directions caused it: a later matched-cost direction
scrambling experiment would isolate that claim.

**Novelty.** Differential evolution and local refinement are established ideas.
The new experiment here is their explicit integration with logged physical
feasibility, finite child refinement, complete optimizer-state inheritance and a
fixed late refinement phase under this competition's clock.

## 2. COUPLING: approach extreme mirror settings gradually

**Hypothesis.** Extreme reflectivities can create sensitive, sharply conditioned
optical configurations. Temporarily excluding the outermost part of the allowed
reflectivity range might offer an easier path into a useful basin before those
extremes become available. This is a physical motivation, not a measured landscape
explanation for the previous failures.

**Mechanism.** Run 16 persistent designs. For the first half hour, reflectivity
coordinates can explore only the middle 80% of their allowed normalized interval.
Then gradually open that interval, restoring the entire original domain by two
hours. Coordinate changes preserve each current physical setting and reset only
the affected optimizer moments. Other physical roles and the actual loss and
feasibility calculation are unchanged. The final two hours optimize the full
original problem.

**What we hope to see.** Stable progress during opening, useful improvements near
or after access to formerly excluded settings, and stronger final feasible loss.
The physical-point continuity checks establish that opening the coordinates does
not accidentally kick designs elsewhere.

**What would weaken it.** Removing useful initial extreme configurations, slowing
progress so much that the last two hours cannot recover, or repeated opening
without better endpoints. Later clipping-only and reset-only controls would
separate the interval schedule from its accompanying initialization and state
changes.

**Novelty.** Continuation and coordinate transformations are established. Here the
specific hypothesis is reflectivity-range continuation while evaluating the
unaltered public objective throughout. It is not a new optical theorem, a changed
topology or a claim to have reconstructed the simulator's internal field operator.

## 3. JOINT: preserve complete examples instead of averaging them

**Hypothesis.** Useful donor designs may occupy several different modes, with
important relationships among their parameter roles. Pooling endpoints or using
marginal summaries can blur incompatible solutions. The available data support a
careful empirical proposal distribution more directly than a learned controller
that predicts the value of unobserved future actions.

**Mechanism.** Retrieve nearby public donor topology groups. Give each group weight
independent of how many rows it contains, retain up to four diverse good actual
endpoints, and transfer matching roles jointly. Generate 1,024 proposals using
narrow jitter, wider jitter and a uniform component. Evaluate them exactly, then
keep eight strong starts and eight diverse starts from the better candidates.
All 16 receive uninterrupted, quiet Adam refinement for the remaining clock.

**What we hope to see.** Several donor modes survive initialization; selected
starts are both good and different; some mature into better final designs rather
than merely winning the first few minutes. Improvement on reserved cases matters
more than a retrospective win on reused cases.

**What would weaken it.** Excellent initial loss followed by weak final progress,
redundant starts despite the diversity rule, or gains confined to one familiar
case. A later factorial comparison must separate the prior from persistent quiet
refinement; coordinate scrambling at matched marginals would test joint structure.

**Novelty.** This is a new empirical-prior configuration in our work, not a new
neural architecture or an invention of transfer learning. Its deliberate choices
are group balancing, multiple real endpoints per group, joint role transfer and
long protected refinement. The donor data mostly have one endpoint per exact
topology, so they cannot teach counterfactual continuation decisions reliably.

## What the schedule can answer

Three independent A100 lanes each begin with a ten-minute mechanics pilot. Those
pilots test legality, compilation, memory, finite gradients and exact replay;
early loss does not select or reject an algorithm. Every planned scientific arm
then gets the full 14,400-second scored horizon.

| Stage | Lane 1 | Lane 2 | Lane 3 |
|---|---|---|---|
| Reused case 423 | DE | COUPLING | JOINT |
| Reused case 424 | DE | COUPLING | JOINT |
| Reserved case 425 controls | Native | Fixed proposals | Submission 213 method |
| Reserved case 426 controls | Native | Fixed proposals | Submission 213 method |
| Reserved case 425 candidates | DE | COUPLING | JOINT |
| Reserved case 426 candidates | DE | COUPLING | JOINT |

That is 18 four-hour arms, plus three mechanics pilots and their infrastructure
probes. Slurm dependencies keep concurrency at three and survive laptop
disconnection. Failed validation prevents successors on that lane; there is no
automatic replacement. A new scored arm cannot start at or after September 24,
16:00 Shanghai / 10:00 Berlin. An already-started arm keeps its full four hours.

Cases 423/424 diagnose continuity with existing evidence. Cases 425/426 are
reserved before scoring, checked against historical exact topology/base identities
and excluded from donor retrieval. Graph-equivalence closure is not certified:
this is an exact-topology-disjoint breadth check, not proven graph-disjoint or
hidden-task confirmation. One optimizer seed and two reserved cases give limited
uncertainty information. Close gains need later independent repeats.

Report each candidate's per-case differences, equal-case mean and worst harm
against all three controls, separately for reused and reserved cases. A candidate
becomes a follow-up priority only if it clears the frozen gain/harm criteria; no
result automatically authorizes submission replacement or further compute.

## Why these three, and what remains open

They test distinct possible bottlenecks: proposal geometry, physical coordinate
conditioning and the information retained in initialization. Each uses the actual
public API and existing affordable gradient path. Their differences are large
enough to make a full-budget comparison informative, while allowing source-specific
replay and A100 mechanics validation before the scientific arms.

Normal/tangential constrained optimization, scalar physical block profiles and
reduced curvature methods remain live research ideas. They need validated auxiliary
derivatives or runtime/memory measurements before they can be fairly scheduled;
we have not rejected them on short-run loss. Large learned continuation models
also need action/future-outcome data that this endpoint corpus does not provide.

Independent reviews: [systems](2026-09-23-flight-systems.md),
[physics](2026-09-23-flight-physics.md), [ML](2026-09-23-flight-ml.md),
[mathematics](2026-09-23-flight-mathematics.md). Literature access and version
limitations are recorded in those reviews and the [companion access record](2026-09-23-flight-literature-access.md).
