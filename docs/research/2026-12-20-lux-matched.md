# How quickly does a bounded 3×3 search reach low loss?

20 December 2026. **The hybrid reached −0.9 on two of ten released layouts within a minute.**
It did not beat Lux or our best four-hour mean. All new computation ran on a local Apple
M4 Max. The design library and historical baselines came from previously saved runs.
Lower loss is better.

## Timing on the ten Round 4 layouts

Each cell uses the best feasible design received by the cutoff. The mean includes every
layout. Standard errors describe variation across the ten layouts, with one seed pair per layout.
The early checkpoints come from the same runs. Each count is out of ten.

| Starts | Seconds per layout | Mean ± SE | ≤ −0.7 | ≤ −0.8 | ≤ −0.9 |
|---|---:|---:|---:|---:|---:|
| Fresh | 20 | −0.008 ± 0.097 | 0 | 0 | 0 |
| Hybrid | 5 | +0.287 ± 0.145 | 0 | 0 | 0 |
| Hybrid | 10 | −0.306 ± 0.155 | 1 | 1 | 0 |
| Hybrid | 20 | −0.453 ± 0.151 | 6 | 1 | 1 |
| Hybrid | 30 | −0.525 ± 0.139 | 6 | 3 | 1 |
| Hybrid | 60 | −0.591 ± 0.141 | 7 | 6 | 2 |

The [reference scores](data/2026-12-20-lux-matched/scores.csv) cover 30 primary
and common-time designs. All passed stock dfbench. The maximum absolute difference
from Metal was 2.59 × 10⁻⁶. The [checkpoint checks](data/2026-12-20-lux-matched/checkpoints.csv)
repeat 20 and 60 seconds and add 5, 10 and 30 seconds. Last digits vary across CPU
replays. The hybrid improved on fresh starts on nine layouts at 20 seconds, with a
paired difference of −0.445 ± 0.104. They averaged 3,870 and 3,834 queries respectively.
The order alternated by case. At 60 seconds the best loss was −0.91549 on case 5.
Cases 2, 8 and 9 ended at −0.032, +0.327 and −0.224. Those three outcomes account
for much of the remaining gap. The next experiment should test how to recognise an
unpromising pool before spending the rest of the minute on its survivors.

### Seconds compared with our earlier search

The [first recorded crossings](data/2026-12-20-lux-matched/first-hits.csv) include
misses as blank times. I checked the exact first Metal designs independently on CPU.
Case 5 reached −0.8 in 6.16 s and −0.9 in 15.41 s. Case 6 reached −0.9 in 57.30 s.
Among the six layouts reaching −0.8, the median time was 31.7 s against 1,284.1 s
on those same six in the earlier b218 library search. That comparison conditions on
success. All ten b218 runs eventually reached −0.9.

A second comparison uses **all ten**. At each elapsed time take the latest best feasible
loss on every layout and average those ten values. The [first times for that mean](data/2026-12-20-lux-matched/mean-times.csv)
use the recorded solver curves. These are seconds of search per layout. They exclude
offline library construction. Only the saved final designs from b218 have an independent
reference score. The thresholds are descriptive, chosen after the run.

| Mean loss threshold | Hybrid on M4 Max | Earlier b218 on H100 |
|---|---:|---:|
| −0.45 | 19.6 s | 350.6 s |
| −0.50 | 25.8 s | 393.1 s |
| −0.59 | 59.1 s | 544.0 s |
| −0.90 | Missed by 60 s | 3,304.1 s |

The earlier search developed 192 trajectories until its first cut at 2,000 queries
per trajectory. Its first logged feasible design took 72–95 s. The hybrid quickly
concentrates compute on eight starts. Initial breadth, library, hardware, compilation,
solver and clock implementation all differ. The measurements support an early-time
advantage for this combination. They cannot isolate Metal speed or establish a
speed advantage over Lux, whose announcement gives no early curve.

The [archived H100 endpoints](data/2026-12-20-lux-matched/archive.csv) gave −0.81192
for uniform starts with branching (b216) and −0.97807 ± 0.00795 for library starts
with branching (b218) in four hours. The respective gaps to Lux for the one-minute
hybrid and four-hour b218 are 0.57099 and 0.18393. No Mac layout reached −0.978
in a minute. A short screen cannot decide the four-hour ordering.

## What accounts for the gain?

Five of the 20 fresh trajectories survived the first cut in the hybrid. None survived
the second. Every final winner descended from a transferred design. Fifteen of 39
[projected restarts](data/2026-12-20-lux-matched/jumps.csv) improved the running
record at least once and seven produced the final winner. Their independent value is
unresolved because a continuing parent could also have improved.

In a [follow-up](data/2026-12-20-lux-matched/quota.csv), I kept all 256 screened designs,
including all 64 fresh designs, and advanced the eight best transfers. The first six
were identical to the hybrid's six. All three methods used 2,304 evaluations through
the second cut, including screening. The comparison stops before any projected restart.

| Trajectories advanced | Mean reference loss ± SE |
|---|---:|
| Eight fresh from 256 fresh | +0.226 ± 0.063 |
| Six transfers and two fresh from the mixed pool | −0.311 ± 0.153 |
| Eight transfers from the same mixed pool | −0.387 ± 0.134 |

