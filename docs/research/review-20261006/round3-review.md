# Official Round3: paired evidence review

October 6, 2026. Priya Raman is a fictional statistical reviewer archetype.
This is local published-data analysis, with zero Objective calls or cloud actions.

## Decision-changing result

The organizer-repaired N result is **0.17921413374404152, rank17/67**.
Its deficit to the top ten is broad across the ten common cases. Removing any
single case still leaves it behind rank10 and behind the first two participants.
The immediate rank16/18 comparisons change sign when one case is removed.
This supports studying a materially better method rather than optimizing a tiny
adjacent-rank margin. It does not predict the final hidden leaderboard.

The email's **−0.540301 is the winning aggregate score**, not our best run.
Our best own run is **−0.3148308768270186**, shared case6.
Exact repaired source bytes are unavailable: this validates the published outcome
for organizer-repaired N, not H100 execution of the identical uploaded ZIP.

## Complete coverage and reconstruction

All408 manifest-listed files rehash, covering all67 participant summaries,
README reports, convergence figures/tables,670 runs and4020 checkpoints.
All67 leaderboard means, sample standard deviations, SEMs, medians and extrema
reconstruct. All participant-specific run/checkpoint/convergence tables match
the consolidated release exactly. All402 checkpoint means/dispersion/counts and
all670 exact final checkpoint correspondences reconstruct.
The release manifest itself was Git-verified during acquisition; this analysis
records its SHA-256 instead of treating it as its own manifest entry.

The global checkpoint statuses are3011 conservative upper bounds,284 exact
final-best-already-reached,669 exact finals,1 random-search-fallback final and55
missing values. Exact counts at15/30/60/120/180/240 minutes are
16/23/37/70/138/670. There is one fallback across all670 runs; our ten use none.
Missing values retain their denominators rather than becoming infinite or zero.

## Paired final losses

A is our organizer-repaired N; B is the named published participant.
Differences are A−B; positive favors B. Standard deviation describes ten paired
case differences; SEM is descriptive dispersion, not a multiple-testing-adjusted
probability of ranking. Leave-one-case-out means test influential cases without
replacing the competition's mean target.

| B rank / participant | Mean A−B | Paired SD | Paired SEM | A wins /10 | Leave-one-case-out range |
|---|---:|---:|---:|---:|---:|
| 1 judewallis | 0.719515182 | 0.262274971 | 0.082938628 | 0 | 0.693849350 to 0.777359171 |
| 2 giannischalk | 0.622791683 | 0.251034247 | 0.079383999 | 0 | 0.597204150 to 0.677105965 |
| 3 seament | 0.417396831 | 0.279430492 | 0.088363680 | 1 | 0.385454705 to 0.487560229 |
| 5 aekovalenko | 0.333516025 | 0.306851637 | 0.097035008 | 1 | 0.280798513 to 0.371877525 |
| 10 gabrielekarra | 0.243292787 | 0.300926307 | 0.095161254 | 2 | 0.184132107 to 0.291070421 |
| 16 jackqiu | 0.002431520 | 0.212979493 | 0.067350029 | 3 | -0.028202359 to 0.039870759 |
| 18 gun-py | -0.023935226 | 0.275879522 | 0.087240765 | 4 | -0.061404354 to 0.040334871 |

All66 own-versus-other paired comparisons are retained in the machine-readable
output. Twelve worse own comparisons stay positive under every one-case omission;
46 better own comparisons stay negative. Eight comparisons have fragile sign.
These sensitivity counts describe the exposed official panel, not new rank bounds.

## Our ten exact cases

Each run has a different topology seed and one optimizer seed. These are ten cases,
not ten repeats of one case. All participants share these seed pairs.

| Case | Topology seed | Optimizer seed | Own final loss | Exact best time, minutes |
|---|---:|---:|---:|---:|
| 1 | 98591154 | 1791403674 | 0.332457467 | 232.936644 |
| 2 | 650941223 | 887131975 | 0.273272185 | 239.985482 |
| 3 | 1211049875 | 1078728795 | 0.342955358 | 238.418830 |
| 4 | 1363760596 | 1142570359 | 0.334329381 | 239.123787 |
| 5 | 1795982962 | 398006495 | 0.409697842 | 239.476859 |
| 6 | 196619468 | 773385860 | -0.314830877 | 228.429359 |
| 7 | 239637960 | 1603749681 | 0.163771157 | 238.559047 |
| 8 | 1410548495 | 872722144 | 0.251673153 | 239.950907 |
| 9 | 791199028 | 1571924013 | -0.198120587 | 239.600225 |
| 10 | 1082220220 | 687175312 | 0.196936259 | 236.631754 |

