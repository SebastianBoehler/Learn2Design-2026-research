# Design-space geometry: local structure of N's endpoints and the next runs

October 7, 2026, 15:15 Berlin. Continues
[the geometry handoff](2026-10-07-handoff-geometry.md); also weighs the external
read-only review of the same day (Grok, uploaded by the user), which ranks the same
geometry bets (HVP/Newton, linewidth coordinates, hard-power boundary, inner squeeze
angle, resonance lock) and asks to judge them against published Round 3 values.

All measurements are local CPU research runs on the public problem function at the
retained 4-hour A100 N designs (`best_bounded`, `run_data/r3diag-20261006/raw/`).
No cloud resource was used. Raw: `run_data/geometry-20261007/hessian/*.json|npz`.

## 1. At N's endpoints the tested local moves buy little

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

Wording (external review, October 7): these are not local minima in every local
sense; they are states with 2–8 negative-curvature directions where the tested local
moves gain at most 0.005. Finite one-coordinate grids (§4) do not exclude narrow
unsampled resonances or coupled multi-coordinate moves.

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

## 4. G1: one-move global scans (8 A100 jobs, 2947029–36, all complete)

`lab/geometry/coord_scan.py` at the retained 4-hour N designs of cases 1–7 and 9:
every present mirror tuning over its full range (2° grid plus fine refinement), each
reflectivity on a log-transmission grid including open/closed, lengths, masses and
laser powers; and a squeezer-routing oracle (each squeezer at 10 dB × one mirror
open/half/closed × 12 angles). Raw: `run_data/geometry-20261007/raw/r3diag-g1-20261007/`.

| Case | Loss | Best single move | Squeezer alone | Squeezer + one routing change |
|---:|---:|---:|---:|---:|
| 1 | 0.297 | −0.0013 (tuning) | 0.0000 | −0.0002 |
| 2 | 0.413 | −0.0005 (tuning) | 0.0000 | −0.0002 |
| 3 | 0.375 | −0.0001 (power) | 0.0000 | −0.0000 |
| 4 | 0.185 | −0.0005 (length) | 0.0000 | −0.0000 |
| 5 | 0.402 | −0.0003 (reflectivity) | 0.0000 | −0.0000 |
| 6 | −0.305 | −0.0004 (tuning) | 0.0000 | −0.0001 |
| 7 | 0.274 | −0.0096 (tuning, saturated at 360°) | 0.0000 | −0.0031 |
| 9 | 0.407 | −0.0013 (length) | 0.0000 | −0.0001 |

Decision rule (≤ −0.05 opens G2-operator screens) fails everywhere: N's endpoints are
optimal against every single-coordinate global change, so resonance-scan and
squeezer-reroute operators are closed. The one coupled squeezer (case 7, `boundary02`)
worsens the loss by ≥ 0.047 at all 12 fixed angles: a frequency-independent squeeze
angle trades high-frequency gain for low-frequency radiation-pressure loss, so useful
squeezing needs a filter-cavity-like structure, not routing. Even the good case-6
design uses no squeezing.

## 5. G2: Grok bets 1–3 as 60-minute arms (16 A100 jobs, 2947047–62)

`lab/geometry/geo_arm.py`: N unchanged for 15 min, then on N's 8 best chains
`newton` (HVP Newton-CG trust region), `linewidth` (Hutchinson diagonal curvature
sets step radii), `pwall` (Adam projected onto the power limit) or `adam` (control).
Raw: `run_data/geometry-20261007/raw/r3diag-g2-20261007/`. Values: 60-min loss
(own phase-2 gain over its 15-min N state).

| Case | `adam` control | `newton` | `linewidth` | `pwall` | Winner@60 | N@60 (H100) |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.414 (−0.044) | 0.468 (−0.002) | 0.464 (−0.008) | 0.451 (−0.014) | −0.443 | 0.480 |
| 3 | 0.351 (−0.045) | 0.426 (−0.016) | 0.337 (−0.001) | 0.401 (0.000) | −0.187 | 0.423 |
| 5 | 0.415 (−0.029) | 0.455 (−0.001) | 0.411 (−0.002) | 0.489 (−0.004) | −0.189 | 0.447 |
| 9 | 0.462 (−0.082) | 0.545 (−0.000) | 0.545 (−0.000) | 0.544 (−0.002) | −0.550 | 0.517 |

- All three bets fail their kill rule: no arm beats the control on its own phase-2
  gain (control 0.03–0.08; geometry arms 0.000–0.016) and none reaches +0.2 at 60 min.
- Newton and linewidth accept only ~1–1.6 % of steps: the curvature model is valid
  only in tiny regions of this stiff landscape (eigenvalues to 1e13), so curvature-
  sized steps are timid. `pwall` pinned to the limit stalls (case 3: gain 0.000).
- The "shared" 15-min N phase is not reproducible across reruns of one seed (case 3:
  0.338–0.442), so 60-min differences below ~0.05 between arms are start noise;
  `linewidth`'s lower case-3/5 finals come from luckier starts, not the method.
- Scope (external review): `PhaseObjective` reports progress against the 900-second
  phase, so phase 1 is N's whole schedule compressed into 15 minutes (selection at
  ~450 s), not a native four-hour N prefix; and phase 2 starts from per-chain best
  positions without N's moments or clocks. G2 therefore compares second phases after
  a compressed-N prefix. It is unfavorable to the tested alternatives, not a
  same-state causal comparison and not a test of native four-hour continuation.

## 6. Restart portfolio (4 × 1 h N in a 4 h budget, w9, 2946626–29)

Versus same-A100 single 4-hour N (seed mean): case 1 0.348 vs 0.290, case 3 0.343
vs 0.365, case 5 0.409 vs 0.407, case 9 0.318 vs 0.401. Mean −0.011, 2/4 better; a
basin lottery without a mean shift. Closed.

## 7. What is left

Local, one-move global, curvature-scaled, power-boundary and restart variants of N
are all exhausted with retained raw. The gap is which basin the first ~15 minutes
enter (winner −0.08 at 15 min vs N +0.50). Remaining levers: the start generator
(what N screens and transplants) and multi-coordinate structural moves; useful
squeezing would need filter-cavity-like structures. N366 stays the fallback; Task 0
(clean `submission.py`) remains open.
