# How the deep 3×3 UIFO designs reach their sensitivity, and what transfers between bands (2026-10-20)

**Correction (2026-12-11).** The light-mirror and squeezer ablations describe the dissected family. The inferred donor is a nearest neighbour, and the passive floor applies to the specified coherent-input model. Later stock rescoring found a coupled squeezing adjustment on c9 worth 0.098. [DX1 correction](2026-12-01-dx1-result.md)

Scope: physics *inside differometor's model* (dfbench `UIFOProblem`, 1064 nm, quantum + 4e-9·P amplitude +
1e-8·f·P frequency noise, power caps 3.5 MW hard side / 2 kW soft side incl. every circulator port). The
separate Finesse 3 cross-check (commit 74cc006) reports that all 19 designs it checked reproduce; this note does
not depend on it (I did not check whether it covers the rigid-mass split or stability). No cluster was touched.

## Data and method

- **Designs (138, all re-evaluated; probe loss = stored loss to ≤1e-10 for every one):**
  - broadband: best R3 design on each of the 10 T1 topologies + the 10 deepest factory (fac1) designs on other topologies;
  - band (`galvani-20261020.jsonl`): arm A (`t1A`, donors) 30, B (`t1B`, no donors, 2 h) 30, B8 (no donors, 8 h) 21,
    C (`t1C`, shuffled donors) 30 on 29_166 / supernova / post_merger × 10 topologies, plus 7 `t2A` narrow_post_merger.
- **Probes per design** (`lab/mechanism/core.py`; exact evaluations of modified designs, differometor-fast solves):
  - noise budget per frequency, split into quantum / laser amplitude / laser frequency;
  - carrier power at every port; stored energy E = Σ L·(P→+P←)/2 over spaces;
  - ablations: each mirror/beamsplitter made transparent (R = 1e-12), each mass made rigid (1e9 kg), each
    laser/squeezer off, and all / light (< 1 kg) / heavy masses rigid together. "Active" = loss rises > 0.05.
    Ablation losses are sensitivity losses; the penalty and feasibility are recorded separately.
  - with all masses rigid: the change in detected signal and in quantum noise, which splits the optomechanical
    effect into signal gain and noise gain.
- **Passive coherent floor** (`bound.py`): Mizuno's bound ∫df/S_h ≤ ω0E/(2ħc), optimally allocated on each band's
  grid. Reproduces the Oct 12 note (+0.27 / +0.18 / +0.12 for 2 / 3 / 4 arms of 3.5 MW × 4 km on broadband).
  "Gap" = loss − floor; a negative gap means gain that passive optics with coherent light cannot give.
- **Transfer** (`run.py` extras, `metrics.py`, `donors.py`):
  - each band design vs the broadband design of the same topology: class-wise parameter changes, overlap of
    active and hot (> 0.1 MW) sets, cross-grid evaluation, single-class swaps;
  - each band endpoint vs its nearest transplanted library entry (the inferred seed; own orbit excluded as in S2fTX).
- **Case studies** (`case.py`, 9 designs): power-vs-tuning scans of the light mirrors (detuning in linewidths
  from a Lorentzian fit), light/heavy mass scaling, laser power scaling.
- Raw outputs: `.journal/day-review-20261011/fused2/data/mechanism-20261020/` (per-design JSON + npz,
  `metrics.json`, `donors.json`, `cases.jsonl`, logs). Figures: `docs/research/mechanism-20261020/`.

## Results

### 1. Noise budget and power map (established)

- **Quantum noise is the only noise that matters.**
  - Its band-averaged share of the noise power is ≥ 0.75 in every design and 0.98–0.999 as a median per arm. Laser amplitude and frequency noise sit 1.5–3 decades below (`spectra.png`).
- **Injected squeezing is irrelevant in every deep design.**
  - Switching every squeezer off changes the loss by ≤ 1e-3 (R3, fac1, t1A, t2A: 0/77 designs).
  - In controls it sometimes matters (> 0.05 in 7/30 B, 1/21 B8, 2/30 C, up to 0.49): shallow designs use the
    textbook squeezing route, deep designs drop it.
