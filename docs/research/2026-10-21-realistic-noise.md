# How much depth survives a realistic noise budget? (2026-10-21)

Scope: post-competition physics check, not blocking for the dataset paper. Inside differometor's 1064 nm model,
with pygwinc's Voyager budget as the classical-noise source. No cluster was touched. Code `lab/realistic_noise/`,
raw `.journal/day-review-20261011/fused2/data/realistic-noise-20261021/` (per-design npz/json, `summary.json`,
`sweep.json`, `retuned/`), figures `docs/research/realistic-noise-20261021/`.

## Headline

- **As submitted, no design survives realistic optical loss.**
  - At 30 ppm per surface, η = 0.9 and 10 % squeezer injection loss, all 29 designs fall from −0.35…−0.99 to
    **+1.0…+3.0** against Voyager under the same assumptions.
  - Even 10 ppm (pygwinc's Voyager value) gives +0.3…+1.5.
  - Thermal, seismic and Newtonian noise add almost nothing on top: quantum noise is a median 99.7 % of the noise
    power in scenario c.
- **The cause is fine-tuning to the 5 ppm loss, not a fundamental loss limit.**
  - The loss sweep is a knife edge at exactly 5 ppm: 6 ppm already costs +1.0…+1.2 dex. *Lower* loss is just
    as bad: 0 ppm gives +0.8…+1.2.
  - Re-tuning all parameters by local gradient descent at the new loss (power caps kept, 1500 Adam steps)
    recovers most of the depth on 8/8 designs tested.
- **Re-tuned designs beat Voyager under the full realistic budget (c) on 8/8 designs, in every band tested.**

  | | 30 ppm + η 0.9 + 10 % inj. + thermal/seismic/Newtonian (c) |
  |---|---|
  | re-tuned designs vs Voyager under the same assumptions | **−0.54…−0.71** (original competition loss −0.58…−0.99) |
  | same designs vs the idealised competition Voyager | −0.10…−0.37 |

  - Voyager is not re-tuned for 30 ppm, so the real margin lies between these two bounds.
  - Broadband designs keep −0.54…−0.69. 29_166 keeps −0.68, supernova −0.71, post_merger −0.65.
- **Which assumption removes the most depth:**
  1. **Optical loss.** Before re-tuning it removes everything (+2.0…+3.0 at 30 ppm). After re-tuning it costs
     0.1–0.35 dex relative to the same-loss Voyager.
  2. **Classical noise.** Coating Brownian noise of the 200 kg test masses then dominates the classical part:
     26–65 % of the noise power after re-tuning, costing 0.07–0.25 dex (b → c).
  3. **η and injection loss.** These help the designs relatively (−0.1 each), because Voyager relies on 10 dB
     squeezing and the deep designs do not use injected squeezing.
- **4–8 Hz (`4_8`) designs could not be evaluated.** They exist only on the cluster. Real Voyager is
  seismic/Newtonian-limited there, 2.4 decades above its own quantum noise (pygwinc), so a quantum-noise depth
  of −1.36 cannot show up. At best it ties Voyager on the same seismic wall.

## Results

### 1. Original designs (29: 10 deepest broadband topologies, 10 robust-margin rob0.9, 3 each of 29_166 / supernova / post_merger)

Losses are medians [min, max] vs Voyager under the same assumptions (`summary.json`, `scenario-waterfall.png`):

| group | competition (a) | + classical only, 5 ppm | 10 ppm | 30 ppm | 30 ppm + η + inj. (b) | (b) + classical (c) |
|---|---|---|---|---|---|---|
| deep broadband (10) | −0.69 [−0.82, −0.68] | −0.41 [−0.46, −0.36] | +1.05 | +2.04 | +1.95 | +1.94 [+1.46, +2.51] |
| robust rob0.9 (10) | −0.50 [−0.73, −0.35] | −0.31 [−0.42, −0.21] | +0.89 | +1.54 | +1.44 | +1.44 [+1.02, +3.03] |
| 29_166 (3) | −0.84 | −0.27 | +1.32 | +1.41 | +1.48 | +1.47 |
| supernova (3) | −0.97 | −0.51 | +1.18 | +2.43 | +2.23 | +2.23 |
| post_merger (3) | −0.98 | −0.74 | +0.35 | +1.52 | +1.31 | +1.31 |

Classical noise alone, at the competition's 5 ppm, keeps every design ahead of Voyager.

- It costs +0.19…+0.57 dex, most at low frequency (29_166 loses 0.57) and least at high frequency
  (post_merger 0.24).
- The cost comes from coating and suspension thermal noise of the 10 g mirrors: with w ∝ m^{1/3} they are 27× and
  141× noisier than a Voyager test mass.
- **Beam geometry:** 25/29 designs have at least one optic whose mass cannot hold the smallest beam its adjacent
  space allows. These are typically 10 g mirrors on 4 km spaces, which need w ≥ 3.7 cm but can hold 2.6 mm. The
  plane-wave model does not see this; a real design would need heavier optics there or shorter spaces.

The Voyager reference itself changes with the assumptions (`ref_vs_comp` in `summary.json`):

- 30 ppm: +0.43, mostly lost power-recycling gain and squeezing through the readout optics;
- η 0.9: +0.13; injection loss: +0.12;
- classical: +0.03 (+0.07 on 29_166).

### 2. Loss sweep: a knife edge at 5 ppm (`sweep.json`, `loss-sweep.png`)

| loss per surface (ppm) | 0 | 2.5 | **5** | 6 | 7 | 8 | 10 | 15 | 30 | 100 |
|---|---|---|---|---|---|---|---|---|---|---|
| ftl-c2 (deepest broadband) | +1.20 | +0.80 | **−0.82** | +0.38 | +0.66 | +0.84 | +1.06 | +1.45 | +2.26 | +2.84 |
| rob0.9-c2 | +0.80 | +0.60 | **−0.73** | +0.30 | +0.61 | +0.80 | +1.06 | +1.45 | +2.05 | +2.91 |
| t1A-post_merger-c7 | +0.76 | +0.42 | **−0.99** | −0.03 | +0.26 | +0.42 | +0.63 | +0.89 | +1.24 | +2.01 |

- A 1 ppm change costs about 1 dex, in either direction.
- With all masses rigid the same designs sit at +1.3…+4.0 at every loss. The optomechanical gain (mechanism
  note) exists only at the tuned operating point.
- The optimiser has tuned the near-unity reflectivities (1 − R ≈ 1e-12) and detunings against the exact 5 ppm
  loss. This matches the mechanism note's amplification near a critical operating point.

### 3. Re-tuning at the realistic loss (`retune.py`, `retuned/`, `retune.png`)

Method:

- Local Adam on all parameters (sigmoid-unbounded, lr 0.02, 1500 steps), dfbench objective + power penalty,
  with every mirror/beamsplitter loss set to 10 or 30 ppm.
- Control: 400 steps at 5 ppm never beat the stored design (−0.815 → −0.815, −0.991 → −0.991), so this
  optimiser finds no new depth at the original loss.

| design | competition (a) | original (c) | re-tuned 30 ppm, (b) | re-tuned 30 ppm, (c) | re-tuned 30 ppm vs idealised Voyager | re-tuned 10 ppm, Voyager-like optics + classical | 30 ppm-tuned design at 10 ppm |
|---|---|---|---|---|---|---|---|
| fac1-82486105 | −0.72 | +1.54 | −0.81 | **−0.69** | −0.27 | −0.58 | +0.46 |
| fac2-1464544333 | −0.72 | +1.46 | −0.61 | **−0.54** | −0.10 | −0.53 | +1.38 |
| ftl-c2-2026101701 | −0.82 | +2.17 | −0.70 | **−0.61** | −0.17 | −0.59 | +0.72 |
| rob0.9-c2-2026101701 | −0.73 | +1.96 | −0.75 | **−0.65** | −0.22 | −0.57 | +0.71 |
| rob0.9-c4-2026101701 | −0.58 | +3.03 | −0.72 | **−0.62** | −0.18 | −0.49 | +0.92 |
| t1A-29_166-c8 | −0.85 | +1.47 | −0.87 | **−0.68** | −0.28 | −0.43 | +1.15 |
| t1A-post_merger-c7 | −0.99 | +1.04 | −0.90 | **−0.65** | −0.37 | −0.77 | +0.67 |
| t1A-supernova-c6 | −0.99 | +2.26 | −0.85 | **−0.71** | −0.31 | −0.68 | +0.79 |

- Re-tuned at 30 ppm and scored under (c), every frequency bin stays below Voyager (broadband bins −0.38…−0.76).
  The noise budget is then quantum 31–68 %, coating Brownian of the 200 kg test masses 26–65 %, laser 0–17 %
  (`spectra-ftl-c2-2026101701@retuned30ppm.png`).
- Re-tuned at 10 ppm and scored with Voyager-like optics (10 ppm, η 0.95, 5 % injection loss) + classical:
  −0.43…−0.77.
- The knife edge survives re-tuning: a design re-tuned for 30 ppm scores +0.46…+1.38 at 10 ppm. A real
  instrument would have to know its loss to ~1 ppm or carry an online re-tuning of reflectivities/detunings. That
  is a control problem the competition model does not pose.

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

**Modelling limits:**

- **Circulators stay lossless.** The deep class routes MW-level arm power through directional beamsplitters.
  Real Faraday circulators lose ~1–3 % and absorb at MW power. This is probably the most severe omission, and
  differometor has no loss parameter for them.
- **Voyager is not re-tuned** at 30 ppm. That inflates the re-tuned margin; the idealised-reference column is the
  conservative bound.
- **Local re-tune only:** 8 designs, one optimiser setting, quantum + laser objective. Thermal noise was not in the
  objective, so a budget-aware re-tune could do better. The re-tuned designs are not verified in Finesse.
- **Stability not checked.** The optomechanical gain sits near a critical point; the dynamical-stability analysis
  is a separate session.
- **Classical budget simplifications:**
  - pygwinc's Voyager at 2 µm and 123 K is scaled to all optics. Coatings for 1064 nm would be ~0.73× in
    amplitude.
  - Seismic and Newtonian noise are treated as incoherent between optics, which is pessimistic for optics on one
    platform. They are irrelevant above 20 Hz here.
  - Residual gas, ITM thermo-refractive noise, scattered light and control noise are omitted.
- **Approximations in the physics model:**
  - Squeezer injection loss is modelled as pure squeezing, which underestimates anti-squeezing and favours
    Voyager.
  - The mirror displacement response uses the distributed space modulation (≤ 0.4 rad phase error at 5 kHz on
    4 km).
  - Beam size and clipping are outside the plane-wave model; 25/29 designs fail the beam-size check.

**Coverage gaps:**

- `4_8` and the other dense-only bands were not evaluated (designs not pulled locally).

## Lessons for the research guide

- Depth claims made in the competition model are claims at exactly 5 ppm. Report a loss-sweep or re-tuned
  number next to any physics claim about realistic detectors.
- The deep designs are a tuned family rather than a fixed point design: re-tuning at the actual loss restores
  most of the advantage. Optimising directly at realistic loss, with thermal noise and circulator loss in the
  objective, is the natural follow-up.
