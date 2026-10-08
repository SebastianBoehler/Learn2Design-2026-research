# First principles: what a deep design is, and how to generate one

October 8, 2026, ~21:45 Berlin. Companion to the
[literature review](2026-10-08-literature.md); written after MAL's fresh-panel result.
Everything marked **measured** was checked today on the real simulator or retained raw;
the rest is reasoning to be tested. Ranked experiments are in §6.

## 1. What the score rewards (physics)

- Score = mean over 50 log-spaced 20 Hz–5 kHz of log10(S/S_Voyager). Half the points lie
  above ~300 Hz, where a Voyager-class detector is shot-noise limited. A design that is
  10× better in amplitude above 200 Hz gains ≈ 0.5 even if it gains nothing below.
- Energetic quantum limit (Miao et al., PRL 119, 050801): the sensitivity integrated over
  frequency is bounded by the power fluctuation in the test-mass cavities, i.e. by stored
  optical energy, unless squeezing or the test-mass dynamics are used. The hard limit
  (3.5 MW reflected) is *per element*, transmitted power ≤ 2 kW and detector ≤ 10 mW.
  So the levers are: (a) more cavities near the limit, (b) long (4 km) arms, (c)
  bandwidth shaping by signal recycling (the Mizuno trade-off only moves sensitivity
  between frequencies), (d) ponderomotive effects with light masses, (e) squeezing.
- **Measured** on 329 retained endpoints: deep designs (loss < 0) have more elements
  > 1 MW (6 vs 4), more R > 0.999 mirrors, more laser power, and pin many HR mirrors at the
  0.01 kg mass floor. Making those masses heavy destroys a deep design (−0.43 → +1.3);
  making plateau masses light does **not** create depth (x8: +0.01…+0.07 vs control).
  Light masses are a *signature* of a deep basin, not a door into it.

## 2. What a deep design is (structure)

- **Measured:** each mirror tuning is exactly 180°-periodic (shift by 180° or 360° →
  identical loss). The bounds [−360°, 360°] therefore contain four copies of every basin,
  and N's sigmoid saturates at ±360° ≡ 0 (mod 180°). In one deep design 48 of 53 tunings
  sit at ±360°: the optimiser parks canonical phases at the bound, where the gradient
  vanishes ("resonance protection").
- **Measured:** about three quarters of all parameters of deep designs sit at canonical
  values (tuning ≈ 0/90° mod 180°: 78 %; R < 0.01 or > 0.99: 76 %; lengths at a bound:
  68 %; masses at a bound: 51 %) — but plateau designs are almost as discrete (66/76/62/53 %).
  Snapping only the remaining non-canonical tunings of a deep design to 0/90° turns
  −0.44 into +2…+8. Hence:

  **deep design = discrete skeleton (which mirrors are HR/transparent, which spaces are
  long, which cavities resonate) + a handful of operating-point phases tuned to a fraction
  of a linewidth (detunings, readout angle).**

  Plateau designs also have skeletons; they have the *wrong* skeleton or have not found
  the operating point. This matches every earlier observation: basins are decided in the
  first 15–30 minutes (skeleton choice), local refinement never crosses between basins,
  and stiff directions (1e10–1e13) are the operating-point phases.
- Engineering analogy: an analog circuit = topology + bias point; a microwave filter =
  coupling topology + resonator tunings; a real interferometer = optical layout + lock
  point. In all three, practitioners never optimise the bias/lock point and the topology
  jointly from random starts; they synthesise or copy a topology, then *acquire* the
  operating point with a dedicated procedure.

## 3. Why MAL works, read through this lens

- **Measured:** MAL (MA audition + library of our own deep endpoints transplanted by
  position key) −0.197 vs exact 449 over 12 fresh topologies (MA −0.073). A transplanted
  deep design carries its skeleton to the new topology because keys are grid positions;
  the audition's Adam bursts re-acquire the operating point where the skeleton still fits.
- This is *amortised* design (Amos 2023): the expensive search was done in earlier runs
  and is reused. Microwave engineers call the same pattern space mapping (Bandler et al.):
  a cheap model/known design supplies the starting point and only the alignment is
  optimised. Warm-started CMA-ES (Nomura et al., AAAI 2021) formalises transfer by task
  similarity — the analogue of choosing which library designs to audition.
- The winner (deep after 15 min with ~70× fewer evaluations) is consistent with strong
  amortisation (a library or a learned generator; cf. the neural surrogate of
  arXiv:2511.19364 on the same UIFO and limits).

## 4. Geometry of the parameter space (what the optimiser sees)