- **Deep designs sit on the power caps** (median per design):
  - 6 components above 1 MW, 4 of them within 3 % of the 3.5 MW hard cap;
  - the hottest circulator port at 2.0 kW, i.e. the soft cap, which also binds every circulator port;
  - arm couplers with 1−R ≈ 2e-3, the value the 2 kW rule forces. All 4 km arms run at the 4000 m length bound.
- **Controls sit on the same caps.** B / B8 / C also have 4 cap-limited components. Their stored energy is only
  moderately lower: median 28 / 28 / 32 MW·km vs 34–39 MW·km for deep designs (`floor.png` left).

### 2. Every design beats the passive coherent floor; depth is the size of that excess (established)

| arm | n | loss (median) | stored energy MW·km | coherent floor | gap = loss − floor | Δ rigid, all masses |
|---|---|---|---|---|---|---|
| broadband R3 | 10 | −0.60 | 36.8 | +0.21 | −0.84 | +2.83 |
| broadband fac1 | 10 | −0.66 | 38.7 | +0.20 | −0.88 | +2.63 |
| band A (donors) | 30 | −0.92 | 33.6 | +0.09 | −1.05 | +3.48 |
| narrow p-m (t2A) | 7 | −1.06 | 29.3 | −0.26 | −0.81 | +4.21 |
| band B (no donors, 2 h) | 30 | −0.06 | 28.0 | +0.17 | −0.35 | +0.95 |
| band B8 (no donors, 8 h) | 21 | −0.17 | 28.0 | +0.17 | −0.40 | +1.13 |
| band C (shuffled) | 30 | −0.31 | 32.5 | +0.13 | −0.53 | +2.16 |

**Paired on the same topology and band, A beats every control on every pair.** Median Δloss is −0.80 vs B
(30/30), −0.64 vs B8 (21/21) and −0.57 vs C (30/30). Of that, **−0.72 / −0.60 / −0.50 is the gap**: A designs store
only 5–8 MW·km more than controls, which is worth ≈ 0.05–0.1 in the floor. The depth comes from beyond-passive gain,
not from more light (`floor.png` right).

### 3. The gain is optomechanical, and in deep designs it is mainly signal amplification (established split)

- **Rigid masses destroy deep designs.** Making all masses rigid costs +2.6…+4.2 in deep designs and +0.9…+2.2 in
  controls.
- **The rigid comparison splits the effect** (log10 free/rigid, band-averaged median; `spectra.png` lower row):
  - deep: signal **10^2.9–10^5.1**, quantum noise 10^0.27–10^0.90;
  - B / B8: signal 10^0.4–10^0.8, noise ≈ 10^0;
  - C: signal 10^2.3, noise 10^0.13;
  - shallow designs often lower the noise instead (C c1 29_166: noise down 10^-0.8 near 90 Hz, signal ×5).
- **Signal enters optically.** differometor injects the strain on every space in proportion to its length
  (`space_modulation`), so it enters in the 4 km arms. That rigid masses remove 10³–10⁵ of the *detected* signal
  means the radiation-pressure response of the mirrors amplifies the strain sidebands before readout.
- **Which masses do the work depends on frequency**, as the 1/(mΩ²) susceptibility predicts
  (median Δ for deep designs; `cases.png` left):

| band | light masses (10 g) rigid | heavy masses (200 kg) rigid |
|---|---|---|
| 29–166 Hz | +2.14 | +2.21 |
| supernova | +3.76 | +1.34 |
| broadband | +2.72 | +1.04 |
| post-merger | +4.16 | +0.19 |
| narrow post-merger | +4.21 | +0.00 |

### 4. Recurring active subgraph (motif; established as counts)

- **Size of the active subgraph:** 23–33 components are active per design (median), i.e. a grid-wide coupled
  network, as found by hand pruning on Oct 12.
- **Three role motifs**, scored per design (`motif_features.png`):
  1. **series-circulator pair:** two ≥ 1 MW km arms attached to the same circulator cell;
  2. **light-mirror cavity:** 10 g mirrors at > 10 kW whose rigidification costs > 0.5;
  3. **heavy back-action:** rigid 200 kg mirrors cost > 0.5.