Own sample SD is0.242347303, SEM0.076636946, median0.262472669.
Mean feasibility observation fraction is0.941915860. This is the recorded
history fraction, not the fraction of every candidate evaluated.

## Checkpoints and behavior we can actually identify

All ten own final-best times exceed228 minutes; nine exceed230 minutes.
The mean is237.311289 minutes. Winner judewallis likewise reaches its final best
after230 minutes on all ten cases. These exact records establish late discovery;
they do not reveal late-gain size or useful restart decisions.

Our published means at15/30/60/120/180/240 minutes are
0.495322977/0.449804059/0.390149849/0.311314570/0.219124320/0.179214134.
The first five own checkpoint means are sampled upper bounds. Their difference
from the exact endpoint overestimates or equals true remaining gain. In particular,
**0.039910186 is an upper bound on own last-hour mean gain**, not an exact gain.
An upper-bound checkpoint cannot establish that a method was behind another
upper-bound method at that instant. Final-minus-prefix trajectories cannot recover
unpublished exact progress or label what a restart would have achieved.

| Published rank | Mean value evaluation count | Mean eval/s | Exact best after180min /10 |
|---|---:|---:|---:|
| 1 | 1957.6 | 0.137462 | 10 |
| 2 | 137708.0 | 9.575975 | 9 |
| 3 | 116205.3 | 8.069306 | 5 |
| 5 | 152359.4 | 10.579189 | 10 |
| 10 | 118980.3 | 8.263341 | 10 |
| 17 | 140145.6 | 9.731436 | 10 |

The winner uses about71.6 times fewer reported value evaluations than us while
beating us on every final case. Rank2 uses a comparable count and also wins every
case. Evaluation throughput and recorded feasibility alone cannot explain the
ranking. Neither count identifies a competitor's algorithm, gradients, surrogate,
precision, initialization or amount of work per evaluation. Endpoint rank is not
evidence that L-BFGS, physics scaling or meta-learning produced the winner.
The published data contain no competitor algorithm source or full optimizer state.

**Competitive standing worsened: rank10/60 became17/67. We failed to improve
our competitive standing in Round3.** The near-unchanged mean and disjoint case
panels prevent attributing that rank regression to the method alone.

## Monthly context and local context

| Round | Own mean | Own rank | Participants | Own sample SD |
|---|---:|---:|---:|---:|
| 1 | 0.885837374 |31|43|1.022170146|
| 2 | 0.178575800 |10|60|0.225063515|
| 3 | 0.179214134 |17|67|0.242347303|

Round1 participant count is verified from its leaderboard. The monthly files all
rehash. Each pair of rounds has **zero shared topology seeds**. Submission identity,
organizer repairs and runtime can also differ. Round3−Round2 mean+0.000638334 and
the rank change are descriptive; neither estimates regression nor method progress.
The broader competitor pool also changes rank. Final-round cases will differ again.

The local September30 independent N/R panel favors N on all three common cases
and both selected repeats. Topology-weighted mean N−R is−0.116084002, with every
leave-one-topology-out mean favoring N. Initial−0.197339851 shrinks to repeat-only
−0.050958593. These are A100 comparisons with source/runtime/initialization limits;
they neither forecast official mean nor identify the organizer-repair effect.
Original W1/W2/W3 initial N/SGR/NP means change ordering; repeat-only signs differ
between waves. Selected F5/PBS/GADE contexts lose to their historical anchors;
those outcomes justify challenge, not a fresh-population effect or causal ablation.
The retained handoff is the operational cutoff for this report, not fresh job state.

## Reproduce and inspect

Run `.venv/bin/python -m lab.analysis.official_round3_review --release
run_data/official_round3/1dc4d6e7d0ff/round3 --output
run_data/official_round3/1dc4d6e7d0ff/analysis-review-20261006` as one shell line.
Six focused tests cover mismatched cases, influential-case reversal, repeat
weighting, conservative gain bounds, the real release reconstruction and distinct monthly cases.

- [Source-bound all-participant analysis](../../../run_data/official_round3/1dc4d6e7d0ff/analysis-review-20261006/round3.json).
- [Manifest-verified monthly context](../../../run_data/official_round3/1dc4d6e7d0ff/analysis-review-20261006/monthly-context.json).
- [Published official release](../../../run_data/official_round3/1dc4d6e7d0ff/round3/README.md).
- [Exact September30 local reconstruction](../../../run_data/round3-repeat-20260930/analysis/final/initial-reconstruction.json).
- [September30 independent and repeated comparisons](../2026-09-30-round3-repeat-final-results.md).
- [W1](../review-20261003/wave1-results.md), [W2](../review-20261003/wave2-results.md), [W3](../review-20261003/wave3-results.md).
