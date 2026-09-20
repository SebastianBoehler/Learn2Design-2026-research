# Public-panel verification and next research decisions

## What EXP116 establishes

All ten official Round1 seed pairs reconstruct under dfbench0.3.3 with isolated
NumPy2.4.6. The zero-Objective metadata pass retains full problem specs, bounds,
optimization pairs, base hashes and independent diagnostic proposal identities in
lab/public_panel/bases.json. None overlaps the donor corpus, and all eligible
donors have canonical index coverage. This establishes our repeatable instance
definition; the release has no official base hashes or per-run runtime identities
with which to prove exact numerical reproduction.

The submitted ZIP is the benchmark, with exact imported module verification.
Each run lasts one scored hour while its optimizer sees the original four-hour
budget. Checkpoints900/1800/3600 use only observations at or before the cutoff.
No zero padding, future samples, duplicated four-hour endpoint, or percentage
gains across signed losses. The two duplicated cases estimate allocation
sensitivity; select the preregistered first occurrence, never the better repeat.

The cache is a local A100 development reference. Official historical scores are
valuable comparisons but remain another hardware/runtime lane. Retired public
topologies are development data; final shortlist confirmation remains fresh
full-budget comparisons against the incumbent.

## Research that changes the decision

[Hyperband](https://arxiv.org/abs/1603.06560) supports allocating small budgets
widely and larger budgets selectively. Its empirical speedups are not a promise
for this optical-design problem. [MORL](https://arxiv.org/abs/2209.12499) shows
that slow starters can undermine early selection in neural-network tuning.
We infer a general caution about proxies, not a reason to copy its recurring
learning-rate schedule into our challenge. Our own stronger domain evidence is
EXP109: both candidate runs trailed at1h and won at4h.

Therefore: use30/60min to find large differences, failed mechanisms, excessive
overhead and broad harm. Do not discard a close loser before its selection or
kick mechanism has activated. Cache variability >0.03 on either repeated case
denies small-gain claims based on one stored control. Even a smaller difference
on two repeats does not establish a universal confidence interval.

## Ranked blind spots, with falsifiable next steps

1. **Ranking starting points versus ranking their potential.** The current recipe
   screens1024proposals by immediate merit, keeps a merit shortlist, then selects
   diverse starts. It already contains diversity; adding generic diversity is
   not a new hypothesis. A candidate with a slightly worse initial loss might
   improve much faster after a few updates. First relate retained initial merits
   and selected-chain trajectories to later progress. If early merit predicts
   progress poorly, preregister a small, fully timed refinement-then-selection
   intervention against the exact incumbent on the same public development cases.
   Reject it if its overhead consumes the endpoint gain or harms breadth.

2. **Discarded donor combinations.** The recipe constructs96transplanted donor
   starts but truncates to16 before its larger jitter screen. Nearest-donor ranking
   may discard useful joint parameter structure. EXP103's proposed intact-versus-
   column-scrambled donor diagnostic was not run; it is not evidence of success
   or failure. A new matched diagnostic could determine whether preserving donor
   covariance matters before investing in a new retrieval scheme. Scrambling is
   a mechanism control, not a submission candidate.

3. **Late improvements masquerading as convergence.** Published first checkpoints
   occur at15min, so they do not reveal initial losses or exact early convergence.
   Our public cache will retain the full trace and timed initialization overhead.
   At1h the50%and80%selection events have not happened. Any method targeting those
   events needs a longer test regardless of the broad official rank correlation.

4. **Single-case catastrophes versus distributed deficits.** Old official run2
   explains about51.1%of the mean rank4 gap, but the other nine cases also lag.
   Inspect per-case gaps and feasibility, not only mean loss. A robustness change
   is attractive only if it rescues difficult cases without broadly sacrificing
   already good ones.

The immediate scheduled work is the cache/calibration campaign, not an untested
new optimizer. It provides the comparison needed to choose the next intervention.
Avoid repeating failed fixed-LR, logit-diversity or survivor-retention variants
without a materially different mechanism and prospective falsification rule.
Keep submission213 fixed throughout.

## GPU verification correction

The first EXP116attempt stopped before scoring because its validator compared
CPU and GPU diagnostic proposal bytes as if they defined the topology. A
reconstruction of a previously validated GPU instance396 showed exact matching
base/seeds but differing diagnostic sample hashes. EXP116R is a reviewed new
source: it retains the strict base/seeds gate across hosts and complete identity
matching within each GPU probe/scored pair, with actual identity persisted before
validation. No scientific algorithm change. Failed allocation evidence and377GPU
seconds are retained/accounted; its original root was not cleaned or reused.
See run_data/exp116/cpu-gpu-diagnostic-identity.json and failure-closure.json.