| arm | (1) series pair | (2) light cavity | (3) heavy back-action | all three |
|---|---|---|---|---|
| R3 / fac1 | 0.90 / 1.00 | 1.00 / 1.00 | 1.00 / 1.00 | 0.90 / 1.00 |
| band A | 0.90 | 0.73 | 0.67 | 0.40 |
| narrow p-m t2A | 1.00 | 1.00 | 0.00 | 0.00 |
| B / B8 / C | 0.37 / 0.33 / 0.53 | 0.23 / 0.43 / 0.67 | 0.27 / 0.57 / 0.47 | 0.00 / 0.10 / 0.13 |

- **Every deep design is a series-circulator pair plus mechanics suited to its band.** Broadband needs both light and
  heavy mechanics. High bands drop the heavy back-action and low bands lean on it.
- **The light cavity in detail** (9 case studies, `cases.jsonl`):
  - two 10 g mirrors 0.1–60 m apart at 0.03–3.5 MW, one often a wall (1−R ≈ 1e-12) and the other a coupler
    (1−R 6e-5…3e-2), coupled into a circulator cell;
  - carrier detuning 0.3–0.9 linewidths in 6/8 designs; 0.00 / 0.05–0.18 in t1A-supernova-c6 / t1A-post_merger-c7.
- **The operating point is fine-tuned** (`cases.png`):
  - halving the light masses hurts as much as doubling them (+0.3…+2.0 either way), so the mass is a resonance
    condition, not "lighter is better";
  - lowering all laser powers by 1 % costs +0.07…+0.40.
  - This fits a power-matched optomechanical resonance and the 1e-3…1e-9 phase tolerances measured earlier.

### 5. Band transfer: what moves, what stays (established, with one inference)

- **The same-topology broadband design is a different design, but nearly as good on the band.**
  - Band design vs broadband design on one topology (A arm, `transfer.png` left): hot-set overlap 0.24, active-set
    overlap 0.53. 85 % of reflectivities differ by > 0.1 decade and 36 % of tunings by > 0.01°.
  - Swapping any single parameter class between the two costs +1.8…+7.0 (median per class and band), so parameters
    are co-adapted within a design.
  - Yet **the broadband design evaluated as is on the band grid is only +0.16 / +0.16 / +0.23 worse** than the
    band design (29_166 / supernova / post_merger medians; range −0.07…+0.48). Band designs evaluated broadband
    are poor: median +1.18, vs −0.61 for R3.
  - So deep broadband designs are near-universal, and band specialisation buys the last 0.1–0.3 at the cost of
    out-of-band sensitivity.
- **A band endpoint stays close to one donor** (inferred seed: nearest transplanted library entry in the optimizer's
  logit coordinates; `donors.json`):
  - RMS distance 6.2 vs a median 15.1 to the other entries;
  - its wall/open reflectivity pattern agrees with that donor 84 %, vs 54 % for random entries and 63 % for the
    same-topology broadband design;
  - from that donor, lengths and masses do not move (median 0.000 decades); 65 % of tunings stay within 0.01°
    (median shift 3e-4°); reflectivity *values* move by a median 2.2 decades and laser powers by ≈ 60 W.
- **Answer to "is band adaptation mainly retuning?"** Partly. Relative to its donor, a band design keeps the
  discrete skeleton: wall/open pattern, km-arm placement, light-mass positions, lengths and masses. It re-finds
  the continuous operating point: coupler reflectivities, a third of the tunings, laser powers. It is not a
  retune of the same-topology broadband design.
- **Shuffled donors (C) also stay near their seeds** (pattern agreement 80 % vs 52 % random). What C lacks is a
  seed whose pattern already places the motifs, not optimizer freedom.

### 6. What the controls lack (established)

- **The circulator-pair motif:** present in 33–53 % of controls vs 90–100 % of deep designs, and in no B design
  together with both mechanics.
