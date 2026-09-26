# Next development wave: clock control and new mechanisms

September 25, 2026. This is a **proposal**, not a cluster deployment or a
submission change. It uses the completed [overnight result](2026-09-25-overnight-wave-results.md),
the [mathematics](2026-09-25-next-mathematics.md),
[ML](2026-09-25-next-ml.md), [physics](2026-09-25-next-physics.md), and
[systems](2026-09-25-next-systems.md) reviews, and the competition contracts.
The user's requested combination is one narrow contemporary control wave plus
one exploratory wave, in three concurrent A100 lanes. Every scored arm runs to
14,400 Objective seconds; the 423/425/426 controls already measured remain in
the ledger. Cases 427/428 remain untouched for later confirmation.

## Decision from the completed panel

P, M and T averaged 0.155080, 0.089729 and 0.345452 on 423/425/426; U
averaged 0.055025. P found a useful negative basin on 423 but lost on the other
two. P426's same-seed endpoint changed from 0.154376 to 0.405114. The raw
first-step algebra proves that timed learning-rate drift caused essentially all
initial P/M coordinate mismatch, but does **not** establish that it caused the
four-hour loss difference. M's 425 lead started before its first state-retention
event. T's earlier continuation did not convert to a better endpoint. Thus an
optimizer operator may function as designed while search allocation, arrival
point, or history still dominates the score.

Treat each topology as a development case, not an independent test after repeated
inspection. An endpoint advantage smaller than the observed P426 repeat spread
is a repeat candidate, not a promotion. The score is the arithmetic mean of
best *feasible* four-hour losses, so preserve both a negative discovery and
large positive harms. Do not replace the mean with a median or an oracle
per-topology method selector.

## Methods and signatures

**C — update-index cooling of P (clock-independent local schedule).** Keep all P acquisition,
16 chains, donor, selection, protection, restart and Adam state rules. Only
replace its step length by `alpha(k)=.2*(.1+.9*max(0,1-k/7000))`, with k the
completed gradient-wave count, and continue at .02 thereafter until the real
14,400-second end. Geometrically, the walker shortens its stride after taking
steps rather than while standing still for telemetry. The *mechanism* prediction
is equal initial gradients giving equal first updates despite different capture
delays; a fake-clock test should establish that before GPU use. The separate
*performance* prediction is less timing-sensitive basin discovery, possibly
better endpoints. C starts at alpha .2 instead of P's measured roughly .187,
so an endpoint win would validate the **whole new schedule**, not prove that
removing clock drift alone caused it. Log actual alpha, k, scored time, X, gradient, moments and
event keys. Equal early steps followed by equally poor endpoints would refute
the hoped-for performance gain but confirm the clock mechanism. Wall-time
selection and restart events remain, so no bitwise-replay promise follows.

**L — Lookahead continuation around submitted S.** Keep S's native/proposal
initialization, 16-chain Adam and ordinary replacement schedule. Each chain
holds a slow anchor. After five evaluated Adam updates, move the working point
halfway from that anchor toward its fast point, then make that the new anchor;
reset anchor and block counter after every replacement. Retain inner moments
according to the frozen operator and score an interpolated point only through
the next real Objective call. Geometrically, a fast walker zigzags across a
curved valley while its slow companion advances through the center. Expect
less same-lineage loss oscillation and earlier useful feasible targets if local
overshoot is limiting; a smoother trace without a better four-hour endpoint
fails the performance hypothesis. Log anchors, interpolation events, actual
post-interpolation evaluated X and local loss changes. The earlier 30-second
Optax wrapper failure was an integration error, not a valid full-budget test.

**R — feasible routing simplification and release.** Start from native 16-chain
search. At four frozen times, take the four best distinct feasible archived
parents, probe a bounded set of their reflectivities near legal routing edges,
and retain only actually feasible children within a small loss/headroom
tolerance. Keep the parent intact, insert a qualifying child into a weak slot,
briefly freeze only its changed coordinate, then release it for ordinary
optimization. Geometrically, temporarily close one mirror route while leaving
the original interferometer available, then reopen the route as the new branch
continues. A successful trace shows feasible near-parent simplified children
whose released descendants improve the incumbent. Infeasible probes, immediate
loss jumps or no descendant gains refute this instance of the idea. This
differs from globally projecting every donor toward a boundary. All probes
are real timed Objective calls, capped within a 1,440-second profile budget;
retain rejection reasons and every evaluated coordinate. Exact operator and
probe limits are in the [physics review](2026-09-25-next-physics.md).

R has more implementation risk than C or L. The prerequisite is a source audit
showing ties/bounds, parent survival, actual evaluated post-release states and
charged probe budget. The related power-headroom trust-region idea is deferred:
existing scalar penalties do not contain the signed grouped-power clearance
needed to choose its active constraints.

## Better raw capture, without extra scoring calls

In every new source retain returned `power_values`, public thresholds, signed
per-group headroom, sensitivity loss, penalty and feasibility **at the same
retained evaluated X** as gradient, wave, event/lineage IDs and actual consumed
step alpha. Log the alpha-read timestamp, rather than infer alpha from an
earlier snapshot timestamp. Log
every actual incumbent improvement and every selection/restart/interpolation
or routing probe with the pre/post coordinates and clock state. Separate time
spent in Objective, telemetry and other host work without summing nested
timers as if disjoint. New aux logging must use existing charged calls; compare
the added serialization cost and fix the same capture schedule across the
paired C/P contrast. Retain source/base/fork hashes and original raw arrays;
derive figures only from validated source-specific receipts. Older missing
headroom or x2 values cannot be reconstructed by a report.

## Conditional three-lane schedule

Preparation is zero-score work: freeze exact source and parameters, complete
unit/fake-clock tests, one short **mechanics-only** smoke per new operator, and
source-specific validator checks. A smoke never rejects a family for four-hour
performance. Then:

| Wave | Lane 1 | Lane 2 | Lane 3 | Question answered |
|---|---|---|---|---|
| 1, measured 426 | C426 | P426 contemporary repeat | U426 contemporary fixed-proposal anchor | Does the complete C schedule improve P's endpoint in the case with 0.251 repeat spread, and is either competitive with U? |
| 2, measured 425 | C425 | L425 | R425 | Does C transfer to the case where U is strongest; do distinct continuation or physical-routing ideas beat retained U425? |

The contemporary P/U repeats are **limited to one topology** with a documented
large same-seed spread; no blanket rerun of controls or new topology is built
into this development wave. Use the retained P/U/S controls on 425, and both
old and new P426 results in the interpretation. Same-seed paired runs are
helpful bookkeeping, not deterministic replay or a substitute for replication.
Wave 2 is exploratory: without a contemporary S425 or N425 parent, an L/R win
against historical controls cannot isolate the operator effect. It requires
replication and a matched parent contrast, plus 423 preservation, before any
427/428 confirmation. Predeclare that no candidate is promoted solely on
better early loss, a single 426 win, or smoother telemetry.

If sources are validated and cluster slots start by about **12:30 Berlin**,
allow ~4h35m allocation per wave plus smokes/queue and a short receipt check:
Wave 1 would finish around 17:05 and Wave 2 around 21:45–22:00. Total
allocation plus handoff is roughly 9h20m before pilots and queueing. These are
planning targets, not scheduled jobs or guaranteed Slurm start times. If
validation or queueing pushes the start later, finish correspondingly later;
do not shorten a full arm to meet 22:00. The next decision after Wave 1 is
whether C passes its mechanism check; after Wave 2, choose which complete
method/replicate earns the next full-budget matched tests. No cluster jobs
were submitted by this document.
