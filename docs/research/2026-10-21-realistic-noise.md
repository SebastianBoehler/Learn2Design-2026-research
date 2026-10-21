# How much depth survives a realistic noise budget? (2026-10-21)

RESULTS_PLACEHOLDER

## Method

**Question.** The competition objective (dfbench `UIFOProblem`, `sensitivity_qamplfreq_noise`) counts quantum
noise and laser amplitude/frequency noise, with 5 ppm loss per mirror/beamsplitter, ideal photodetection,
ideal (lossless) circulators and hard power caps. Real detectors are also limited by thermal, seismic and
Newtonian displacement noise and by larger optical losses. Every scenario below rescores the design **and**
the Voyager reference under the same assumptions; loss = mean log10(S / S_ref) on the design's own grid.

**Model** (`lab/realistic_noise/`, differometor 1064 nm model; no cluster):

- `model.py` rebuilds a design's three modulation setups with extra parameters: one signal amplitude per space
  (phase 0), the `loss` of every mirror and beamsplitter, every free mass and squeezer dB. One-hot amplitude
  rows give the complex detector response t_s(f) to a unit strain on each space; `signals.py` assembles
  differometor's carrier and signal matrices once per design and solves all one-hot right-hand sides at once
  (differometor's dense solve). Quantum noise and the vacuum (shot-noise) level come from two full simulations
  (design row; squeezers off + rigid masses).
- **Displacement coupling of a suspended optic:** g_M = c_M (Σ_A t_s/L_s − Σ_B t_s/L_s) over the spaces on its two
  sides (mirror left/right, beamsplitter left+top / right+bottom, c = cos 45° for beamsplitters). This includes
  the radiation-pressure dynamics: a force on a free mass and a surface displacement of equal free-mass
  amplitude give the same optical output. Approximation: strain is distributed over a space while a mirror moves
  at its end (phase error ≤ 2πfL/c, 0.4 rad for 4 km at 5 kHz). Zero-length source/readout couplings carry no
  response (fields reflected there leave the instrument).
- **Validation:** with competition settings the model reproduces dfbench's Voyager reference to 4e-11
  (relative) and the deepest broadband design's loss to 4e-8 (−0.815127). A 4 km test mass couples with
  g/T = 1/(2L), as expected from differometor's strain convention (horizontal +h, vertical −h; DARM = 2hL, so
  differometor strain = pygwinc strain / 2).

**Realistic optics (scenario b):** 30 ppm loss on every mirror and beamsplitter surface (vs 5 ppm; aLIGO-like
per-optic scatter+absorption; pygwinc's Voyager assumes 10 ppm), photodetector quantum efficiency 0.90
(pygwinc Voyager 0.95; applied as extra vacuum: q_eff² = q² + (1−η)/η·q_vac²), squeezer injection loss 10 %
(applied as pure squeezing with the squeezed-quadrature variance (1−L)e^{−2r}+L; anti-squeezing is
underestimated, which favours squeezed designs such as Voyager). Directional beamsplitters (circulators) stay
ideal: differometor has no loss parameter for them (see limitations).

**Classical displacement budget (scenario c = b + classical):** `budget.py`, scaled from pygwinc 0.6.2's Voyager
budget (`gwinc_export.py`, run in a separate venv; `data/voyager_gwinc.json`). Voyager parameters: 200 kg
silicon test masses at 123 K, 2 µm, aSi/SiO2-like coatings (φ_high 1e-5, φ_low 1e-4, Y 60/72 GPa), substrate
Y 155.8 GPa, beam radii 5.9 cm (ITM) / 8.4 cm (ETM), 10 ppm optics loss, η 0.95, 10 dB squeezing with 5 %
injection loss. Each pygwinc strain term h becomes the displacement of one average test mass, x = hL/2.
Every suspended optic (mirrors and non-directional beamsplitters with a free mass) of mass m gets:

| term | scaling with mass m (geometrically similar optic, beam w ∝ m^{1/3}) | reference |
|---|---|---|
| coating Brownian + thermo-optic | ASD ∝ 1/w ∝ m^{−1/3} | Harry et al. 2002; Levin 1998 |
| substrate Brownian (+ thermo-elastic, negligible at 123 K) | ASD ∝ w^{−1/2} ∝ m^{−1/6} | Liu & Thorne 2000 |
| suspension thermal | ASD ∝ m^{−1/2} (same pendulum frequencies and loss) | Saulson 1990 |
| seismic, Newtonian | mass independent, incoherent between optics | pygwinc Voyager |

The beam radius w(m) = w_V (m/200 kg)^{1/3} is the largest beam a scaled optic holds with Voyager's clipping
margin, the choice most favourable to light optics. A separate check flags optics whose mass cannot hold the
smallest beam their longest adjacent space allows (confocal w_min = √(λL/π) at 1064 nm).

## Limitations

LIMITATIONS_PLACEHOLDER
