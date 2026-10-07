# Design-space geometry: local structure of N's endpoints and the next runs

October 7, 2026, 15:15 Berlin. Continues
[the geometry handoff](2026-10-07-handoff-geometry.md); also weighs the external
read-only review of the same day (Grok, uploaded by the user), which ranks the same
geometry bets (HVP/Newton, linewidth coordinates, hard-power boundary, inner squeeze
angle, resonance lock) and asks to judge them against published Round 3 values.

All measurements are local CPU research runs on the public problem function at the
retained 4-hour A100 N designs (`best_bounded`, `run_data/r3diag-20261006/raw/`).
No cloud resource was used. Raw: `run_data/geometry-20261007/hessian/*.json|npz`.

## 1. N's endpoints are local optima in every local sense

`lab/geometry/hessian_probe.py`: unit-box coordinates; box-active coordinates held
fixed; powers above 97 % of their limit linearised as constraints; NNLS multipliers;
exact reduced Hessian of the Lagrangian from Hessian-vector products; every predicted
move verified with true evaluations (line search along the six most negative
eigenvectors, the modified-Newton step and bound-releasing coordinates).

| Case | Loss | Tangent dim | Negative eigs | Eigen range | Newton model | Best verified move |
|---:|---:|---:|---:|---|---:|---:|
| 1 | 0.283 | 116 | 8 | −2.9e6 … 1.7e10 | −0.0015 | −0.0005 |
| 4 | 0.185 | 110 | 7 | −1.0e3 … 6.8e7 | −0.0010 | −0.0003 |
| 6 | −0.305 | 108 | 2 | −6.7e6 … 2.4e13 | −0.024 | −0.0047 |
| 9 | 0.407 | 143 | 2 | −4.5e4 … 4.5e11 | −0.0009 | −0.0020 |

- The designs are saddles, not strict minima, but the landscape is so stiff (largest
  eigenvalues 1e7–1e13; about half the directions flat to 1e-9) that negative-curvature
  escapes reach only ~1e-5 in u before other walls stop them. Gains: at most 0.005.
- Stiffest coordinates are reflectivities and tunings (90th-percentile |H_ii| 1e6–1e10;
  cases 6 and 9, `stiffness_by_property`),
  i.e. high-finesse resonances; mass, squeezer level and angle are flat (dead).
- Bound release (14–32 coordinates per design want to leave a bound; mostly the
  sigmoid-saturated ones) gains at most 0.0003.
- Hard-power boundary: pushing case 6's lasers to the limit (×1.014, ratio 0.995)
  gains nothing (−0.305 → −0.303). Case 1 is power-limited at the expected
  shot-noise shadow price (λ ≈ 0.19 per unit ratio): 1 % more allowed power ≈ 0.002.

Consequence: handoff experiments 1–3 (curvature-scaled local search, linewidth
coordinates as a refinement device, boundary projection) cannot close a 0.4–0.8 gap
at the endpoints; they agree with fact 3 (L-BFGS polish 0.001–0.005). They are not
rejected as early-trajectory devices, but no evidence supports spending GPU on them.

## 2. The gap is a structural basin: N's "+0.45 plateau"

Per-band log10(sensitivity/reference) (`diagnostics.log10_ratio_by_frequency`):

| Design | 20–55 Hz | 61–170 | 190–525 | 587–1620 | 1.8–5 kHz | Mean |
|---|---:|---:|---:|---:|---:|---:|
| N case 5 / 9 / 2 (typical) | +0.3 | +0.45 | +0.5 | +0.47 | +0.3 | ≈+0.40 |
| N case 6 (donor basin) | +0.32 | −0.13 | −0.55 | −0.61 | −0.55 | −0.305 |
| Corpus best (other topology) | −0.19 | −0.35 | −0.49 | −0.51 | −0.47 | −0.399 |
| Corpus top-100 mean | −0.23 | −0.40 | −0.50 | −0.38 | −0.16 | ≈−0.33 |

Most N runs end on the same flat ~+0.45 profile (corpus rank ~5000 looks identical).
The good basin is ~1.0 lower in log10 between 190 Hz and 5 kHz, a factor 10 in
amplitude: more than ideal 10 dB squeezing (−0.5) can give, so structure (how stored
power turns into signal) must change. Plateau designs reach the 3.5 MW hard limit
with only ~100 W total laser input (case 1: 114 W; case 9: 100 W); the case-6 design
uses ~620 W. Plateau power is stored where it yields little signal.

## 3. Donor symmetry (handoff idea 6) closed offline

Canonicalising Round 3 topologies under the grid's D4 symmetry (positions and
beamsplitter orientations) lowers the nearest corpus distance by only one character
(7–8 → 6–7 of 22; case 8: 5), and the nearer donors are not better (best within
distance ≤6: +0.41 to +4.0). No GPU needed to close it.

## 4. Next runs (proposal; not launched)

**G1, decisive diagnostic (5 A100 jobs, ≤2.5 h limit, ~1 h each).**
`lab/geometry/coord_scan.py` (planner kind `cscan`) at the plateau designs of cases
1/3/5/9 (`w5-c{0,2,4,8}-N`) and the case-6 good basin (`w6-c5-N`, control):

- one-coordinate global moves no local method can make: every present mirror tuning
  over its full range at 2° plus fine refinement (resonance acquisition), each
  reflectivity on a log-transmission grid including open/closed, lengths, masses and
  laser powers on log grids;
- squeezer routing oracle: each squeezer at 10 dB jointly with one mirror set to
  open/half/closed and a 12-angle scan (tests idea 4's premise: does one routing change
  let squeezed light help once the angle is optimised?).

Decision rule: a single move worth ≤−0.05 on a plateau design → build that operator
(resonance scan or route+angle) into N and screen at 60 min on cases 1/3/5/9 against
published winner/rank-2 checkpoints (G2). All gains above −0.02 → the plateau is a
multi-coordinate basin; one-move geometry is closed, and the remaining lever is start
selection (which basin the first 15 minutes enter), not refinement.

**Task 0 stays first in parallel**: a clean, regular `submission.py` for N366
(no GPU science; one short equivalence run). Upload still needs explicit approval.