- **The large signal gain:** median 10^0.4–10^2.3 vs 10^2.9–10^5.1.
- **The excess over the passive floor:** −0.35…−0.53 vs −0.81…−1.05.
- **Not stored light:** controls reach the same caps. More compute does not find the motif either: B8 (4× the
  compute) improves B only to −0.17 and adds no circulator pairs (0.33).

## What is established vs conjecture

**Established within the model** (measured on all 138 designs unless stated):
- quantum noise is everything; injected squeezing is irrelevant in deep designs;
- the hard and soft caps bind on arms and circulators in deep designs and controls alike;
- every design beats the passive coherent floor, and depth tracks that excess, not stored energy;
- removing the mechanics removes 10³–10⁵ of the detected signal;
- light vs heavy mechanics divide the band by frequency;
- the three motifs and their shares;
- band endpoints keep their donor's discrete skeleton;
- the same-topology broadband design scores within 0.1–0.3 of the band design.

**Conjecture / interpretation:**
- **(C1)** The mechanism is carrier-pumped optomechanical (ponderomotive) amplification: the strain sidebands
  from the series arms drive a detuned high-power light-mirror cavity through a circulator, and its radiation-
  pressure response amplifies them ahead of the readout's vacuum noise. Because that element is active (the carrier
  pumps it), it can beat the passive Mizuno bound. The Oct 12 note called this "internal ponderomotive squeezing";
  the signal/noise split says the dominant effect is amplification, with noise reduction secondary (shallow designs
  show the opposite). A port-resolved vacuum decomposition would separate the two. Not done.
- **(C2)** The detuning of 0.3–0.9 γ, near 1/√3, is where a detuned cavity's optical spring per unit power peaks.
  Suggestive only (n = 8, one design at 0).
- **(C3) Physical realizability is open.** No dynamical-stability check exists in differometor. My argument-
  principle count of det M(f) (`lab/mechanism/stability.py`) passes a Cauchy–Riemann test, but it did not validate:
  the passive reference (all masses 1e30 kg) shows zeros on both half-planes, and the design's counts change under
  refinement (2 → 10 at the same contour). **Stability of these operating points is unknown.** The fine tuning
  (1 % laser power = +0.1…+0.4) is consistent with operation near an optomechanical resonance and possibly an
  instability. This is the main caveat on any claim of physical sensitivity.
- **(C4)** Donor transfer works because the hard part is discrete: which mirrors are walls or couplers, where the
  circulator-fed arms and light mirrors sit. Continuous refinement re-finds the resonance condition cheaply once
  that skeleton is in place. This explains why shuffled donors (same marginals, broken skeleton) recover under half
  the gain.

## The three most important physics insights

1. **Depth is beyond-passive optomechanical gain, not stored light.** All designs fill the same 3.5 MW / 2 kW caps.
   The deep ones exceed the passive coherent (Mizuno) floor by 0.8–1.05 in log10 ASD (16–21 dB in PSD) vs
   0.35–0.53 for controls. Removing the mechanics removes 10³–10⁵ of the detected signal.
2. **One skeleton, re-tuned per band.** A series-circulator arm pair plus a detuned 10 g mirror cavity recurs in
   90–100 % of deep designs. The 200 kg arm mirrors' back-action is used only below ≈ 200 Hz, as the 1/(mΩ²)
   susceptibility predicts.
3. **What transfers is the discrete skeleton.** Band endpoints keep 84 % of their donor's wall/open pattern and
   all of its lengths and masses, and re-find coupler reflectivities, a third of the tunings and laser powers.
   Deep broadband designs are already within 0.1–0.3 of the band optimum. The open physical question is stability
   (C3).

## Follow-ups

- Optomechanical stability with a validated method: a state-space or time-domain model of the linear system, or a
  root finder seeded from |det| minima, checked on a cavity with a known optical spring first.
- Port-resolved quantum-noise decomposition (vacuum at each open port), to separate amplification from squeezing (C1).
- Finesse cross-check of one deep design and its rigid-mass variant (signal and noise split).

Code: `lab/mechanism/{core,run,bound,metrics,donors,case,figures,stability}.py`; tests `lab/tests/test_mechanism.py`.
