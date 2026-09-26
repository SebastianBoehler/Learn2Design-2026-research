# September 24: full-data review and next three-lane test

**11:27 Berlin update:** The user chose a cheaper development sequence before
the fresh-case science jobs started. All six Q/S/U full arms and six smokes on
427/428 were [cancelled at zero runtime](../../run_data/next-search/pivot-cancellation-20260924.json).
The Q425 mechanics pilot completed and passed the independent raw-array check.
The replacement [Q development protocol](../../lab/quota_dev/preregistration.md)
has all three full arms running since 11:26 Berlin on already measured 423,
425 and 426, using the historical controls there;
427/428 remain untouched for later generalization. The historical plan below
explains the original paired design, not active science.

The current competition artifact is submission 213. Its official Round 2 score
was 0.178576, rank 10/60. This is the only official ranking evidence we have.
The completed four-hour Galvani A100 panel on the newly reserved 425/426 cases
gives submission 213 an equal-case mean of 0.141641. Fixed proposals wins 425
(-0.032796 versus 0.000662) but loses 426 (0.404380 versus 0.282620), leaving
its pair mean at 0.185792. The DE, COUPLING and JOINT rewrites all lose to 213 on
both fresh cases. These are valid full-horizon results; they do not establish
that a different implementation of each family cannot work. See the
[final panel](2026-09-24-flight-final-results.md) and the
[full retention receipt](evidence/2026-09-24-full-retention.json).

