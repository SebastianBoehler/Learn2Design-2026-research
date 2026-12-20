# Where the M4 Max spends a gradient evaluation

20 December 2026. All tests ran locally. We timed three different operations.
One simulator call produces a loss, power diagnostics and a physical gradient for
every design. A search step also makes proposals and updates curvature models.
A search result is the lowest feasible loss observed within the stated budget.

## What limits scaling

The [earlier twenty-layout comparison](2026-12-20-lux-figures.md#measuring-difo-on-the-mac)
measured DIFO 0.3.1 at 164 and 580 evaluations/s at batches 1 and 16.
[Feyer's figure](https://www.feyer.ai/de/news/lux#evaluate-faster) gives 561 and
2,319 on H100. The hardware and input populations differ. The exact Lux timing
vectors, precision and execution trace are unavailable. These numbers establish
a gap, with no way to assign it to cooling or one specific implementation choice.

In the [0.4.0 profile](data/2026-12-20-metal-scaling/profile.csv) on topology
23618854, the following effects were visible.

* **One design.** Three optical sweeps run concurrently. There were 15 Metal
  dispatches in the last call. The forward and reverse sweeps together consumed
  92.7% of the wall time. One call averaged about 6 ms. Separate native timers
  on the quantum sweep recorded median assembly of 0.62 ms and final CPU reverse
  work of 1.23 ms. Waits within refinement totaled about 2.60 ms on that worker.
  These intervals overlap other workers. Fusing factorization with the first solve
  and separately queuing that solve before waiting gave no reliable single-row win.
* **Sixteen designs.** The previous scheduler used two groups of eight. Each group
  ran three sweeps. Three balanced groups expose more independent CPU assembly,
  GPU solves and CPU adjoints. Extra dispatches can pay for themselves.
* **Large calls.** The retained factors cover 32 designs. A call with 2,048 rows
  runs 64 chunks. Before this change each chunk waited for every reverse sweep
  before starting the next forward pass. Going from 64 to 2,048 took dispatches
  from 152 to 4,827 and throughput from 731 to 727/s on this layout.
  Two calls used 57.93 CPU seconds in 5.631 wall seconds, about ten cores on average.
  The forward and reverse sweeps consumed 97% of elapsed time. We saw no detector
  cancellation replay here. CPU time includes waits that spin. It cannot measure GPU
  utilization or tell us how much faster a GPU-only solver would be.

## Solver experiment

We used DIFO source 2d5e9c5 (0.4.0) and the same local Metal binary for both
arms. The candidate divides the row count by five, rounds to the nearest
integer and limits the result to one through five groups. For adjacent full chunks a worker
starts its next forward solve as soon as its current adjoint releases the factors.
The original chunk size, short-tail order, detector replay and precision remain
unchanged. [Initial group sweep](data/2026-12-20-metal-scaling/sized.jsonl).

| Designs | Baseline /s | Candidate /s | Median paired change | Range across layouts |
|---:|---:|---:|---:|---:|
| 1 | 172.8 | 172.1 | +0.1% | −0.3% to +0.9% |
| 16 | 623.5 | 645.2 | +4.1% | +3.7% to +6.1% |
| 32 | 742.4 | 746.1 | −0.5% | −5.4% to +0.3% |
| 64 | 745.2 | 756.0 | +2.1% | +1.4% to +2.8% |
| 256 | 687.5 | 724.8 | +5.5% | +4.8% to +7.0% |
| 1,024 | 687.6 | 727.7 | +5.2% | +4.2% to +5.7% |
| 2,048 | 602.5 | 647.9 | +5.3% | +0.9% to +5.7% |

The [raw paired timings](data/2026-12-20-metal-scaling/simulator.jsonl) cover the first
three Round 4 layouts on this Mac at 50 frequencies. Each layout contributes its median
rate and median paired ratio (baseline seconds divided by candidate seconds). Each column
then takes the median across layouts. The last column gives the extremes of the three
paired ratios. The displayed rates and paired percentage therefore need not agree
exactly. There were 52 timed pairs at one design, 15 at 16, seven at 32, six at 64
and four at each larger batch. At 1 and 32 the scheduling decisions are unchanged.
Measurements at these sizes show run-to-run variation. This panel is smaller than the
earlier twenty-layout comparison. Keep the two baselines separate.

Every pair matched exactly on all returned arrays, including gradients. Dispatch
counts matched for complete 32-row chunks. The nine Apple GPU integration tests
also passed against the native reference, including cancellation in the final row
of a second full chunk.

## Search throughput

The [timed blocks](data/2026-12-20-metal-scaling/timings.csv) compare the previous
serial optimizer and solver with concurrent optimizer updates and adjusted group
counts. Each path owns a symmetric rank-one curvature model and a random stream.
Six workers update paths at widths of at least four. A barrier precedes the deadline
and every decision. The 32-row limit means none of these calls crossed a chunk boundary.

| Active paths | Before, designs/s | After, designs/s | Median paired speedup |
|---:|---:|---:|---:|
| 1 | 127 | 125 | 0.99× |
| 2 | 179 | 175 | 0.99× |
| 8 | 282 | 405 | 1.43× |
| 16 | 348 | 490 | 1.41× |
| 32 | 378 | 529 | 1.41× |

For each layout we screened the [48-design library](2026-12-20-lux-matched.md)
in four orientations and used the top transferred designs. We fixed the optimizer
seed at 506450585. Five warmup steps preceded seven alternating blocks of ten steps.
We checked exact path coordinates, best feasible losses and current penalized losses
after each block. Rates are medians of per-layout median rates. Speedup is the median
of the 21 paired time ratios. Screening, initial compilation and selection are outside
the timer. The [adaptive pilot](2026-12-20-metal-pools.md) spends much of its time at
width two. At width 32 each path gets about 16.5 steps/s versus 87.7 at width two.
Keeping 32 paths throughout could reduce depth. It needs a paired wall-clock test.

## Can a paused path recover?

The [ten new layouts](data/2026-12-20-metal-scaling/donor-free.csv) use no library.
Each had eight independent starts, two per recipe from the
[initialization study](2026-12-20-donor-free-search.md). Both policies shared the
first 128 steps and copied all optimizer and random state. We charged 1,792 full
evaluations to each policy per layout, including the prefix. All observations
remain eligible for the feasible record.

* Fixed selection advanced the two lowest feasible losses for another 384 steps each.
* Dynamic selection reconsidered all eight paths after every 32 steps of two paths.
  For each path, take the drop in current penalized loss over its own last 64 queries,
  clamped below at zero. Subtract this drop from current loss and take the smaller
  of that projection and the best feasible loss. Advance the two lowest scores.
  Break ties by path number. [All 120 choices](data/2026-12-20-metal-scaling/choices.csv)
  include paused paths that resumed with their original curvature model.

Mean reference loss fell from 0.40373 to 0.36878. Four wins, three ties and three
losses give a median paired change of zero. Case 4 accounts for 81% of the net gain.
It resumed path 4 after the first two blocks. Omitting that layout leaves a mean
change of −0.00755. The paired 95% percentile bootstrap interval for the mean change
was [−0.09337, +0.00108] using 100,000 resamples of ten layouts with seed 20261220.
Keep this rule experimental. These short results do not establish an advantage at
60 seconds or four hours.

Stock dfbench 0.3.3 and differometor 0.0.5 rebuilt each topology, matched parameter
order and checked all 20 endpoints at 50 frequencies. All stayed in bounds, including
the 4 km ceiling, with zero penalty. Hard, soft and detector maxima stayed within
3.5 MW, 2 kW and 0.01 W. Worst absolute loss discrepancy was 3.02 × 10⁻⁹ or less.
See the [reproduction example](../../lab/valley_next/metal_match/README.md#donor-free-progress-experiment).
The local archive is under `run_data/metal-scale-20261220/`.

## Repeat the paired simulator test

This comparison uses an Apple Silicon editable build with the same compiled
library in two separate module locations. The baseline uses the original
Python scheduler. In the Learn2Design checkout, with DIFO in the sibling
directory and its Metal extension built, run the [paired test](data/2026-12-20-metal-scaling/paired.py).

```sh
out=$(mktemp -d)
mkdir -p "$out/old"
cp -R ../difo/src/difo/metal "$out/old/"
git -C ../difo show 2d5e9c5:src/difo/metal/precise.py >"$out/old/metal/precise.py"
export PYTHONPATH="$out:$PWD/../difo/src" JAX_PLATFORMS=cpu DIFO_PROFILE=cold-fused
export DIFO_NATIVE_THREADS=6 VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
for seed in 23618854 1163171564 872225868; do
    ../difo/.venv/bin/python docs/research/data/2026-12-20-metal-scaling/paired.py "$seed"
done
```

Use the JSON lines following each topology announcement. Each line contains
the topology seed, batch size and alternating pairs of wall seconds in the
order baseline then candidate. The script alternates execution order, uses
uniform physical designs and excludes one warmup per shape. It changes the
input slice between calls where possible. Batch 2,048 uses the entire input.