The eight-transfer variant returned byte-identical physical vectors on eight layouts.
It improved case 7 from −0.646 to −0.829 and case 9 from +0.485 to −0.099.
All 30 designs passed the reference checks. This points to the transferred settings
as the source of the early advantage. Reserving two places for fresh starts cost
two promising transfers on this panel. The follow-up used the locally built 0.3.1 wheel
and reproduced the prototype's initial losses exactly on all ten pools.

## What is matched

[Feyer’s Lux announcement](https://www.feyer.ai/news/lux) reports −1.1620 ± 0.0072 standard
error on the ten released Round 4 layouts. Each had one four-hour run on one H100.
Feyer describes 192 transferred starts, 64 random starts and a restart after 90 seconds
without improvement. Feyer's larger search spaces and the previous 40 km designs
are outside this experiment.

The Mac runs used the [organizers’ ten topology and optimizer seed pairs](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/competition_data/round4/seeds.csv).
Feyer reports using these layouts but does not specify optimizer seeds in the announcement.
I used 3×3 UIFOs, the default 50 frequencies and all original dfbench parameter bounds.
The length range is 0.1–4,000 m, including each tied spacing. Every accepted score must
pass the original power checks at 3,500,000 W hard side, 2,000 W soft side and 0.01 W detector.
The readout is the arithmetic mean of the ten best feasible losses, consistent with the
[scoring definition](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md).

Hardware, runtime, solver and search implementation differ from Lux. The M4 Max used the frozen
DIFO Metal prototype with JAX on CPU for host operations. Each search ran in a new process.
The local clock starts after problem and solver construction. It includes generating candidates,
lazy compilation, every evaluation and optimizer work. An in-flight batch returning after the
deadline is excluded in full. Independent verification occurs after selection. This is a timed
research harness, separate from the organizers’ submission runtime. The layouts were already
known from earlier development. The result gives no blind estimate on new layouts.

## How transfer works

The bank contains 48 completed four-hour designs from an existing, separate A100 harvest (b167).
It took 192 A100-hours for those 48 earlier runs, in addition to the prior library work.
This study used only locally saved artifacts. I checked the donor source hashes, parameter
maps and the ancestry through the 1,996-entry lib-v6 library. No target is present in
either bank under rotation or reflection. The transfer uses four rotations of each donor.
The resulting 192 placements share 48 underlying designs.

The first 64 starts are shared between the hybrid and donor-free methods. They use the
[transmission-scaled mirror tuning and mixed masses](2026-12-20-donor-free-search.md)
with independent mass draws. The donor-free method adds 192 further fresh starts.
The hybrid adds the 192 placements. Both screen all 256 by penalized loss. The hybrid
advances six transfers and two fresh starts. The donor-free control advances its best eight.
This comparison includes both the library and the quota.

After 128 queries in each surviving lane, keep four by feasible loss. At 384 keep two.
At 768 retain the best feasible parent and restart another optimizer from its best point,
moving ten chart units along the negative gradient projected into the lower-curvature
half of its SR1 eigenbasis. Repeat every 1,024 queries per lane. Keep every feasible
record through the cuts. A restart producing the winner establishes lineage. A paired
run without that intervention would be needed to isolate its contribution.

## Separating transfer from reuse of a target result

I separately tried to recover short-arm performance from three earlier case 2 designs
with long arms. I set their over-limit lengths to 3,999, 3,800, 3,200 or 2,000 m, or
scaled all lengths so the longest was 3,999 m. Each of the 15 trials and one earlier
in-bounds control received 2,048 new queries inside the stock box. This diagnostic
uses prior knowledge of the target and is excluded from all timed comparisons.

The [shortened designs](data/2026-12-20-lux-matched/shortened.csv) all passed stock
checks. The best recovered loss was −0.68649 versus −0.81896 for the original
in-bounds control. The suffix 0 denotes proportional scaling.

## Package and reproduction

Repeat the [public wheel check](../../lab/valley_next/metal_match/README.md)
with [DIFO 0.3.1](https://pypi.org/project/difo/0.3.1/). The hybrid search lives
in this repository. The Python package supplies the Metal solver. The bank builder
checks the [48 source hashes](data/2026-12-20-lux-matched/bank.csv) and reproduces
the original bank byte for byte.

In a clean Python 3.12 environment, the [public wheel replay](data/2026-12-20-lux-matched/pypi-case5.json)
repeated case 5, selected because it was fastest. It reproduced all 753 corresponding
improvements in loss, lane and query count, reaching −0.9 at query 3,210 in 17.08 s.
The 24 s search process took 26.90 s including startup and output. A separate reference
check gave −0.91174532. Installation, bank construction and verification were outside
that time. A local build of DIFO commit 85f0004aab0ee466eec7d2c0a88ebe55d2b0f36d
also reproduced the common prefixes for both case 1 methods and case 5 hybrid.

The [60 s designs](data/2026-12-20-lux-matched/endpoints.jsonl) include physical
coordinates and parameter order. Use that same order for each case's [first hits](data/2026-12-20-lux-matched/crossings.jsonl).
[Run timings](data/2026-12-20-lux-matched/timings.csv) distinguish attempted and
admitted evaluations. The original study used a frozen development build.
Local run records, source hashes and scripts are under `run_data/lux-matched-20261220/`.
Start with README.md, protocol.md, frozen.sha256 and SHA256SUMS.
