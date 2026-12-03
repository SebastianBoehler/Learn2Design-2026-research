# Local EBR-style joint proposal pilot

**The three arms tied on all four held-out topologies.** The learned edits
improved the best result among branches 3 and 4 on three topologies relative to
their untouched donor starts. The learned edits beat random joint edits on
two topologies. The shared donors in branches 1 and 2 produced every winner.

## Design

Each edit acts on one laser-side input arm in a fixed size-3 UIFO topology.
One latent coordinate moves the reflectivities of the mirrors bounding the arm
toward a reference donor. The second moves the arm length and injected laser
power together toward the same reference. The chart holds mirror tunings fixed
while proposing the edit. Full-design Adam can then update every parameter.

A regularized quadratic energy learns to rank feasible simulator loss within
each chart, with infeasible points ranked by penalty after the feasible points.
The energy includes a cross-term for the two coordinates and uses the local
optical parameters as context. Training used 192 forward rows on four
calibration topologies. Exactly 96 rows were feasible, all on two of the four
topologies. The split excludes all eight calibration and evaluation target
rotation orbits from the donor pool. The fitted model receives no simulator
feedback from a test topology during proposal generation.

On each of four held-out topologies, all arms start with the same top two
positional transplants in slots 1 and 2. The donor arm uses transplants in slots
3 and 4 as well. The random joint arm uses two seeded latent draws for those
slots. The EBR arm starts from the same draws and takes 24 projected descent
steps on the learned energy. The three arms use the same 16 full-design Adam
updates, batch width of four, and **68 Differometor loss-and-gradient row
evaluations per topology**. This count includes the initial and final batches.
The comparison scores the best feasible loss encountered anywhere in each arm.

The [protocol](../../.journal/2026-11-18-ebr-pilot-v2/protocol.md) fixes the split,
controls and decision criteria. The [pre-evaluation amendment](../../.journal/2026-11-18-ebr-pilot-v2/amendment.md)
records two changes. A static preflight found that one preferred donor pair
lacked sufficient reflectivity and length contrast. The selected chart uses the
highest-ranked compatible reference from a pool of 16 donor orbits. The same
four starts and reference charts serve all appropriate arms. The first plain
CPU calibration attempt hit memory pressure and was stopped before recording
a completed training score file. All reported calibration and test runs used
the same `differometor-fast` root solver on the default dfbench grid in float64.
The first test topology received a separate, post-run plain Differometor check.

## Measured results

Lower loss is better. The last three columns show the best feasible loss among
slots 3 and 4, the slots that receive edited starts in the proposal arms.

| Held-out topology seed | Overall best, all arms | Donor slots 3–4 | Random joint slots 3–4 | EBR joint slots 3–4 |
|---|---:|---:|---:|---:|
| 991426410 | 2.204 | 5.428 | 4.334 | **3.728** |
| 318147911 | 4.886 | 7.549 | **6.858** | 7.501 |
| 138635119 | 4.676 | 7.546 | 7.600 | **7.285** |
| 1147884988 | 5.620 | **5.9206** | 5.9208 | 5.9214 |
| Mean | 4.346 | 6.611 | 6.178 | **6.109** |

The paired mean for EBR minus untouched donor is **−0.5023** in slots 3 and 4
(3 wins, 1 loss). EBR minus random joint is **−0.0695** (2 wins, 2 losses).
The last topology differs by less than 0.001 in those slots. The shared
top-two donors have identical loss and feasibility records at every scored
step. The winning parameter vectors also match exactly across arms. All eight
learned latent proposals moved and reduced predicted energy. Each proposal
changed at least one mirror reflectivity and the attached arm length. At the
initial evaluation, learned descent reduced exact loss for all three feasible
random edits and left the other five edits infeasible. The
held-out comparison produced 190 feasible rows out of 272 for donor, 171 for
random joint and 173 for EBR joint. All 816 held-out gradient rows were finite.

The two plain spot-checks, one winner and one edited start on topology
991426410, agree on feasibility and differ from their fast losses by at most
`3.6e-9`. They occurred after scoring and did not affect selection.

| Work | Simulator rows | Sum of measured elapsed simulator time |
|---|---:|---:|
| Donor, four targets | 272 value + gradient | 6.31 s |
| Random joint, four targets | 272 value + gradient | 7.09 s |
| EBR joint, four targets | 272 value + gradient | 6.24 s |
| EBR calibration, separate from held-out search | 192 forward only | 2.15 s |

Times sum the measured evaluation intervals after compilation. The workers
ran in pairs on the local CPU. Shared held-out compilation summed to 68.9 s
across targets. Calibration compilation summed to 37.5 s. The model fit took
about 1 ms, and all eight learned proposals together took about 1.3 ms.
Timings exclude setup, the abandoned plain calibration and the separate plain
spot-check. They describe this run under local contention.

The pilot did not meet its continuation criterion. The learned energy helped
some weaker donor starts, and the best feasible loss stayed equal to the
donor control. This tests interpolation of a single laser-side arm with 16
updates. Larger moves, deeper optimization and four-hour behavior remain open.

## Reproduction

Source and outputs are under [the local pilot directory](../../.journal/2026-11-18-ebr-pilot-v2).
The [manifest](../../.journal/2026-11-18-ebr-pilot-v2/inputs.json) pins the donor
library, model code and fast backend revision. The [readout](../../.journal/2026-11-18-ebr-pilot-v2/result.json)
contains paired deltas, feasibility and activation checks, and timings. Each
`eval-<seed>.json` holds all three score traces, bounded starts and their
recorded winning design. [Checksums](../../.journal/2026-11-18-ebr-pilot-v2/SHA256SUMS)

Run from the repository root. The simulator stages use exclusive output
creation to preserve the first run.

```sh
export PYTHONPATH="$PWD/../differometor-fast/src"
export JAX_PLATFORMS=cpu OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
pilot_dir=.journal/2026-11-18-ebr-pilot-replay
mkdir "$pilot_dir"
cp .journal/2026-11-18-ebr-pilot-v2/{run.py,proposal.py,readout.py,plain_check.py,protocol.md,amendment.md} "$pilot_dir/"
.venv/bin/python "$pilot_dir/run.py" prepare
for seed in 734878586 542733959 1344997542 1585717526; do
  .venv/bin/python "$pilot_dir/run.py" train "$seed"
done
.venv/bin/python "$pilot_dir/run.py" fit
for seed in 991426410 318147911 138635119 1147884988; do
  .venv/bin/python "$pilot_dir/run.py" eval "$seed"
done
.venv/bin/python "$pilot_dir/readout.py"
.venv/bin/python "$pilot_dir/plain_check.py"
```
