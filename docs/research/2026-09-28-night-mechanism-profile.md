# What the completed night actually measured

September 28, 2026. Offline reconstruction of all twelve full NIGHT-REFINE-001
runs; no new Objective evaluations, cloud access, or submission changes.

**Decision-changing check:** did these policies fail to activate, spend their
allowance, or find useful local directions—and can the retained records distinguish
those mechanisms from differences in the native optimizer trajectory?

The answer is unusually specific. Refinement activates and produces feasible
improvements. Q repeatedly starts at an unsuitable step scale and pays mostly
compilation cost. P's finite-difference samples often outperform its actual proposed
step. Neither observation explains away the unfavorable four-hour policy results.
Native trajectories differ after their first update, long before any probe.

## Reproducible measured artifacts

Run `.venv/bin/python -m lab.analysis.night_profile --plots` from the repository
root. This reads the retained raw, never writes into it, reconstructs every
endpoint from Objective-admitted curve rows at `seconds <= 14400`, and asserts
exact equality with each stored endpoint. The twelve assertions pass. Selected
start arrays are also exactly equal in every matched S/P/Q comparison.

- [Complete curves, with initial-phase insets](figures/night-profile/curves.png)
  ([PDF](figures/night-profile/curves.pdf), [SVG](figures/night-profile/curves.svg)).
- [Paired endpoints and signed differences](figures/night-profile/paired-endpoints.png)
  ([PDF](figures/night-profile/paired-endpoints.pdf)).
- [Activation, step scale and charged work](figures/night-profile/mechanism-resources.png)
  ([PDF](figures/night-profile/mechanism-resources.pdf)).
- [Derived profile with raw identities](figures/night-profile/profile.json).
- [Compact measured cutoffs for interactive explanation](figures/night-profile/dashboard-data.json):
  exact held minima at 0.5, 1, 2, 3 and 4 hours; no fitted/interpolated history.

All plots are measurements, not conceptual landscape drawings. Main curve panels
zoom to loss at most .65; insets show the complete first ten minutes. Negative
losses are valid. No confidence band is estimated from a single seed per case.

## Endpoints and late progress

| Case | S endpoint | P endpoint | Q endpoint | S gain in last hour | P gain in last hour | Q gain in last hour |
|---|---:|---:|---:|---:|---:|---:|
| C2 | .183628 | .186363 | .179338 | .019598 | .062158 | .011051 |
| C3 | .177397 | .412897 | .413447 | .014560 | .004132 | .003803 |
| N1 | .194079 | .183624 | .184480 | .035442 | .044619 | .050402 |
| N2 | −.060111 | −.030061 | .207845 | .025769 | .069033 | .021763 |

Here gain means the earlier feasible minimum minus the later one. P/Q equal-case
endpoint deltas remain +.064457/+.122529 against S. Both subgroup means lose;
removing any single case also leaves each challenger mean delta positive. These
descriptive robustness checks do not make four adaptively chosen cases representative.

N2 provides a direct warning against treating a prefix as the final ranking:
P leads S at two hours (.149029 versus .199693), but S leads by three hours
(−.034342 versus .038972). S first crosses zero at 8,133.12 scored seconds.
P still gains .069033 in the final hour. None of this is consistent with assuming
that all chains have converged by a short screen.

C3's S curve crosses .4 at 6,999.06 seconds and .3 at 7,173.05 seconds. Its large
improvement therefore begins **before** the 7,019-second kick and the 7,200-second
selection. Temporal proximity does not establish that either event caused escape.
P/Q stay around .42 on this case despite useful local refinements.

## Identical starts are not identical continuations

Across all eight matched challenger comparisons, the first differing loss/feasibility
row is zero-based **130**, at about **108–127 seconds**. The first 128 rows are
the common 1,024-candidate screen in batches of eight; rows 128–129 evaluate the
same 16 selected starting points in the first native gradient step. Row 130 is
the first batch after the first Adam update. Both the screen results and selected
start arrays match exactly.