- Tunings: periodic (180°), stiff near resonance. N's bounded sigmoid gives four copies,
  vanishing gradients at ±360° and isotropic steps that are huge compared with a
  linewidth near resonance and tiny far from it. A periodic map z ↦ wrap(z) into one
  period keeps the objective continuous (it is periodic) and removes both the copies and
  the saturation. Caution: earlier "loose/unfreeze" variants that removed saturation did
  not help (+0.06), because saturation also *protects* found resonances. Use it only in
  the generator/re-lock stage, not in the main loop.
- Scale parameters (mass 0.01–200 kg, length 0.1–4000 m, power 0–200 W): physics depends
  on ratios (radiation-pressure response ∝ P/(mΩ²), cavity pole ∝ c(1−R)/L), so the
  natural metric is logarithmic. N's linear-sigmoid map makes 0.01 kg a logit of −27 from
  the clip; reachable only by saturation.
- Reflectivities: the physically meaningful coordinate is the finesse, F ≈ π/(1−R), or
  log(1−R); R = 0.999 vs 0.9999 is a factor 10 in linewidth and stored power but a tiny
  step in R.
- Grid symmetries: the 3×3 UIFO has the dihedral group D4 (8 maps) acting on positions,
  beamsplitter orientations and port sides; position-keyed transfer currently uses only the
  identity map.

## 5. Ideas from other fields, mapped to our grid

| Field | Mechanism | Our analogue |
|---|---|---|
| GW lock acquisition (Virgo "variable finesse", LIGO staged locking; arXiv:2608.19449) | acquire lock at low finesse away from the working point, then move adiabatically | finesse continuation: cap reflectivities in the optimiser's map during the first minutes, raise the cap on a schedule |
| Photonic topology optimisation (β-projection continuation, dynamic binarisation, arXiv:2107.09468, 2211.10416) | relax binary structure, sharpen gradually; schedule matters | skeleton = binary part; continuation on R and mass maps; adaptive schedule tied to objective progress |
| Microwave filters (coupling-matrix synthesis + space mapping) | synthesise topology analytically, optimise only alignment | library/template skeleton + operating-point re-lock |
| Expert iteration / AlphaZero-style distillation | search improves policy, policy seeds search | every MAL run adds deep endpoints to the library (flywheel) |
| Warm-started CMA-ES (Nomura 2021) | transfer by task similarity | rank library donors by predicted transfer, learned from audition logs |
| MAP-Elites | keep best per behaviour cell | admit audition winners per skeleton descriptor (#HR, #long arms, #cavities near limit) |
| Optical springs / white-light cavities (Buonanno–Chen 2001; arXiv:0805.3096) | detuned SR gives resonant gain; negative dispersion broadens it | operating-point phases of deep designs are likely detunings; broadband limits remain (Mizuno) |

## 6. Ranked experiments (decision-changing check first)

1. **Library flywheel (highest expected value, lowest risk).** Run MAL on many fresh random
   topologies, add every endpoint < 0.25 to the library, rebuild, repeat. Check: does MAL v2
   (58 entries, x9) beat MAL v1 on panel 4 and on panels 1–3? If yes, library size is the
   lever: spend most lanes harvesting. Also raise `mal_top` (now 48) once the library
   exceeds it — the initial-merit screen is a poor predictor.
2. **D4-augmented transfer.** Apply the 8 grid symmetries to each library design (positions,
   orientations, port sides) and audition the best-matching maps. Earlier offline closure of
   D4 donors ranked by *initial loss*, which barely predicts basins; retest with audition
   merit. Check offline first: for each library design and target, how many keys match
   under each map (coverage), then a small GPU audition test.
3. **Operating-point re-lock before audition.** For each transplanted candidate, find the
   k most sensitive tunings (gradient/curvature) and scan them on a fine periodic grid
   (linewidth scale, batched with vmap) before the Adam bursts. Check: fraction of library
   transplants whose burst merit improves; cost in evaluations.
4. **Finesse continuation in the first 20–30 minutes** (variable-finesse lock analogue).
   Cap R ≤ R_max(t) in the optimiser's map, raise to 1. Check on fresh panels against MAL;
   do not compress N's clock.
5. **Skeleton-diverse admission (MAP-Elites).** Admit audition winners per skeleton cell.
   Check: does it fix the strong-449 topology losses (where MA admitted one corpus basin)?
6. Deprioritised: light-mass mutants (closed), zoo templates (−0.137, closed), squeezing /
   filter cavities (ceiling ≤ 0.5, coupling rare), learned surrogate (needs 10⁶ samples).

## 7. Measurement hygiene for these tests

Fresh exact-449 controls on the same topology and optimizer seed; audition variants are
nearly seed-deterministic, so prefer more topologies over more seeds; never evaluate a
library design on its own topology (MAL skips it); rebuild the library only from runs whose
topologies are not in the next test panel, or test on a newly drawn panel.
