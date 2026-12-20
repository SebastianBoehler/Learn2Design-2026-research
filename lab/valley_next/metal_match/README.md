# Bounded Metal search

This is a research runner for one stock 3×3 Learn2Design layout on Apple Silicon.
It uses the original 50 frequencies and parameter box. A design enters the record
only if it passes the hard-side, soft-side and detector power limits. The clock
includes start generation, the 256-design screen, any lazy compilation, optimizer
updates and all probes. Construction of the problem and solver precedes the clock.
The final in-flight batch may return late. The runner rejects that entire batch.

## Local reproduction

The timed study used a frozen DIFO Metal prototype. We tested the reusable
runner on Apple Silicon using the public DIFO 0.3.1 wheel. From the repository
root, these commands rebuild the offline bank from b167, verify its digest
and repeat the 24-second case 5 package check. The bank is outside the search
clock. The raw harvest records under `.journal/` are required for rebuilding it.

```sh
out=$(mktemp -d)
uv venv --python 3.12 "$out/env"
python_difo="$out/env/bin/python"
uv pip install --python "$python_difo" 'difo[metal]==0.3.1'
export PYTHONPATH="$PWD"
export JAX_PLATFORMS=cpu DIFO_PROFILE=cold-fused DIFO_NATIVE_THREADS=6
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
bank="$out/bank.json"
"$python_difo" -m lab.valley_next.metal_match.bank "$bank"
"$python_difo" -m lab.valley_next.metal_match.benchmark \
  --topology-seed 18242685 --optimizer-seed 846678775 \
  --seconds 24 --bank "$bank" --out "$out/hybrid.json"
"$python_difo" -m lab.valley_next.metal_match.verify "$out/hybrid.json"
```

Omit the bank build and `--bank` to run entirely from fresh starts. The primary
study used `--seconds 60` for each hybrid. Set `--seconds 14400` for
a four-hour search. Use a fresh process and output file for every seed pair.
JAX runs the chart, derivatives and host operations on CPU. The explicit
`Precise` bridge dispatches the optical solves on Metal. A successful result
must contain Metal dispatches. The verifier uses stock dfbench without DIFO.

## Method

The first 64 starts use near-resonance mirror tuning with mixed masses. The
next 192 are either independent fresh starts or four rotations of each of
48 distinct off-target layouts. The bank format is a JSON object with an
`entries` list. Each entry supplies a `topology` and the physical parameter
mapping `kv` in the same format as the [VALLEY library](../../valley/README.md).
Exclude target orbits throughout the ancestry of any replacement library.

Advance eight starts by penalized loss, reserving two places for fresh starts
in the hybrid. Cut to four lanes after 128 queries and two after 384. At 768,
continue the best feasible parent alongside a fresh optimizer displaced along
the projected negative gradient. Repeat after 1,024 queries per lane. The
projection uses the half of the SR1 eigenbasis with smallest absolute eigenvalues.
The historical record is independent of every cut.

The [measured comparison](../../../docs/research/2026-12-20-lux-matched.md)
used the archived research scripts. This package extracts the method for reuse.
Clock-based runs can differ in query count and endpoint. The original arrays,
timestamps and source hashes live under `run_data/lux-matched-20261220/`.

## Adaptive replacement

Add `--adaptive` to the bank command, and use `--seconds 60` for the
[ten-case study](../../../docs/research/2026-12-20-metal-pools.md).
This variant advances the eight best transferred starts. If the record is
above −0.3 after the second cut, it screens 208 lib-v6 donors in all four
rotations. These donors are selected by best source loss per topology orbit.
The two incumbents then compete with the four surviving challengers.
If the clock runs out during replacement, the previous record still counts.
The replacement screen uses IDs 1000–1831 in donor order, four rotations each.
The bank must record the SHA-256 digest of lib-v6 in `lib_v6`. The library
is read from the same archive as the bank's source data.

## Full gradient throughput

Use the same Python environment and thread limits. The
[simulator comparison](../../../docs/research/2026-12-20-lux-figures.md)
uses the 20 seeds listed in [metal.csv](../../../docs/research/data/2026-12-20-lux-figures/metal.csv).
Pass topology seeds as positional arguments. To repeat one layout, run

```sh
"$python_difo" -m lab.valley_next.metal_match.throughput 23618854
```

Each JSON line records one batch size. Ignore the topology announcement from
the simulator. Each batch size uses nested prefixes of 2,048 fixed uniform
physical designs. The first call compiles and warms up. Three timed blocks
wait for all outputs. The median time per call determines the rate. The
panel summarizes those rates with a median across layouts. Input generation,
chart operations, search decisions and compilation are outside this timing.

## Donor-free progress experiment

The [scaling study](../../../docs/research/2026-12-20-metal-scaling.md) uses
eight paths and 1,792 full gradients per method. To repeat the largest change,
use the editable DIFO checkout with Metal built and the thread settings above.
The example recomputes the identical prefix for each method. The paired study
copied that state after 128 steps and charged the prefix to both methods.

```python
import difo

difo.configure(profile="cold-fused", device="cpu")
from difo.metal import Precise
from lab.valley_next.metal_match.progress import ProgressSearch, panel_starts

p = difo.make_fast_problem(163134279, size=3, n_frequencies=50)
starts = panel_starts(p, 135004)
for dynamic in (False, True):
    search = ProgressSearch(p, Precise(p), 932400, float("inf"))
    with search.updates:
        completed = search.panel(starts, dynamic=dynamic)
    assert completed and search.record.queries == 1792
    print(dynamic, search.record.best, search.record.events)
```

For case i (1 through 10), take the topology and optimizer seeds from
[the endpoints](../../../docs/research/data/2026-12-20-metal-scaling/donor-free.csv)
and use 135000 + i for the starts. The progress rule remains experimental.
The timed adaptive method above keeps its existing selection rule.
