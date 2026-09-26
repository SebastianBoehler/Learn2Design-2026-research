# Where the next searches can move

This is a teaching companion to the [living paper](../../technical_report/main.tex),
written while `FOLLOWUP-WAVE-001` is running. It explains the *registered
methods and the outcomes we will inspect*. The two new landscapes below are
analytic sketches, not projections reconstructed from detector evaluations.
The measured curves near the end are from completed older runs, not forecasts
for the running jobs. [Campaign protocol](../../lab/followup_wave/preregistration.md),
[current status](../../STATUS.md), and [prior raw synthesis](2026-09-25-followup-synthesis.md).

## First, what counts as winning?

A design is a point in a parameter space with about 183 or 194 coordinates on
these cases. The Objective returns a loss and a separate physical-feasibility
flag. We keep the **lowest loss among designs actually scored as feasible by
the four-hour cutoff**. The active chain may wander to a worse point; its best
feasible *archive* can still improve. A beautiful low-loss point outside a
power limit contributes nothing to the score.

The paper's search picture is the right starting abstraction:

![The paper's illustrative search plane and policy loop](../../technical_report/figures/search_reasoning.png)

Read the left panel as two possible regions to discover and refine. The dashed
line is a *jump in where a chain begins*, and the solid line is *local motion
after that jump*. The right panel says that a search policy controls positions,
Adam memory, archives, and the time spent choosing and refining them. All of
those decisions consume the same scored clock. Its contours and paths are toy
geometry; the real feasible set is neither a known pair of bowls nor a known
smooth two-dimensional boundary.

## The five methods, on one map

| Method | How its 16 search chains begin | What can change later | Question answered |
|---|---|---|---|
| **N** native | Screens 1,024 native designs and starts 16 native Adam chains | Native selection and local updates | What does the simple parent achieve with the same case and clock? |
| **U** fixed proposals | Screens native designs, scores 8,192 generated proposals, then chooses 16 starts from the combined handoff pool | Local Adam refinement | Does paying to search for better starting regions beat N? |
| **P** protected portfolio | Acquires the same two candidate sources, then starts eight native and eight proposal chains | Keeps the groups protected and can insert a retrieved public donor into a restarted chain | Does keeping both regions and later donor jumps help? |
| **F** faithful donor | Exactly P's initial acquisition and split | For donor birth numbers 0, 2, 4, … places the chain at the exact donor; odd births use P's noisy birth | Was the donor's useful location being lost at birth? |
| **H** headroom power | Exactly N's native start | At four scheduled times, tries a measured, constrained move in five source-power coordinates | Can it improve a feasible parent by sliding along a power boundary? |

```mermaid
flowchart LR
    A[Native screen: 1,024] --> N[N: 16 native starts]
    A --> G[Generate and score 8,192 proposals]
    A --> U[U: select 16 from joint pool]
    G --> U
    A --> P[P: 8 native + 8 proposal]
    G --> P
    P --> F[F: P with alternating exact donor births]
    N --> H[H: N with scored power-boundary trials]
```

The experimental contrasts are therefore **F versus P** for the donor-birth
change and **H versus N** for the added power intervention. U on 425/423 and N
on 426 are strong alternative frontiers: a gain over a parent can still fail to
beat the best complete method we already know on that case. Differences in
acquisition, extra scoring, capture overhead and elapsed-time schedules remain
part of each *whole policy* comparison.

## F: an exact donor birth, rather than a displaced one

![Toy contours showing exact and noisy donor births](figures/followup-donor-geometry.png)

Imagine that the public corpus identifies a promising donor design **D** in a
useful region. P's restart converts D to the optimizer's unbounded coordinates
`z`, then begins at `z_D + σξ`, with `ξ` a Gaussian draw. The orange diamond in
the sketch shows one possible displaced birth. This displacement can explore
nearby territory; it can also discard precisely the donor location that was
worth retrieving. Near a parameter bound, the sigmoid map from `z` back to a
physical parameter can compress or skew the displacement, so distance in `z`
is not a reliable physical-distance measure.

F alternates: even-numbered donor births use `z_D` exactly (green), odd births
use P's `z_D + σξ`. It still consumes the Gaussian draw on exact births, and
its starting acquisition, protected groups and optimizer are otherwise P's.
The green and orange arrows are **possible refinement paths**, not observed
paths or a claim that green wins. Once the birth differs, later gradients,
selection and donor choices may diverge. A same-seed pair is not an identical
trajectory with just the endpoint swapped.
This particular sketch deliberately depicts the failure mode F tests: a
perturbation away from a good donor. A different surface could make P's
perturbation the useful move.

The sharp test is local: did exact births happen, and what were their actually
scored 1-, 32- and 256-update returns? We can describe those beside P's
displaced births, though post-birth paths are no longer paired counterfactuals. The
four-hour test is separate: does F finish below contemporary P **and** the
strongest relevant case frontier? F could improve many birth returns yet lose
the final score if perturbations were useful exploration, the original donor
was poor, or the changed search path consumed useful time.

## H: a small move along the power boundary

![Toy power constraints and a scored feasible step](figures/followup-power-geometry.png)

The green area is a toy intersection of two power limits. Lower contour labels
mean better sensitivity-derived loss. A naive downhill arrow may cross the red
physical boundary: lower loss without feasibility is worthless. In completed
data, the sampled feasible winners were already at about **97.9–99.9% of a
hard power limit**, and sampled infeasible 425 points often exceeded detector
power. That motivates a *test* of edge-following; it does not show that source
power alone is the bottleneck.

H starts from N's 16 chains. At scored seconds 1,800, 3,600, 5,400 and 7,200,
it examines up to four distinct, already feasible near-boundary parents. For
each parent it scores the parent and symmetric `±0.001` normalized probes in
each of **five** public source-power coordinates; only two combinations fit in
the drawing, and the displayed probe spacing is exaggerated. Those scored
responses estimate a local loss slope and the change in *each* power element.
H solves for a small direction, capped at radius `0.02` in normalized units,
whose **linearized** power predictions stay feasible. This is a local tangent
calculation, not a map of the real feasible set.

Then comes the essential physics check: H scores the full candidate and, if
needed, a half step through the actual Objective. It inserts a child into a
weak nonparent chain only when that **actual** result is feasible and strictly
better in sensitivity and loss. The parent is not overwritten by this
insertion. Adam moments and correction age reset only for changed child
coordinates. Scheduled model and trial work is capped at 1,440 scored seconds;
routine bookkeeping is also charged by the clock.

Here we expect to learn whether H can find any useful constrained direction,
how often the linear prediction survives the actual physical check, and what
the intervention costs. A feasible accepted child is a mechanism success; it
does **not** prove H's complete four-hour policy beats N, let alone U. The
2,400-second pilot checks that a scored model is built in episode one; its
early loss is not an endpoint gate.

## Where the meta-learning idea enters

![The outer policy question and one topology's inner search](figures/followup-meta-loop.png)

The **inner loop** is the four-hour search on one topology: evaluate designs,
update 16 chains, possibly restart or insert a child, and retain the best
feasible result. The **outer question** is which search policy should be used
across topologies. Given public topology context, the current search state and
time remaining, should a policy pay for new starting regions (U), preserve two
regions and try a donor jump (P/F), try a power-edge move (H), or continue
native refinement (N)? The reward that matters is the final best feasible
loss *after paying for the action*, not how attractive its immediate candidate
looks.

The orange box means **cases we reserve from our own tuning**, such as public
topology seeds 427/428; it does not mean the competition evaluation. Our local
423/425/426 runs and possible later 427/428 runs instantiate the public
`UIFOProblem(topology_seed=...)` API. The released `dataset.h5` is a separate
public corpus of optimized designs that P/F can use as donors. A reserved
public case can still share an exact or equivalent topology with that corpus;
we have not established graph-disjointness merely by reserving its seed.

This is a **meta-learning framing**, not a claim that F or H is already a
trained meta-optimizer. Their choices are hand-designed and tested on reused
development topologies. U's proposal generator adapts during a topology's
scored run; P/F also retrieve public donor information across tasks. A future
learned policy could use features such as power headroom, donor return history,
population diversity, recent feasible improvement and remaining clock to
choose among such actions. To test cross-topology transfer internally, reserve
whole topology families from policy selection and check donor/lineage overlap,
not just use another seed on a familiar topology.

F tests one **transfer operator**: having retrieved a potentially useful
design, do we transplant it faithfully or perturb it before refinement? H
tests one **action primitive**: when hard power limits are active, is there a
worthwhile local direction within the source-power subspace? N, U and P tell
us what time spent on those actions displaced. Their matched four-hour results
are evidence about action utility; they do not reveal the unchosen future path
of a particular chain. That counterfactual needs a controlled comparison, and
learning a general action selector would need substantially broader task data.

Before using this as a cross-topology rule, freeze the candidate and run the
reserved **public** checks. They can reveal failure on a new case, but their
strength as a generalization test depends on verified donor and topology
separation. The organizer's ten new hidden topologies on H100 are a separate
external evaluation. Repeated public 423/425/426 runs measure mechanisms and
variability; they are not independent meta-test tasks.

## Why the controls and four hours matter

| Case | New method | Matched parent | Strong alternative | What a meaningful result would show |
|---|---|---|---|---|
| 425 | H | N425 | U425 | H creates actually feasible improvements and beats N; beating U would move the case frontier. |
| 423 | F | P423 | U423 | F beats its contemporary P parent. Historical P423 was already better than U423, so U is an independent reference, not the historical winner. |
| 426 | F | P426 | N426 | F beats P despite P's large prior repeat spread; beating N would move the case frontier. |

The three rows run as three independent serial lanes. H has its mechanics pilot
before its full arm. Every science arm gets **14,400 scored seconds**; there is
no early-loss stop. Repeating N, U and P with the new capture schedule gives
contemporary comparisons and a view of run-to-run variation. In particular,
the earlier P426 same-seed endpoints ranged from about **0.154 to 0.405**.
A tiny one-run F advantage would therefore call for replication, not promotion.

The completed older curves illustrate why the endpoint matters:

![Measured prior three-case best-feasible curves, not follow-up results](figures/2026-09-25-overnight-wave-curves.png)

On 423, P's late improvement reaches about −0.253 while the fixed-proposal U
control reaches about −0.207. On 425, U reaches about −0.033 and beats P; on
426, N reaches about 0.159 while P's repeat ranges widely. Each stair step is
a new *best feasible* result, not a smooth trajectory down the pictured toy
surface. The next wave asks whether the exact donor birth or power-aware local
move changes those **complete** comparisons.

## How I would read the morning raw

1. **Mechanism:** For F, verify each even exact birth and scored returns at
   ages 1/32/256. For H, verify scored probes, predicted constraints, actual
   feasibility, inserted children and their next scored continuation.
2. **Cost and timing:** Check when feasible improvements occur and how much of
   the Objective clock acquisition, profiling and capture consumed. The host
   timers are diagnostic and overlap; they are not isolated GPU runtimes.
3. **Endpoint:** Compute the absolute paired loss differences F−P on 423/426,
   H−N on 425, and each method versus the strongest control at 14,400 seconds.
   Smaller is better; negative differences mean improvement.
4. **Scope:** Treat all three topologies as reused development cases. A win
   here needs a repeat or broader matched panel before a 427/428 test or a
   submission decision. The 2D sketches cannot establish basin boundaries in
   183/194 dimensions or predict the hidden ten-topology H100 mean.

The [figure source](figures/plot_followup_geometry.py) exports editable SVG,
print PDF and PNG versions of the three new sketches. None uses raw detector
coordinates or implies a reconstructed physical loss surface.
