# Mathematics review of NEXT-WAVE-001

September 25, 2026. Independent local review of the retained raw; no cloud or
submission action. The six arms are valid four-hour A100 development runs on
previously inspected 425/426, not H100 hidden-topology confirmation.

## Exact evidence and decision

Read the [competition score](../scoring.md), [submission contract](../submission.md),
[submission 213 manifest](../../submissions/current/manifest.json),
[research guide](../agents/research-approach.md), [frozen protocol](../../lab/next_wave/preregistration.md),
[deployment](../../run_data/next-wave/deployment.json), per-arm
`run_data/next-wave/retention-arm-{0..5}.json` receipts, and raw `result.json`,
`curve.json`, `portfolio-state-*.npz`, `selected-starts.npz`, and auxiliary
arrays under [retained arms](../../run_data/next-wave/retained-20260925/arms).
The source-bound validators and hashes in those receipts are the validity
record; this review independently recomputed endpoints from feasible Objective
curves and first-step geometry, not the entire validator suite. Frozen source:
`eba9faa3c2d3b5c0ba9f0c1e5b6cd289d78426ca9a00e7dae785f4a96c648639`.

| Case and job | Method | Feasible best at 1/2/3/4 h | Strongest retained control |
|---|---|---|---|
| 426, 2915327 | C | .416193 / .409284 / .406013 / **.405152** | N .159484 |
| 426, 2915328 | P | .417901 / .408023 / .375429 / **.375429** | N .159484 |
| 426, 2915329 | U | .413896 / .406891 / .307963 / **.277578** | N .159484 |
| 425, 2915333 | C | .515708 / .417731 / .189513 / **.174532** | U −.032796 |
| 425, 2915334 | L | .852519 / .429724 / .417788 / **.410890** | U −.032796 |
| 425, 2915335 | R | .288539 / .232152 / .198574 / **.181265** | U −.032796 |

The endpoint is the minimum *logged, physically feasible* loss by 14,400
Objective seconds. C loses to contemporary P on 426 by .029723 and to N by
.245668. On 425, C and R beat historical N by .010810 and .004077 but lose to
U by .207328 and .214061; L loses to U by .443686. C425 also beats historical
P425 (.313491), but lacks a contemporary P425 control. These narrow native
comparisons cannot establish a new frontier, especially after the earlier
same-seed P426 observations spread .154376 to .405114. The prior equal-case
423/425/426 panel favored U (mean .055025) over P (.155080), M (.089729), T
(.345452), and N (.233836); S has no 423 observation. See the [overnight
panel](2026-09-25-overnight-wave-results.md) and [repeat audit](2026-09-25-overnight-wave-426-repeat.md).

## What the cooling contrast identifies

The 426 C/P pair has array-identical initial screening, admitted 16 starts,
first-step coordinates, moments, ages and losses. First gradients differ by at
most `1.42e-14`. The retained adjacent `portfolio-state-000000/000001.npz`
snapshots reconstruct fresh clipped Adam's first step as
`x₂ = x₁ − α g_clip/(|g_clip| + 1e−8)`, with maximum residual below `1.8e−15`
per arm. Fitted `α_C = .2`; fitted `α_P = .18732281885147`. Their second-state
maximum coordinate separation is `.0126771810`, equal within roundoff to the
step-size contribution; the first-gradient contribution is below `4e−14` in
coordinate units. The second evaluated losses already differ by up to `.252977`.
This is an observed local state transition, not proof of the eventual endpoint
cause.

The C mechanics pilot and C full arm also begin at identical coordinates, but
their first-state Objective times differ by about 9.5 s. Both reconstruct
`α=.2`; their second-state maximum coordinate difference is only `4e−14`.
The pilot stops after 2,401 scored seconds, so it verifies mechanics only.
Full C traces show 7,475 completed waves on 426 and 7,778 on 425, with the
registered decay reaching `.02` by the end. Cooling is therefore genuinely
indexed by completed gradient waves. The old P update uses elapsed progress:
`α(t)=.2[.1+.9(1−t/14400)]`. As [Adam's Algorithm 1](https://arxiv.org/pdf/1412.6980)
shows, a fresh bias-corrected first step follows the above coordinate rule;
the accessed arXiv v9 full manuscript supports this algebra, not any claim
that a particular schedule wins this optical problem.

The C/P endpoint contrast is a **whole-policy** comparison. At the first
continuation update C's alpha is 6.8% higher than P's; its later cooling depends
on throughput rather than clock time. Both policies still use timed restart
decisions. Their first donor events already differ: C's first restart is at
wave 2,003, P's at 2,032, with different slot/donor choices. Hence C's loss
cannot isolate whether elapsed-time sensitivity, starting step size, decay
speed, or adaptive donor branching mattered. The old P426 repeat lacked an
adjacent second-state snapshot, so the [earlier bounded timing calculation](2026-09-25-next-mathematics.md)
remains evidence for early clock influence, not a decomposition of its final
.250738 spread.

Geometrically, C and P enter the same 194-dimensional point. Their first
normalized downhill directions nearly coincide, but C travels about .0127
farther along some coordinates on that first step. Subsequent steps evaluate
different points, then donor replacement branches differ. A local separation
can plausibly change basin capture; the raw does not show the true global
landscape or uniquely attribute which branch produced the final difference.

## Design and telemetry consequences

The decisive clean timing ablation would match C's alpha to P's alpha **at
admission**, then freeze that common initial value and vary only clock versus
update-index progression, with equal capture burden and a preregistered
throughput scale. If it were tested, an invariant first update under artificial
host delay would support the timing mechanism; an endpoint advantage exceeding
repeat spread and the strongest complete case control would support practical
value. A single development-case win would still need full-budget replication
and a candidate frozen before untouched 427/428. Do not tune the 7,000-wave
decay from those held-out cases: H100 throughput changes how many waves occur
per second, so `α(k)` is not hardware-neutral.

The new state snapshots, alpha trace, feasible Objective curve, and sparse
auxiliary gradients are sufficient for the exact first-step attribution above,
but not every later optimizer transition. C/P telemetry reports 21.79/19.59 s
of sparse state capture; auxiliary capture records calls and files but no
separate capture duration. Those counters cannot by themselves partition host
delay from Objective GPU time, and overlapping timers must not be added.
A future-only narrow timing record could attach pre/post Objective-call and
serialization monotonic timestamps to the existing sparse records, without
another simulator call. This is an instrumentation question, not a reason to
alter completed campaign bytes.

[Patterson et al., *Empirical Design in Reinforcement Learning*, JMLR 25
(2024), full published PDF](https://www.jmlr.org/papers/volume25/23-0183/23-0183.pdf)
was accessed for variance and experiment-selection principles. Its domain is
different, but the design distinction applies: Objective evaluations within
one adaptive run are correlated measurements, while topology and optimizer
runs are the relevant replication levels. Three repeatedly inspected cases
and a same-seed repeat spread do not estimate the ten hidden-topology H100
mean. The raw signature of a robust improvement would be full-budget paired
feasible endpoints beating the strongest available complete reference across
cases and independent repeats, followed by a frozen confirmation panel; an
early curve or mechanism trace alone cannot satisfy it.
