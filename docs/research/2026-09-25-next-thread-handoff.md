# September 25 handoff: raw evidence, research direction, and next lanes

This is the starting brief for the next project task, written after all
NEXT-WAVE-001 jobs finished and their raw directories were locally validated.
Read [STATUS](../../STATUS.md), the [submission](../submission.md) and
[scoring](../scoring.md) contracts, the [current manifest](../../submissions/current/manifest.json),
and the [research approach](../agents/research-approach.md) before acting.
Frozen raw JSON, hashes, and source-bound validators outrank this brief.

## What changed in our research loop

We moved from small attribution tweaks toward complete search policies with
explicit mechanisms and full four-hour endpoint tests. The Q admission quota
changed which proposal origins survived but lost to the strongest retained
control on 423/425/426. P's narrow first 426 win came from a later donor restart,
not demonstrably from its initial fixed proposal. A same-seed P426 repeat moved
from 0.154376 to 0.405114 after minute numerical divergence, so a small single
case advantage cannot carry a promotion claim. M's apparent 425 lead predates
its memory-retention event. T's early speed did not convert at four hours.

The mathematics audit traced P/M first-step coordinate drift mainly to a
wall-clock learning-rate schedule. We therefore ran C update-index cooling as
a falsification test alongside contemporary P and U on 426. C's mechanism
activated, yet it finished worse than P; this whole-policy contrast also
changed its initial learning rate, so it does not identify a pure timing effect.
U repeated better than its older 426 result but still lost to retained native N.
L Lookahead and R feasible routing on 425 both activated; neither beat retained
U425. The new wave added *mechanism visibility*, but no demonstrated frontier
gain or generalizable hidden-topology score improvement.

Development now reuses topologies with measured controls, especially 423/425/426,
to spend GPU time on hypotheses rather than repeatedly rebuilding baselines.
Repeated human choices on these public cases still adapt our policy to them;
427/428 remain untouched for a frozen confirmation gate. A short pilot checks
mechanics, not the four-hour score. Every candidate must beat the strongest
relevant complete reference as well as submission 213, with repeats where
small deltas compete with observed run variability.

## Latest validated endpoints

All six science arms reached 14,400 scored Objective seconds on Galvani A100.
Loss is best physically feasible; lower is better. These are matched-case
development observations, not H100 hidden-case mean estimates.

| Topology | New policy, job | Loss | Retained complete controls |
|---|---|---:|---|
| 426 | C update cooling, 2915327 | 0.405152 | N 0.159484; prior U 0.404380; S 0.282620 |
| 426 | P contemporary, 2915328 | 0.375429 | Prior P 0.154376 and repeat 0.405114 |
| 426 | U fixed proposals, 2915329 | 0.277578 | N 0.159484 |
| 425 | C update cooling, 2915333 | 0.174532 | U -0.032796; S 0.000662; N 0.185342 |
| 425 | L Lookahead, 2915334 | 0.410890 | U -0.032796; S 0.000662 |
| 425 | R feasible routing, 2915335 | 0.181265 | U -0.032796; N 0.185342 |

C425 and R425 are only ~0.011 and ~0.004 below historical N425, respectively;
there was no contemporary N425 repeat. They remain well above U425. The
previous equal-case 423/425/426 panel favored U (mean 0.055025) over P
(0.155080), M (0.089729), T (0.345452), and N (0.233836); S lacks a 423
result. Do not mix missing-case or different-horizon rows into a new mean.
Current submission 213 scored 0.178576 and rank 10/60 in official Round 2;
the next-wave A100 cases do not predict a new rank. No submission was changed.

## Raw-data and profiling inventory