The frozen reference reads `obj.budget_progress_fraction` before computing the
decaying learning rate. Small elapsed-time differences can therefore change the
first update. This is an implemented route for early divergence; this analysis
does not reconstruct exact intermediate update arrays or prove that timing is
the sole cause. The first possible probe is at 3,600 seconds.

Just before that first probe, C2 Q already leads S by .095453, whereas its eventual
four-hour lead is only .004290. It would be incorrect to credit that whole endpoint
difference to Q's later probe gains. Conversely, C3 P leads by only .002501
before its eventual +.235500 regression; the later difference cannot
be isolated to a particular probe without controlled continuations.

Native selection occurs twice in every run, near 7,200 and 11,520 seconds.
The observed kick counts vary with trajectory:

| Case | S kicks | P kicks | Q kicks | S / P / Q completed native steps |
|---|---:|---:|---:|---|
| C2 | 5 | 7 | 8 | 7680 / 7679 / 7608 |
| C3 | 8 | 8 | 10 | 7487 / 7513 / 7421 |
| N1 | 10 | 8 | 7 | 8698 / 8730 / 8649 |
| N2 | 4 | 3 | 3 | 8112 / 8112 / 8064 |

P has the same or more native steps than S on three cases; all P total-evaluation
counts exceed S, including extra probes. Q has 48–72 fewer native steps, about
.6–.94%, yet that small count difference alone does not predict its endpoint
regression. Raw records do not supply the unrealized fate of discarded chains.

## What P actually improves

P executes 18 of 20 scheduled opportunities. N1 and N2 skip their first opportunity
because the policy's eligibility/budget condition rejects it; subsequent probes
run normally. It spends 11.04–19.07 seconds per run against a 100-second allowance.

Seventeen of eighteen probe episodes improve the feasible archive. But **only
five return an accepted proposed child**. In **13 of 18 episodes**, the best
logged feasible point is in the model/finite-difference batch, not the proposed
trial batch. Twelve of those 13 model batches improve the incumbent. Thus the
score gains frequently measure a small coordinate probe already evaluated while
building the model, rather than success of the linear-program proposal.

On N2, P accepts zero proposed children, and the four episodes gain only .000134
in total from all logged samples. Its substantial native progress is a separate
phenomenon. Summing these local gains does not estimate causal whole-policy gain:
parents change between episodes, and native search can later supersede them.

## What Q's detailed records reveal

Q activates at all 20 opportunities and performs the full four iterations in
each: 80 derivative sanity checks pass, 71 actual trials are feasible, 31 have
positive sensitivity gain, and 28 are accepted by the operator. Nineteen episodes
return a child; all 20 improve the scored feasible archive, including candidates
that fail its stricter branch acceptance rule.

| Logit trust radius | Trials | Accepted | Actual feasible |
|---|---:|---:|---:|
| .02 | 20 | 0 | 12 |
| .005 | 20 | 0 | 19 |
| .001875 | 2 | 2 | 2 |
| .00125 | 25 | 14 | 25 |
| .0003125 | 13 | 12 | 13 |

Every episode resets its radius to .02. The first two of four iterations always
fail acceptance and shrink to .00125. Hence half the nominal local depth is spent
rediscovering that the initial radius is too large on these parents. Correct
autodiff and a good infinitesimal directional check do not make a larger finite
step accurate: the median actual/predicted gain ratio is −4.94 at .02 and −2.29
at .005. Feasibility alone is insufficient; 19/20 of the .005 trials are feasible.
Radius outcomes are conditional on the preceding shrink decisions, so this table
is not a randomized estimate of optimal radius.

The first Q episode costs 97.37–106.94 seconds; later four-step episodes cost
about 3.8–4.5 seconds. The recorded derivative compilation totals 69.64–79.44
seconds per run. Its initial base evaluation, including first-call work, takes
another 23.24–26.03 seconds. Together these account for about 81–84% of Q's
113.62–122.42 charged seconds. Raising the unused 240-second cap does not by
itself alter four-step depth or any trigger.

