# September 25: what the latest full runs actually taught us

This synthesis follows four independent raw reviews:
[mathematics](2026-09-25-followup-mathematics.md),
[optimization](2026-09-25-followup-ml.md),
[optical physics](2026-09-25-followup-physics.md), and
[systems](2026-09-25-followup-systems.md). Each read the September 25
NEXT-WAVE-001 retained data and relevant primary manuscripts. The frozen
[source/deployment](../../run_data/next-wave/deployment.json), nine per-run
retention receipts and source-bound [validator](../../lab/next_wave/validate.py)
outrank this explanation. Six science arms completed 14,400 Objective seconds;
three 2,400-second pilots established mechanics only. All observations concern
reused public 425/426 on Galvani A100, not the H100 ten-topology score.

## The score and the complete comparisons

The score is the lowest *logged, physically feasible* loss within the full
four-hour clock. Smaller is better, including negative values.

| Case | Latest policy | Four-hour loss | Strongest retained complete reference | Gap, new minus reference |
|---|---|---:|---|---:|
| 426 | C update cooling | .405152 | N .159484 | +.245668 |
| 426 | P protected portfolio | .375429 | N .159484 | +.215945 |
| 426 | U fixed proposals | .277578 | N .159484 | +.118094 |
| 425 | C update cooling | .174532 | U −.032796 | +.207328 |
| 425 | L Lookahead | .410890 | U −.032796 | +.443686 |
| 425 | R feasible routing | .181265 | U −.032796 | +.214061 |

None beat the strongest case reference. C and R beat the older N425 by only
.010810 and .004077, without a contemporary N425 parent; both lose to U425.
The older equal-case 423/425/426 panel favored U (.055025 mean) over P
(.155080), M (.089729), T (.345452) and N (.233836). Submission 213 has no
423 row in that panel and no new submission was made. P426's earlier same-seed
endpoints .154376 and .405114, followed by .375429 here, put tiny one-case
advantages in context. U426 also shifted from .404380 to .277578 on repeat.
These ranges are observed sensitivity, not an estimated population variance.

## Geometric account of the mechanisms

Think of one candidate as a point with 194 coordinates on 426. Its feasible
part of the space is carved out by coupled optical power limits. A gradient
step proposes a local direction; restart decisions can jump to a different
region. The raw `x`, gradient, loss, headroom and optimizer states are sampled
points and local arrows. They are **not** a map of the true high-dimensional
surface, and a scalar curve cannot tell us the unchosen path of a discarded
candidate.

C and P entered continuation on 426 at the same 16 points with the same
moments and first gradient to about 1e−14. C's first Adam step used alpha .2;
P used .1873228 because time spent acquiring proposals had already cooled its
wall-clock schedule. The largest second-point coordinate gap .012677 is
accounted for by that step-length change to roundoff. C's pilot repeated the
same .2 first step despite a roughly 9.5-second clock displacement. This
identifies a **local schedule mechanism**. It does not identify why C's final
loss is worse: starting alpha, cooling shape, numerical branching and later
donor decisions all differ. The first restart identities already separated.

L moved fast chain points halfway toward slow anchors every five updates and
recorded 26,400 interpolated slots on 425. Smoother movement is plausible in a
curved valley, as the original [Lookahead paper](https://papers.nips.cc/paper_files/paper/2019/file/90fd4f88f588ae64038134f1eeaa023f-Paper.pdf)
describes for its setting. Here that exact full policy finished .410890,
far behind U425. Interpolation count shows execution, not a useful endpoint.

R nudged selected reflectivities toward routing edges, scored the actual
physical response, preserved parents and briefly protected accepted children.
It found 16 feasible accepted children among 272 distinct eligible proposed
points. Their immediate feasible-loss improvements were mostly tiny, with
median .000117. The final R state arrived at 14,311 seconds after later native
selection; its exact causal ancestry is ambiguous. R finished .181265, just
.004077 better than older N425 and .214061 worse than U425. Feasible edge edits
are physically possible; their four-hour benefit remains unproved. The
[optical discovery paper](https://arxiv.org/html/2312.04258v1) motivates
simplification, but neither its physical model nor its search outcome supplies
an endpoint claim for this Objective.

P's latest 426 winning lineage began as a native start; its earlier narrow
426 win came from a later donor restart in the proposal partition. P's strong
423 result also does not offset 425/426 harm. A label such as “proposal lane”
does not identify the actual source of a late win. Admission, birth
perturbation, momentum, elapsed-time step size and later restarts interact.
The [Hyperband paper](https://www.jmlr.org/papers/volume18/16-558/16-558.pdf)
is useful for asking how to allocate continuation, but our observed late
rank reversals defeat a simple early-loss rejection rule.

## What the richer raw answers and leaves open

Every winning captured state is truly feasible, with zero penalty and loss
equal to sensitivity loss. Hard-power utilization at the six winners ranges
.978551–.999353; R425 also reaches detector utilization .998851. Among sampled
infeasible 425 states, detector-limit exceedances are common. This supports a
bounded test of a measured power-aware direction; it does not prove that
increasing or reducing input power will improve broadband sensitivity.

The full Objective curve preserves every scored loss/feasibility outcome. Sparse
aux frames give actual `x`, gradient, sensitivity, penalty, group powers and
signed headroom on regular every-hundredth calls and new feasible improvements.
The latter are selected *because they improved*: combine them with cadence
frames only for trajectory reconstruction, not to estimate a typical
feasibility rate. P/C state logs resolve selected starts, moments, ages and
lineage at sampled events; they cannot reconstruct every transition or the
future of an unchosen donor. R's value-only probes are in separate hashed
files. All nine directories have source-bound validation and retention receipts.

Current timers overlap: P audit writes occur inside telemetry capture, and
R's spent counter includes nested work. Aux capture had no exclusive timer.
No data isolate telemetry overhead or a GPU kernel bottleneck as the cause of
P426 spread. [JAX's asynchronous dispatch guide](https://docs.jax.dev/en/latest/async_dispatch.html)
also cautions against treating host dispatch duration as device runtime. New
future-only aggregate timers around already-called functions are diagnostic;
causal score perturbation would require a separate matched instrumentation
contrast.

## Next full-budget decision

The preregistered [FOLLOWUP-WAVE-001](../../lab/followup_wave/preregistration.md)
uses three serial GPU lanes: a charged constrained source-power method versus
N425 and U425, then an alternating exact-donor variant versus P and the best
case reference on 423 and 426. This balances a new physical mechanism, a
specific donor-geometry refinement, contemporary parents, and strong controls.
Each science arm runs the full four hours; a short pilot checks only the power
method's first scored model. The raw falsifiers are actual feasible profile
improvements that survive continuation, and faithful donor births with better
measured returns and endpoints. Failure of either endpoint test leaves a
mechanism observation, not a candidate for submission. Repeated examination
of these public cases adapts our choices to them; 427/428 remain reserved for
a candidate frozen before confirmation, and H100 transfer is still untested.
