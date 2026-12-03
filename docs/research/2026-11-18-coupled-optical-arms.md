# Coupled two-arm edits at a matched simulator budget

**Continuing the strongest donor wins the ten-topology mean.** The coupled
donor edit wins three cases by more than 0.01 at 768 rows. It loses six and
ties one. The carrier-energy shortlist and exact phase grid each win two.
All three proposal policies miss the predefined advancement criterion.

## Design and physical checks

Use the previous 68-row scout, with four positional donor transplants and
16 Adam updates each at learning rate 0.03. The six reused cases reproduce
the previous scouted losses exactly. Four further topology seeds from the
stored pilot list enter the local EBR comparison for the first time. The
donor pool excludes all ten target rotation orbits and the four original
energy-training orbits.

Identify two adjustable mirror-to-mirror links with a direct scattering
path through a shared ordinary beamsplitter. The scout's carrier field
selects the pair with the highest geometric mean of the two arms' power
times length. Each edit strategy screens candidates and refines **one**
branch. Continuation preserves the scout winner's exact Adam state. The
three edit strategies reset moments at their selected starts.

The coupled donor edit moves mirror reflectivities, link lengths and the
shared beamsplitter reflectivity toward the same reference donor. The
phase grid holds each arm's isolated-cavity round-trip tuning sum fixed,
changes the relative routing phases, moves the end transmissivities
toward balance and mixes the beamsplitter toward equal splitting. The
carrier-energy strategy uses the same phase proposals and screens the
four with the largest predicted balanced carrier energy. Each edit
strategy selects by exact feasible loss, then by constraint penalty
when its screen yields only infeasible candidates.

The preflight found that a fixed homodyne local oscillator prevented
simple power-ratio scaling at the detector. At fixed optics, the complex
carrier field is linear in source **amplitude**. Two solves give the
fixed field and the full field. For adjustable amplitude multiplier
(r), the predicted field is (E_mathrm{fixed} + r(E_mathrm{full} -
E_mathrm{fixed})). Evaluate the cap ratios from this field and
multiply the adjustable source powers by (r^2). The preflight checked
the scattering paths against the simulator's own matrix and compared
16 superposed fields against direct solves. Neither preflight contributed
a scored case. [Protocol](../../.journal/2026-11-18-coupled-arms/protocol.md) ·
[Amendment](../../.journal/2026-11-18-coupled-arms/amendment.md) ·
[Smoke receipt](../../.journal/2026-11-18-coupled-arms/carrier-smoke.log)

## Matched results

All policies spend 768 additional simulator rows after the common scout
and pair selection. The two phase policies each pay for 32 carrier solves.
The process shares these deterministic probes. Continuation and coupled
donor spend all 768 rows on full loss-and-gradient evaluations. The phase
policies each spend 736 rows on full loss-and-gradient evaluations.

| Policy | Mean best feasible loss | Difference from continuation | Wins / ties / losses | Difference on four additional cases |
|---|---:|---:|---:|---:|
| Continue donor | **1.308** | — | — | — |
| Coupled donor edit | 1.445 | +0.138 | 3 / 1 / 6 | +0.861 |
| Exact phase grid | 2.165 | +0.857 | 2 / 1 / 7 | +0.749 |
| Carrier-energy shortlist | 2.142 | +0.834 | 2 / 1 / 7 | +0.793 |

A tie is within 0.01. The descriptive topology-bootstrap 95% interval
for coupled donor minus continuation is −0.624 to +0.839. The coupled
donor method has five wins at 276 rows and is +0.077 worse in the mean.
At 84 rows it is +0.349 worse. At the common 736 full-gradient rows it is
+0.137 worse. Equalizing full-gradient calls also keeps both phase
methods behind. The coupled edit's mean on the six reused cases is 0.345
lower than continuation. The largest gain comes from seed 318147911.
Dropping that case leaves the coupled method +0.434 worse across the
other nine. The two phase policies each beat continuation on new seed
1290431902, with carrier energy reaching 0.698 versus 0.869.

The summed solver-call times were 276.9 s for continuation, 257.7 s for
coupled donor, 258.0 s for the phase grid and 262.2 s for the carrier
shortlist. These timings reflect parallel local workers and exclude
compilation. The result ranks equal charged rows.

## What the optics predicted

All 16 phase edits per topology preserved the signed round-trip tuning
sums modulo 360° to within 6 × 10⁻¹⁴ degrees before refinement. The
coherent repair reduced adjustable laser powers on 89 of 160 proposals.
On the selected starts, independent carrier solves reproduced the
predicted maximum cap ratios within 7.3 × 10⁻⁶. All 20 selected phase
starts passed the actual objective feasibility check. The strongest
predicted post-repair load over all grid points was 0.994 of the cap.

The carrier shortlist increased the geometric mean of arm powers at
its selected start by 6.97× at the median. Its top four included the
best exact grid start in only four of ten cases. Within-grid Spearman
correlation with negative feasible loss had median +0.66 and reached
−0.95 on seed 138635119. Field superposition and the tuning invariant
are useful for constructing and verifying moves. Stored carrier
power alone leaves out how the detector reads strain and noise.

## Reset and one-arm controls

The exploratory controls were defined after the initial two reused cases
and before the two additional control cases had scores. All methods in
this table use the same 768-row budget and scouted parent.

| Topology seed | Continue | Reset Adam at same point | One-arm donor edit | Coupled donor edit |
|---|---:|---:|---:|---:|
| 991426410 | 0.402 | 0.418 | 0.402 | **0.315** |
| 318147911 | 3.934 | 3.226 | **1.369** | 1.399 |
| 404327599 | 4.48313 | 4.48305 | 4.48302 | 4.48289 |
| 2056645490 | −0.257 | **−0.301** | −0.172 | −0.246 |

The coupled block wins independently of reset and one-arm search on the
first case. One-arm editing reproduces the largest apparent gain on the
second. Resetting Adam wins on one additional case. These controls
leave the effect of moving two arms and the beamsplitter together
open beyond the first case. [Control protocol](../../.journal/2026-11-18-coupled-arms/controls.md)

## Reproduction

The [manifest](../../.journal/2026-11-18-coupled-arms/inputs.json) pins the
backend and inputs. The [readout](../../.journal/2026-11-18-coupled-arms/result.json)
contains per-topology loss prefixes, paired effects, feasibility and optical
diagnostics. Raw case files retain all charged rows and the exact parent and
winner designs. [Checksums](../../.journal/2026-11-18-coupled-arms/SHA256SUMS)

```sh
export PYTHONPATH="$PWD/../differometor-fast/src"
export JAX_PLATFORMS=cpu OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
pilot_dir=.journal/2026-11-18-coupled-arms-replay
mkdir "$pilot_dir"
cp .journal/2026-11-18-coupled-arms/{run.py,optics.py,smoke.py,readout.py,controls.py,protocol.md,amendment.md,controls.md} "$pilot_dir/"
.venv/bin/python "$pilot_dir/smoke.py"
.venv/bin/python "$pilot_dir/run.py"
for seed in 991426410 318147911 138635119 1147884988 566727392 866637300 404327599 2056645490 1290431902 2014972613; do
  .venv/bin/python "$pilot_dir/run.py" "$seed"
done
for seed in 991426410 318147911 404327599 2056645490; do
  .venv/bin/python "$pilot_dir/controls.py" "$seed"
done
.venv/bin/python "$pilot_dir/readout.py"
```
