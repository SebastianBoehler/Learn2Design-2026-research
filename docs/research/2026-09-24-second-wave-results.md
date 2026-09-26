# Second wave: full-budget results on measured topology 426

September 24, 2026, after the three 14,400-second Galvani arms completed.
REFINE 2912478, PORTFOLIO 2912482 and DRIVE 2912486 all terminated
`COMPLETED 0:0`; the six pilot/smoke jobs and three science smokes also
completed `0:0`. No job from this exact schedule remains queued. The three
full arms and three 2,400-second mechanics pilots are retained locally as
[338 files, 288,149,993 bytes](evidence/2026-09-24-second-wave-retention.json).
Every local source/hash/clock/Objective-curve/endpoint/method validator passed.
The REFINE validator's seeded proposal replay needed a 2e-13 float tolerance
for a cross-platform difference of at most 3.6e-15; retained file and array
hashes remain exact. The remote frozen source and scientific results were not
changed. All three cases used topology seed 426, optimizer seed 200108, base
hash `138a07c7c6025007af3ac71f37ae890ab32fc6cab5e2cb0c6e9bffd00666031d`,
and frozen second-wave source
`b406a6f2cc72f9535dc251108c07dc908cd376990b0c2f4a7f4d9453179275a4`.

| Four-hour policy on 426 | Best feasible loss | Difference from N (lower is better) |
|---|---:|---:|
| **PORTFOLIO** | **0.154376** | **−0.005108** |
| Native N | 0.159484 | 0 |
| Submission 213 S | 0.282620 | +0.123136 |
| REFINE | 0.287717 | +0.128233 |
| DRIVE | 0.327888 | +0.168404 |
| Quota Q | 0.388637 | +0.229153 |
| Fixed proposals U | 0.404380 | +0.244896 |

The [full feasible-incumbent curves](../../run_data/second-wave/retained-20260924/second-wave-426.png)
show all seven policies on the same scored clock. The controls N/S/U/Q are
previous completed A100 runs on the same public base and optimizer seed, not
concurrent replications. PORTFOLIO's 0.005108 advantage over the strongest
control is real for this run, but small relative to unknown run-to-run and
topology variation. No new policy has a 423 or 425 result, so there is no
defensible new-method mean or hidden-topology rank estimate.

| Best feasible loss by scored time | 1h | 2h | 3h | 4h |
|---|---:|---:|---:|---:|
| Native N | .414604 | .204586 | .173617 | .159484 |
| PORTFOLIO | .414970 | .407373 | .172884 | **.154376** |
| Submission 213 S | .415764 | .412376 | .298289 | .282620 |
| REFINE | .410775 | .407696 | .298458 | .287717 |
| DRIVE | .417365 | .356789 | .338545 | .327888 |
| Q | .416010 | .408071 | .406004 | .388637 |
| U | .413305 | .407405 | .405827 | .404380 |

## What the raw mechanisms say

**PORTFOLIO.** It spent 900.3 scored seconds on the same 8,192 fixed-proposal
acquisition and admitted eight native plus eight proposal starts. All eight
proposal starts came from island 0, so the method did not solve proposal-island
concentration. The source partition and within-group restarts were verified;
the native half finished with best feasible loss 0.404894, while the proposal
half supplied the 0.154376 endpoint. Its first score below submission 213 was
at 8,326 scored seconds (2h18m), and it first edged below native's final
0.159484 at 13,278 seconds (3h41m). An early-loss cutoff would have missed
the eventual result.

The retained lineage records narrow the interpretation further. A public-corpus
donor restart entered a proposal-partition slot at optimizer step 3,563
(lineage 28); selection at step 5,831 copied that lineage into slot 15
(lineage 37). The final retained state identifies lineage 37 as the best chain,
and the final Objective curve's winning evaluation came from the proposal half.
Thus the observed gain is a **complete-policy effect of the protected portfolio
with its donor restarts**. It does not establish that the original island-0
proposal itself was the source of the win or that preserving native starts
helped on 426. There is no matched ablation here that isolates partitioning
from donor arrival, slot count, or schedule.

**REFINE.** It gave 128 nominees 32 actual Adam updates and handed off their
coordinates and optimizer state after 591 scored seconds, within the 1,800s
cap. The selected 16 comprised ten native and six proposal nominees; only six
were among the 16 best by initial nominee loss. Early continuation therefore
changed admission substantially, and its mechanics validated, but its 0.287717
endpoint loses to submission 213 by 0.005097 and to native by 0.128233. A
short continuation ranking is still an imperfect proxy for four-hour value.

**DRIVE.** Four scheduled profiling episodes at 900/1,800/3,600/7,200 scored
seconds executed. Across the eight profiled chains, eight squeezing stages and
two of eight power stages accepted real feasible changes; all trials charged
57.4 seconds in total, below the 1,440-second cap. Its 0.327888 endpoint
loses to native by 0.168404 and to submission 213 by 0.045269. Local profile
acceptance demonstrates that the mechanism operates, not that the whole
policy improves the scored result.

The three 2,400-second pilot losses are mechanics diagnostics and are not in
the four-hour comparison. This completed development test uses only one known
topology and one optimizer seed per policy on A100 rather than the official
H100/ten-hidden-topology evaluation. It supports keeping PORTFOLIO as a
candidate for later scrutiny, not replacing submission 213 or asserting a
negative mean. Untouched 427/428 have no scored outcomes from this schedule.