Four independent [mathematics](2026-09-24-next-mathematics.md),
[ML](2026-09-24-next-ml.md), [physics](2026-09-24-next-physics.md) and
[systems](2026-09-24-next-systems.md) reviews inspected the retained arrays,
mechanism events, objective curves and public challenge contract. The raw files
total 8.22 GB and remain local, with source/clock/endpoint/array checks. Exact
cross-platform transition replay is qualified by floating-point differences;
these are not new simulator evaluations. The IU library gave authenticated
access to the original [Storn–Price differential evolution paper](https://doi.org/10.1023/A:1008202821328),
retained locally; it clarifies that our bounded small-population hybrid did not
reproduce classical DE. The physics reviewer also read relevant full-text
sections of [Buonanno–Chen](https://arxiv.org/pdf/gr-qc/0208048) and
[Kimble et al.](https://arxiv.org/pdf/gr-qc/0008026): they motivate coordinated
optical-parameter and squeezing/power tests under narrow model assumptions,
not a universal UIFO shortcut. The organizer's
[public challenge description](https://github.com/artificial-scientist-lab/Learn2Design-2026)
informed the reviews. No paper demonstrates a competition gain for our methods.

## What the data says about the bottleneck

Fixed proposals U samples 8,192 extra points around four original donor centers,
then refines the best admitted starts. On 425 and 426, all 16 starts came from
proposals: none survived from the original native screen. On 426, all 16 came
from one proposal island. That offers a concrete failure hypothesis: a proposal
screen can monopolize the entire four-hour refinement portfolio and remove a
useful alternate region. It is not a proven cause, because winning fixed U423
also selected all 16 from one island. On 425/426 U's initial best proposals
improved the screen, but the final outcomes diverged. Starting loss is a poor
stand-in for four-hour continuation value.

The other rewrites provide different information. COUPLING clipped roughly
83–88% of donor reflectivities to its new interior chart; the affected
coordinates barely moved in its first wave. Its result is evidence against that
implemented projection, not against every physics-guided continuation. DE did
perform tournaments and replacements, but with 16 parents in a roughly
200-dimensional space and short local lives; its failure does not reproduce a
standard DE population. JOINT's nominal uniform-exploration points never reached
its selected starts, so its distribution changed without preserving those
lineages through refinement. No single mechanism explains every endpoint.

## The original fresh panel, cancelled before science

The preregistered [NEXT-SEARCH-001](../../lab/next_search/preregistration.md)
would have compared Q against S (submission 213) and U (unmodified fixed
proposals) on two untouched exact-topology cases, 427 and 428. It specified six
four-hour arms on **three concurrent GPU lanes**, two sequential waves. All 14
jobs were accepted on Galvani before the twelve dependent smoke/science jobs
were cancelled; the [exact job IDs](../../run_data/next-search/deployment.json)
and cancellation receipt are durable. The 1,200-second Q425 pilot continues as
a mechanics check; its loss is not performance evidence.

Q keeps U's same 1,024 native screening points, 8,192 scored fixed proposals,
four proposal centers, seed and native Adam executor. It changes **admission**:
among the 1,024 points handed to the optimizer, it reserves 256 native-screen
points and 192 per proposal island. Its 16 initial refinement starts include
four native and three from each island. Within each origin, it chooses strong
actual-merit candidates and then spreads remaining picks in native parameter
space. Real objective values and feasibility are retained; there is no surrogate
score or free target-instance query. The hypothesis is that paying the same
proposal cost while preserving alternate starting lineages reduces topology
specific harm. We hope Q keeps U's 425-like gains and avoids its 426-like loss,
but the 423 counterexample makes this uncertain. Later native replacement can
still eliminate a lineage; this is an admission intervention, not lifetime
protection.

| Lane | First wave: 427 | Second wave: 428 |
|---|---|---|
| 1 | Q | U |
| 2 | S | Q |
| 3 | U | S |

The intended comparison would have matched each method's base topology and
optimizer/proposal seeds within a wave, 14,400 scored seconds, one A100 and the
same runtime class. Two 04:35 allocations per lane would have required at least
9h10 plus pilot, probes and queue time. None of those six endpoints exists.

The original design's first wave would have paired Q with both controls on 427;
the second would have added fresh 428. Its frozen engineering signal was both
mean Q−S and Q−U at most -0.01, each
worst per-case harm at most +0.03, and all outcomes feasible and valid. Passing
would justify wider untouched-topology replication and official-hardware
transfer checks; failing would tell us where the chosen quota/executor loses.
Neither outcome alone estimates a ten-case hidden mean, negative official mean,
or top-three rank. The current submission stays unchanged.

## Current development sequence

The active replacement uses three concurrent lanes for Q423, Q425 and Q426,
each for the complete four-hour scoring horizon. Q423 compares with historical
native and fixed controls; Q425/426 additionally compare with the exact submitted
213 controls. Q on each case uses the controls' topology, public base and
optimizer/proposal seeds. There is **no matched submission-213 result for 423**,
so Q−S is reported only on425/426. The pilot and each arm's own infrastructure
smoke remain gates. This yields a first development read in roughly one
04:35 allocation after pilot and probes, subject to queue time. It spends no GPU
on repeated controls or untouched cases. The earlier controls are historical,
single-seed A100 runs, so a promising comparison still requires new cases and
possibly repeats. Further approaches are designs for a later, separate wave;
they are not already running.

## Further methods designed but not scheduled in this window

The reviewers also proposed complete alternatives. These need separate
implementation, predeclared compute and full-horizon controls; their outcomes
must not be implied by Q's test.

- **Refine before admission:** spend a bounded scored budget giving native and
  proposal nominees identical short *actual* Adam continuations, then choose
  survivors by observed feasible improvement and carry their matching optimizer
  state into the remaining four-hour run. This tests whether early trainability
  predicts long-run value better than raw starting merit. A same-compute control
  that ranks by pre-refinement merit isolates the value of the new information.
  We hope to see ranking changes that survive the charged time cost at four
  hours; a pretty early curve without a better endpoint fails the hypothesis.
- **Protected source portfolio:** keep separate native-origin and proposal-origin
  eight-chain populations inside one 16-chain batch, each with the submitted
  mixed-age optimizer. This tests whether diversity needs protection throughout
  search, beyond Q's initial admission. Both-U and both-native partitions would
  determine whether any gain comes from mixing sources or from partitioning
  itself. It may protect poor chains and waste the late budget.
- **Conditional physical profiling:** periodically test legal source-power and
  squeezer-angle/level changes on some chains, accepting only actual feasible
  improvements and charging every evaluation to the clock. This asks if local
  search misses useful optical block combinations. It needs an equal-time
  refinement control and separate power/squeezing ablations; raw arrays do not
  yet diagnose this as the current limiting mechanism.
- **Constraint-aware tangent steps and corrected compression:** one mathematical
  design uses exact public power-constraint derivatives to seek feasible tangent
  descent, with measured solver cost and true-trial acceptance. A separate
  physics repair would use smooth affine reflectivity compression instead of
  the saturation-inducing COUPLING projection. Both are mechanistically distinct
  tests, and neither has a valid four-hour endpoint yet.

The organizer rewards the best *logged, physically feasible* design in a fixed
four-hour budget across hidden topologies. Public corpus/context, batched
evaluation and public derivatives widen the legal design space, but the challenge
wording does not prescribe a learned model or a physics-specific optimizer. The
working principle is to test complete policies for useful progress per scored
second and breadth across topologies, then use ablations to explain a winner.