## What is—and is not—a bottleneck diagnosis

The native gradient-wrapper timers cover 97.74–98.81% of scored runtime. This
measures elapsed wrapper work, not GPU occupancy: compilation, synchronization
and evaluation are mixed. Captured host persistence costs 9.09–18.61 seconds
per run. Those data do not establish a Python bottleneck or promise that deleting
telemetry yields a meaningful loss gain.

Periodic eight-row native snapshots show many sigmoid coordinates near box
boundaries: using the explicit diagnostic `u*(1-u) < .001`, approximately
48.6–61.6% are saturated in the first hour and 57.7–78.0% in the last hour.
Late source-power saturation is 37.3–59.9%; late physical feasibility is
86.5–92.1%. These are periodic-snapshot statistics, excluding outcome-triggered
captures. They do not show that saturation causes failure: C3's winning S has
more late saturation than losing P/Q, while N2 S/Q have similar saturation and
very different outcomes. A box boundary can also be a useful physical optimum.

The phase logs retain A100 40-GB screen-warmup OOM messages and the executed
smaller-batch path. These are runtime observations of the existing source, not
permission to add fallback behavior or evidence that all future methods must
use the same batch size. GPU memory/throughput must be measured on the intended
new policy and H100 evaluation path.

## Ranked next mechanism test, after the submission campaign

The best-supported local question is **step scale and useful continuation**, not
a larger unused cap. Keep it outside the immediate submission campaign unless
separately approved. This is a new, unimplemented research proposal:

1. Replay all 20 retained Q parent states, keeping their public topology and
   provenance, through three independent public-Objective logging sessions:
   original `.02 × 4` iterations; `.00125 × 4`; `.00125 × 16`. Keep the same
   shrink/grow rule, feasibility and derivative checks, and 240-second charged
   cap. Charge compilation; report startup and warmed costs separately. Every
   legal logged sample contributes to each branch minimum. This directly tests
   whether smaller initial scale frees useful local depth. These parents were
   selected by Q's incumbent policy, not sampled from the hidden distribution.
2. Inspect paired gain/cost on each parent and the gain at iterations 4/8/16.
   Improved immediate branch gain changes the decision to test a complete policy;
   it is not a promotion result. Flat or harmful depth makes a continuation test
   less attractive without retroactively rejecting every power-coordinate idea.
3. If mechanism gains justify it, compare complete independent-refinement policies
   against their complete baseline over 14,400 seconds with outcome-blind cases
   and repeated optimizer seeds. Treat live insertion as another separately
   defined policy. Retaining a parent does not preserve the continuation it would
   have received without spending time on the new branch.

Native N versus S on a broader matched panel is a more immediate submission
decision than another unqualified power-policy variant. All full-policy results,
historical validator verdicts and submission 213 remain unchanged.

## Evidence scope

Primary inputs are `run_data/night-refine/retained/raw/arm-{0..11}/curve.json`,
`result.json`, `selected-starts.npz`, referenced `power-stage-*`/
`coupled-stage-*` arrays, and periodic `aux-*` captures. The profile records the
curve/result hashes. Executed source comes from
`run_data/night-refine/prepared-eeae3efecbc5/source.tar.gz`, including
`run_data/exp092/reference/rank4_compatible.py` and the frozen night wrappers.
The [completed-campaign report](2026-09-28-night-refine-final-results.md) links
the source/retention ledger and allocation accounting.

There is one optimizer seed per case, no independent variance estimate, no
matched counterfactual continuation, no representative hidden-score sample, and
no H100 transfer evidence. C2/C3 are selected stress cases; N1/N2 are fresh but
filtered. The recorded raw supports a precise implementation diagnosis and
descriptive trajectory comparison within that scope.