The campaign receipt is [deployment.json](../../run_data/next-wave/deployment.json),
the frozen protocol is [preregistration](../../lab/next_wave/preregistration.md),
and source-bound validation is [lab.next_wave.validate](../../lab/next_wave/validate.py).
Frozen source SHA-256:
`eba9faa3c2d3b5c0ba9f0c1e5b6cd289d78426ca9a00e7dae785f4a96c648639`.
All 18 job IDs ended `COMPLETED 0:0`; three pilots and six science arms have
3,269 files totaling 1,311,949,708 bytes under the ignored local directory
`run_data/next-wave/retained-20260925/`. Each arm has a
`run_data/next-wave/retention-{pilot,arm}-*.json` hash/validation receipt.
Earlier retained raw: [full retention](evidence/2026-09-24-full-retention.json)
(8.22 GB), [second wave](evidence/2026-09-24-second-wave-retention.json), and
[overnight wave](../../run_data/overnight-wave/) (~907 MB). Read specific raw
artifacts through their source validators; do not rewrite frozen campaigns.

Compared with older scalar-only analysis, the new `aux_capture` records
already-returned parameter, loss, gradient, feasibility, penalty, sensitivity,
per-group power, and signed headroom arrays at the first/every hundredth
gradient call and feasible improvements, without extra simulator calls. C/P
also record sparse optimizer state, age, lineage, incumbents, events, and alpha;
C records the update-index cooling trace. L records anchors, interpolated
slots, resets, and subsequent evaluated states. R records physical proposals,
probe outcomes, accepted children, freezes, and release/protection times.
The full Objective curve preserves every scored loss/feasibility observation.
The new captures support geometry and mechanism audits, but sampled parameter
states do not reconstruct every optimizer transition. Distinguish Objective,
host, and telemetry time carefully; capture overhead itself may interact with
wall-clock policies. Audit whether existing timing counters resolve that or
whether a future-only narrow instrument is needed. Avoid storing massive
duplicates or making extra simulator calls solely for profiling.

## Work for four independent reviewers

Start four parallel high-reasoning reviews grounded in the exact retained raw
and contracts. Mathematics: compare schedules, numerical divergence, paired
state geometry, and what the C/P contrast identifies. ML/optimization: analyze
acquisition, basin diversity, continuation value, late improvements, repeats,
and alternatives to fixed-proposal admission. Physics: inspect sensitivity,
feasibility, penalty, group power/headroom, and R's routing interventions;
separate physically plausible stories from measured causes. Systems: validate
source/raw completeness, sampling bias, timer overhead, GPU work allocation,
and potential future-only profile refinements. Have each reviewer check
relevant primary literature and report the actual accessed version, precise
mechanism, evidence, competing explanation, and predicted raw signature.
Synthesize disagreements, revisit challenged assumptions, and update the
research guide only with supported lessons. Explain methods geometrically
without claiming an inferred plot is the true high-dimensional landscape.

## Next campaign authorized by the latest user request

After the review, design and schedule **three concurrent lanes** of new
full-budget experiments, aiming to keep them productively active until around
**10:00 Berlin on September 26** (08:00 UTC). The user explicitly wants both
performance progress and information gain, including possible entirely new
methods or disciplined refinements. Choose arms using the raw evidence and a
specific decision-changing prediction, not a fixed wish list in this handoff.
Use already measured controls/cases for development; reserve 427/428 for a
candidate frozen before confirmation. Include replication or a strong anchor
where run variability makes an apparent gain ambiguous. If this clock window
cannot contain a meaningful full four-hour arm, report the actual Slurm-based
expected finish rather than shorten a scored arm or claim an invented deadline.

Before any Galvani action, complete [ML Cloud operations](../operations/mlcloud.md),
preregister exact methods, topology/optimizer seeds, base/source/fork hashes,
arm order, mechanism gates, raw fields, validation, dependencies, and bounded
GPU allocation. Inspect only exact authorized cluster/user/account resources.
Do not modify NEXT-WAVE-001, unrelated jobs, or Codabench submission 213.
After submission, record exact job IDs and timetable in STATUS and arrange
monitoring/retrieval to full raw validation. The prior user's “don't start the
next loop” applied to the earlier data-pull-only step; the latest instruction
explicitly asks this analytical review followed by a new three-lane campaign.
