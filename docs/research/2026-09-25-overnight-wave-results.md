# Overnight wave: complete three-topology development result

September 25, 2026, after the final jobs completed at 10:12 Berlin. All 22
recorded `galvani`/`gfh527`/`gehler` job IDs read back `COMPLETED 0:0`.
The nine full arms and two mechanics pilots retain locally validated raw data.
The nine full-arm directories contain 3,036 files and 907,136,458 bytes; each
arm passed the frozen source-specific source, base/fork, clock, feasible-curve,
method, telemetry, array and file-hash checks. Source and exact jobs:
[deployment receipt](../../run_data/overnight-wave/deployment.json). Individual
capture receipts: `run_data/overnight-wave/retention-arm-{0..8}.json`.

![Full feasible-loss curves](figures/2026-09-25-overnight-wave-curves.png)

![Four-hour endpoints](figures/2026-09-25-overnight-wave-endpoints.png)

The [plot script](figures/plot_overnight_wave.py) verifies every source curve
hash and saved endpoint before rendering; [provenance](figures/2026-09-25-overnight-wave.provenance.json)
records its inputs. PNG, SVG and PDF versions are retained. Curves show best
physically feasible Objective loss by **scored** time; lower is better.

## Matched four-hour outcomes

| Topology | PORTFOLIO P | MEMORY M | NATIVE_TWIN T | Native N | Fixed proposals U | Submission 213 S |
|---|---:|---:|---:|---:|---:|---:|
| 423 | **-0.253365** | -0.209809 | 0.417290 | 0.356683 | -0.206510 | not measured |
| 425 | 0.313491 | 0.074027 | 0.232773 | 0.185342 | **-0.032796** | 0.000662 |
| 426 | 0.405114 | 0.404970 | 0.386294 | **0.159484** | 0.404380 | 0.282620 |
| Three-case mean | 0.155080 | 0.089729 | 0.345452 | 0.233836 | **0.055025** | unavailable |

Control rows are reused A100 four-hour results from the frozen
`lab/quota_dev/controls.json` ledger, not new runs. All three policies use
the matched topology/base and optimizer/proposal seeds on each case. The
three-case mean is a **development-panel** mean; S lacks 423, and the official
evaluation uses ten new topologies and H100. Relative to each case's strongest
retained control, P's losses differ by -0.046855, +0.346287 and +0.245630 on
423/425/426; M by -0.003299, +0.106823 and +0.245486; T by +0.623800,
+0.265569 and +0.226810. Thus P wins 423, but neither P nor M beats U's
three-case mean.

## What did and did not match the hypotheses

P's exact-seed 426 repeat **did not** reproduce its prior 0.154376 result:
the new endpoint was 0.405114. Acquisition and admitted starts were identical,
yet continuation diverged by step 2 and later donor lineage differed. The
0.005108 prior advantage over N426 was far smaller than the 0.250738 repeat
spread. The [mathematics audit](2026-09-25-next-mathematics.md) identifies
elapsed-clock learning-rate drift as essentially the **entire first-update
coordinate difference** between paired P/M runs. The prior-versus-new P426
clock bounds are consistent with its first observed loss difference, but the
old run lacks the second-step coordinates needed for exact attribution.
Neither finding proves the cause of the final endpoint spread. See
[repeat analysis](2026-09-25-overnight-wave-426-repeat.md).
P423 did find a negative basin and beat U423 by 0.046855, but its large harms
on 425 and 426 prevent a mean gain.

M's intended local mechanism **did activate**: paired selection-boundary raw
states show unchanged M survivors kept coordinates, both Adam moments and
correction ages, whereas P reset the histories even for unchanged survivors.
However, on 425 M already led P by 0.165861 **before** its first selection at
about 7,202 scored seconds. The later 0.239464 endpoint gap cannot be
attributed wholly to memory retention. M423 also trailed P423, and both were
far behind N426. Local state continuity and endpoint utility are separate
claims.

T's zero-proposal acquisition began continuation around 110 seconds rather
than P/M's roughly 990–1,012 seconds and led both 425/426 at 900 seconds.
That predicted early benefit did not persist at the final horizon. On 423 T
remained at 0.417290 while P and M reached negative loss. This policy also
changes which native starts occupy the two demes and their donor trajectories,
so the result does not isolate the 900-second proposal cost.

The candidate bottleneck is not simply update count or early progress. Useful
feasible basins arrive through particular restart/continuation histories, and
the measured elapsed-clock step-size difference is one concrete way paired
trajectories can branch early. Later choices remain confounded. We still lack
per-group powers, signed feasibility
headroom, and a device-level trace, so a specific physical constraint or GPU
mechanism cannot be declared the primary bottleneck from these arms.

No candidate is promoted to submission or untouched 427/428 confirmation from
this panel. New methods should be frozen around a discriminating mechanism,
tested at the full four-hour horizon against the strongest retained policy,
and repeated when any claimed gain is comparable to the observed run-to-run
spread.

## Independent follow-up reviews

The [mathematics audit](2026-09-25-next-mathematics.md) checked all 3,018
hash-listed payloads, reconstructed the first update and separated topology,
optimizer and runtime variation. The [ML review](2026-09-25-next-ml.md) reran
all nine validators and confirmed that memory retention damps the immediate
postselection displacement, while the 425 endpoint gap predates that event.
The [physics review](2026-09-25-next-physics.md) found that donor723's actual
perturbed birth points differ greatly, and that many good and bad endpoints
sit near parameter bounds; neither donor identity nor boundary count is a
sufficient explanation. The [systems review](2026-09-25-next-systems.md)
found nearly equal continuation throughput within each topology and no
established kernel bottleneck. Its telemetry timers overlap, so their totals
must not be added as independent overhead. All four reviews read multiple
primary full-text papers and separate transferable ideas from claims these
runs cannot support. The [next-wave proposal](2026-09-25-next-wave-proposal.md)
combines a bounded repeat/control contrast with distinct mechanisms.
