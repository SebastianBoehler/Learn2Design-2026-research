# Do our deepest UIFO designs reproduce in Finesse 3? (2026-10-20)

Question: every depth claim (broadband −0.83 vs GraviTune −0.41, bands −0.85…−0.99) rests on
differometor 0.0.5's model. Do the designs keep their sensitivity, powers and competition loss in
Finesse 3 (the field-standard frequency-domain simulator), and where do the two codes differ?

Code: `lab/finesse_check/` (`reference.py` dumps differometor setups and curves, `translate.py`
builds the Finesse model, `compare.py` evaluates and compares, `orderings.py` / `refined.py` are the
round-off probes, `gravitune_ref.py` dumps GraviTune pruned graphs, `simple_setups.py` the
validation cases). Raw: `lab/finesse_check/out/` (`compare.jsonl`, `orderings.jsonl`,
`refined.jsonl`, `ref/*.json` = full setups + differometor curves, `curves/*.npz`,
`crosscheck.png`). Finesse 3.0.2 in a separate `.venv-finesse` (uv); test:
`.venv-finesse/bin/python -m pytest -o addopts="" lab/tests/test_finesse_check.py`. CPU only, no cluster.

## Bottom line

1. **All 19 designs reproduce in Finesse.** On a matrix ordering that solves cleanly, the competition
   loss from Finesse sensitivities (relative to Finesse's own Voyager) matches differometor's to
   ≤ 6.3e-5 on every design (≤ 1e-5 on 16 of 19; worst post_merger-1/-0, which were probed with
   only 2 orderings). The float64-refined differometor reference differs from plain differometor
   by ≤ 4.4e-7 where checked (table below). Carrier powers at every port of every
   mirror, beamsplitter and circulator match to ≤ 1e-10 relative. Hard (≤ 3.5 MW), soft (≤ 2 kW)
   and detector (≤ 10 mW) limits hold in Finesse for all 19. The depth is not a differometor artefact.
2. **The one modelling difference is the known one.** Finesse injects vacuum at open
   directional-beamsplitter (circulator) ports; differometor does not. None of our 19 designs
   (full 3×3 template) has an open circulator port, so they are unaffected. GraviTune's pruned
   designs do have them. Finesse scores them +0.6096 / +0.6636 / +0.7107 (idx 0/3/6), equal to our
   `vacfix` values (0.60957 / 0.66364 / 0.71068) to 2e-9. Stock differometor says −1.135 / −1.045 /
   −0.983. Finesse therefore independently confirms the pruning study: GraviTune's pruned depth is
   unphysical, and its defensible best is the full-grid −0.407.
3. **Deep designs are numerically fragile, and the solver can fail silently.** At these points the
   interferometer matrix is ill-conditioned (mirrors at R ≈ 1 − 1e-12, MW cavities). With
   Finesse's default element order, KLU returns a wrong answer on 2 of 19 designs: fac-0 −0.297
   (true −0.7220) and post_merger-2 +1.821 (true −0.9761). Several more move by 1e-3 … 1e-2. Over 6 random
   orderings per design, the values cluster on the refined reference, and every outlier is *worse*
   (higher loss, up to +1.80). differometor's dense LU happens to land on the refined value for all
   19. Its own two code paths (problem core vs re-simulated setups) also differ by up to 1.7e-3
   pointwise (fac-2). For a paper: quote losses from a refined or ordering-checked solve, and treat
   the fragility as a design property. A real build would need the same parameter precision.

![differometor vs Finesse](../../lab/finesse_check/out/crosscheck.png)

## Convention mapping (translate.py docstring has the full list)

| differometor 0.0.5 | Finesse 3.0.2 |
|---|---|
| mirror left/right | p1/p2 |
| beamsplitter and circulator left/top/right/bottom | p1/p2/p3/p4 (reflect p1↔p2, p3↔p4; transmit p1↔p3, p2↔p4) |
| circulator left→right→bottom→top→left | `DirectionalBeamsplitter` p1→p3→p4→p2→p1 |
| reflectivity ρ (normalised), loss l | R = (1−l)ρ, T = (1−l)(1−ρ), L = l |
| tuning [deg], r e^{+2iφcosα} on side 1, transmission i√T | `phi` [deg], identical convention |
| laser field √(2P), power \|E\|²/2 | `Laser(P, phase)`, power \|a\|² |
| squeezer db, angle (r = db/20log10e, e^{2i·angle}) | `Squeezer(db, angle)`, identical |
| free_mass(target, m) | `FreeMass(target.mech, m)` (beamsplitter radiation pressure with cos α in both) |
| space-modulation signal (amplitude, phase 0/180) | `SignalGenerator(space.h, …)`: same strain formula (Bond, Brown & Freise, T1300190) |
| laser amplitude signal, amplitude √P | `SignalGenerator(laser.amp, √P)` |
| laser frequency signal | `SignalGenerator(laser.frq, 1)` |
| detector at port out | `PowerDetectorDemod1(node, fsig)` (complex transfer) |
| qnoised | `QuantumNoiseDetector(node)` |
| qhd(detector1, detector2, 180°) with explicit bhbs + 10 mW LO | explicit Beamsplitter + Laser, plus `DiffQND`: Finesse's QND0 selection vector for the difference of two diode currents (no built-in Finesse detector does that) |
| vacuum at open mirror/BS ports, lasers, losses | same; **plus** open circulator ports |

differometor turns out to be a JAX re-implementation of Finesse's plane-wave formalism: same
strain sidebands, laser AM/FM factors (0.5, 0.5/f) and QND0 noise normalisation. The check is
therefore one of implementation (independent matrix assembly, sparse KLU vs dense LU, Finesse's own
noise injection), not of formalism.

## Validation before the deep designs

| case | what | Finesse vs differometor |
|---|---|---|
| Voyager (4 grids) | full reference incl. filter cavity, squeezer, BHD | sensitivity ≤ 3e-9, q-noise ≤ 6e-9, powers 1e-12; loss of Finesse Voyager vs differometor's ≤ 7e-11 |
| FP, detuned 0.002°, 40 kg masses | optical spring, DC readout | ≤ 2e-11; circulating power 2472.09376 W = textbook P·T1/\|1−r1r2e^{2iφ}\|² to 1e-15 |
| shot | 1 W on a diode | q = √(2hνP) to 3e-16 (signal is zero here, so the sensitivity is undefined) |
| Michelson + 10 dB squeezer via circulator, 0.5 kg masses on BS and ends | squeezing, BS radiation pressure | ≤ 2e-11 |
| same Michelson, squeezer removed (open circulator port feeding the IFO) | deliberate open port | quantum noise differs by up to 43%: the known vacuum gap, reproduced |

## Per-design results (raw: `out/compare.jsonl`, `out/orderings.jsonl`, `out/refined.jsonl`)

loss_d = differometor (= stored to ≤ 1e-4), loss_f = Finesse default ordering, loss_f′ = Finesse
reversed ordering; Δsens = max over the band of \|S_F/S_d − 1\|, default ordering, then reversed;
spread = the same between the two Finesse orderings; power = max relative port-power difference
(ports above 1e-6 of the maximum). The AM column gives the largest share of total noise from laser
amplitude noise. The am/fm noise terms agree to ≤ 1e-5 of the total wherever the solve is clean.

| design | topology | loss_d | loss_f | loss_f′ | Δsens | Δsens′ | spread | power | AM share |
|---|---|---|---|---|---|---|---|---|---|
| r3-0 | FDHBBHADF-SSSSSLLSLDLS | −0.8151 | −0.8151 | −0.8151 | 6e-4 | 5e-5 | 7e-4 | 9e-11 | 0.43 |
| r3-1 | same | −0.7625 | **−0.7471** | −0.7625 | 0.73 | 4e-4 | 0.42 | 5e-11 | 0.62 |
| r3-2 | same | −0.7214 | −0.7167 | −0.7216 | 0.48 | 0.03 | 0.35 | 4e-11 | 0.42 |
| r3-3 | AFAFHHDDH-SSSLLHLSSLSS | −0.7166 | −0.7165 | −0.7166 | 0.01 | 3e-5 | 0.01 | 5e-11 | 0.55 |
| r3-4 | FDHBBHADF-SSSSSLLSLDLS | −0.7122 | −0.7122 | −0.7120 | 8e-4 | 0.01 | 0.01 | 3e-11 | 0.58 |
| fac-0 | HHEEECEDD-SSLDSLLSLLLS | −0.7220 | **−0.2966** | −0.7221 | 700 | 0.01 | 1.0 | 4e-11 | 0.10 |
| fac-1 | FHHCFDCGH-LLSSSDSSSLSL | −0.7071 | −0.7057 | −0.7065 | 0.14 | 0.07 | 0.12 | 3e-11 | 0.24 |
| fac-2 | FECDHEFGE-LSHSLLSSLLLL | −0.6871 | −0.6872 | −0.6872 | 6e-4 | 5e-4 | 6e-4 | 1e-11 | 0.48 |
| fac-3 | EHGDCCGBB-LSLSLLSSSLLD | −0.6843 | −0.6839 | −0.6843 | 0.02 | 1.5e-3 | 0.02 | 1e-11 | 0.29 |
| fac-4 | BFEECDBEF-SSSHLLLLLLSS | −0.6643 | −0.6643 | −0.6643 | 2e-5 | 2e-4 | 2e-4 | 4e-11 | 0.91 |
| 29_166-0 | FAGEHCFAG-LLLDLLSSSLLL | −0.8476 | −0.8476 | −0.8476 | 2e-6 | 2e-6 | 2e-6 | 3e-11 | 0.11 |
| 29_166-1 | FDHBBHADF-SSSSSLLSLDLS | −0.8428 | −0.8428 | −0.8428 | 4e-5 | 4e-5 | 3e-6 | 9e-11 | 0.39 |
| 29_166-2 | AAGGDCBFG-LHSLSSLSLLLL | −0.8223 | −0.8223 | −0.8223 | 4e-4 | 3e-5 | 4e-4 | 2e-11 | 0.06 |
| supernova-0 | FGEGHAGDG-SDSSLLLSSSSL | −0.9894 | −0.9894 | −0.9895 | 2e-4 | 6e-4 | 6e-4 | 2e-12 | 0.28 |
| supernova-1 | FDHBBHADF-SSSSSLLSLDLS | −0.9710 | −0.9710 | −0.9710 | 4e-4 | 3e-4 | 4e-5 | 1e-12 | 0.20 |
| supernova-2 | FAGEHCFAG-LLLDLLSSSLLL | −0.9659 | −0.9659 | −0.9659 | 5e-5 | 5e-4 | 4e-4 | 5e-11 | 0.25 |
| post_merger-0 | AFAFHHDDH-SSSLLHLSSLSS | −0.9906 | −0.9906 | −0.9906 | 6e-3 | 4e-3 | 3e-3 | 2e-11 | 0.09 |
| post_merger-1 | AAGGDCBFG-LHSLSSLSLLLL | −0.9774 | −0.9773 | −0.9771 | 5e-3 | 0.02 | 0.01 | 2e-11 | 0.05 |
| post_merger-2 | FDHBBHADF-SSSSSLLSLDLS | −0.9761 | **+1.8207** | −0.9761 | 1e4 | 8e-5 | 1.0 | 5e-13 | 0.15 |

Selection: the 5 deepest rows of `designs_r3.jsonl` (four are runs of topology 650941223), the 5
deepest of `fac1.jsonl`, and the 3 deepest `t1A-<band>` results per T1 band in
`results/galvani-20261020.jsonl`. Homodyne ('H') readouts: r3-3, fac-2, fac-4, 29_166-2,
post_merger-0/1. Open circulator ports: none in any of the 19.

Ordering probe (6 random element orders, `out/orderings.jsonl`) against the refined reference
(float64 iterative refinement, 3 and 10 steps, `out/refined.jsonl`):

| design | refined | Finesse, 6 orderings |
|---|---|---|
| fac-0 | −0.7220191 | −0.72257, **−0.7220191**, −0.72219, +0.046, −0.021, −0.72202 |
| post_merger-2 | −0.9761351 | +1.773, **−0.9761351**, +1.755, −0.9761358, −0.97615, +1.800 |
| r3-1 | −0.7624888 | −0.76249, −0.76248, +0.078, −0.76159, −0.76249, −0.76250 |
| r3-2 | −0.7213764 | −0.71852, −0.72150, −0.72138, −0.72035, −0.72138, −0.72138 |
| fac-1 | −0.7070864 | −0.70710, −0.70653, −0.70708, −0.70654, −0.70707, −0.70693 |
| fac-3 | −0.6842715 | −0.68427, −0.68427, −0.68428, −0.67895, −0.68416, −0.68429 |
| r3-3 | −0.7166275 | −0.71663, −0.70623, −0.71663, −0.71662, −0.71664, −0.71662 |

Round-off only ever pushes the loss up. With a bad pivot sequence, error enters the noise
covariance (q-noise errors are 2-20× those of the transfer function). It never manufactures
depth, so the risk for our claims is under-reporting, not over-reporting.

## GraviTune pruned designs (open circulator ports)

| idx | open circulator ports | stock differometor | vacfix | Finesse (both orderings) |
|---|---|---|---|---|
| 0 | center31.bottom | −1.1354 | +0.60957 | +0.60957 |
| 3 | center31.left, center31.right | −1.0448 | +0.66364 | +0.66364 |
| 6 | center23.top/right/bottom, center31.bottom | −0.9825 | +0.71068 | +0.71068 |

Port powers agree to 2e-11, and the quantum noise is 100-125× higher in Finesse. The whole
difference is vacuum entering the open ports.

## Implications

- Paper claims of our depth (broadband −0.815, bands −0.85 … −0.99) are simulator-independent
  within the plane-wave, quantum + laser-AM/FM noise model the competition defines. What stays
  untested is everything both codes leave out: thermal/seismic noise, suspension resonances, HOMs,
  alignment, and the parameter precision the designs rely on.
- Report losses from a solve with an accuracy check (refinement, or agreement across orderings).
  A single sparse solve can silently produce a wrong value on 10% of deep designs.
- Any pruned or non-template UIFO must be scored with vacuum at open circulator ports
  (`tools/gravitune_vacuum.py`) or in Finesse.
