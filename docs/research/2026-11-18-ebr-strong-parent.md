# Strong-donor single-arm follow-up

**Continuation wins on all six topologies at both matched evaluation
budgets.** Mean best feasible loss at 276 additional evaluations is 2.4993
for continuation, 3.8077 for grid edits and 3.8444 for learned edits.

## Comparison

Use the strongest feasible checkpoint from a common scout of the four
highest-ranked positional donor transplants. Scout each chain with 16 Adam
updates, for 68 shared loss-and-gradient rows per case. Save the exact
parameter vector, optimizer moments and Adam age of the selected checkpoint.
The continuation arm spends all additional evaluations on that chain and
continues with its saved Adam state. It evaluates 276 rows and takes 275
updates from the selected point.

The two proposal arms share the previous pilot's two-variable chart applied
to the selected parent. It mixes mirror reflectivities toward a reference
donor in one coordinate and mixes the attached arm length and injected
power in the other. The grid arm screens a 4-by-4 lattice. The learned arm
starts at the same lattice points and descends the frozen energy inside each
point's cell. This keeps the 16 candidates distinct. Each proposal arm spends
16 exact loss-and-gradient rows screening all starts. It refines its best
four with identical 64-update Adam runs starting from fresh moments. This
charges 16 + 4 × 65 = 276 rows per proposal arm. Each arm can retain the
common feasible parent. All arms use learning rate 0.03.

The [protocol](../../.journal/2026-11-18-ebr-strong-parent/protocol.md) fixed
the split, stopping budget and success criterion before evaluation. Four
cases repeat the earlier single-arm pilot. The two next seeds from the
existing case list are new to the EBR comparison. All six target rotation
orbits are disjoint from the four that trained the frozen energy. All ten
orbits are excluded from the donor pool. The experiment uses the same
Differometor-fast root revision and float64 CPU grid as the previous pilot.
Training is reused. This follow-up consumes no additional calibration calls.

## Results

| Topology seed | Panel | Scouted parent | Continue at 276 | Grid at 276 | Learned at 276 |
|---|---|---:|---:|---:|---:|
| 991426410 | Reused | 2.341 | **0.597** | 1.971 | 2.043 |
| 318147911 | Reused | 4.800 | **4.045** | 4.245 | 4.236 |
| 138635119 | Reused | 4.696 | **2.430** | 3.742 | 3.666 |
| 1147884988 | Reused | 5.500 | **1.406** | 3.091 | 3.086 |
| 566727392 | New | 4.673 | **2.108** | 3.738 | 3.779 |
| 866637300 | New | 10.006 | **4.410** | 6.058 | 6.256 |

| Exact additional rows | Continue, mean | Grid, mean | Learned, mean |
|---:|---:|---:|---:|
| 84 | **3.7720** | 4.5738 | 4.6452 |
| 276 | **2.4993** | 3.8077 | 3.8444 |

At 276 rows, grid minus continuation is **+1.3084** in mean feasible loss
and learned minus continuation is **+1.3451**. Both lose on all six
topologies, including the two new cases. Learned minus grid is **+0.0367**.
With the predeclared 0.01 threshold, learned has one win, two ties and three
losses against the grid. The model displaced 15 of the 16 lattice points
on every case, and energy decreased on each displaced proposal. All 4,968
charged comparison rows and 408 common scout rows are retained. All
comparison gradients were finite. Re-evaluating the four-row scout's
winner in the scalar continuation agreed within 2.4 × 10⁻¹² in loss
and matched feasibility on every case.

A post-hoc diagnostic compares the proposal arms at 64 updates per
branch to the single continuation at 64 updates. Both proposal arms
beat the continuation on four cases in this comparison. The proposal
arms had spent 276 rows by then, and continuation had spent 65. The
diagnostic shows that the best of four edited branches can beat one
continuation at matched update depth. The single continuation wins the
allocation decision at matched simulator cost.

Summed simulator-call elapsed time across the six cases was 54.4 s for
continuation, 34.3 s for grid and 39.1 s for learned. The scalar continuation
and batches of four use different evaluation shapes. Compilation took a
summed 172.9 s across cases. Two local workers ran concurrently during the
repository audit. The experiment matches row count. These timings do not
establish a matched-wall-time ranking.

The single-arm chart misses the advancement criterion at this budget.
The result supports continuation over screening and refining four one-arm
branches. It leaves open other allocations, edits in a coupled two-arm
chart and longer-horizon performance.

## Reproduction

The [input manifest](../../.journal/2026-11-18-ebr-strong-parent/inputs.json)
pins the donor library, model, code and backend. Each case receipt contains
the exact scout checkpoint, edit latents, selected grid points and raw
feasible-loss traces. The [verified readout](../../.journal/2026-11-18-ebr-strong-parent/result.json)
contains both budget prefixes, paired deltas and timing.
[Source and output checksums](../../.journal/2026-11-18-ebr-strong-parent/SHA256SUMS)

Run from the repository root with the pinned Differometor-fast checkout.
The run writes fresh files and preserves any existing run records.

```sh
export PYTHONPATH="$PWD/../differometor-fast/src"
export JAX_PLATFORMS=cpu OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
pilot_dir=.journal/2026-11-18-ebr-strong-parent-replay
mkdir "$pilot_dir"
cp .journal/2026-11-18-ebr-strong-parent/{pilot.py,optimize.py,strata.py,readout.py,protocol.md} "$pilot_dir/"
.venv/bin/python "$pilot_dir/pilot.py"
for seed in 991426410 318147911 138635119 1147884988 566727392 866637300; do
  .venv/bin/python "$pilot_dir/pilot.py" "$seed"
done
.venv/bin/python "$pilot_dir/readout.py"
```
