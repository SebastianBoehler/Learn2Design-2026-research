# N plateau vs case-6 basin — deep dive

**Correction (2026-12-11).** The 1.02 mid-band difference is measured on the selected Round 3 diagnostic endpoints. The proposed structural causes remain hypotheses. Official checkpoints bound scores and logged calls do not measure total work. Later S2fT reruns showed a throughput benefit for that method. [Claim ledger A4 and C4–C5](../../publications/preprint-202612/claim-ledger.md)

**Tip:** `402217f3` · **Repo:** `SebastianBoehler/Learn2Design-2026-research`  
**Deadline:** 15 Oct 2026 AoE · **Fallback:** N366 (unchanged)

## Verdict (candor)

**Bad for the current N rank path. Good as a diagnosis.**

- **Bad:** Typical N endpoints are not “0.05 of polish away” from top-3. Measured mid-band (190 Hz–5 kHz) sensitivity sits on a flat mediocre plateau (**mid190 ≈ +0.447**, n=11, loss>0.35). Case-6 digs to **mid190 ≈ −0.569** (overall loss **−0.3046**). Gap ≈ **1.02**. Official R3: N mean **+0.179** (rank 17/67); top-3 **−0.540 / −0.444 / −0.238**. You need ~**−0.25** mean for top-3 — about **0.4** below N. Local Adam / L-BFGS polish moves N by **0.001–0.005**. Staying inside N-variants cannot close that.
- **Good:** The gap is now *measured* and *mechanized* (hard-power wall, dead squeezer coupling, resonance protection via sigmoid saturation). That reframes the remaining ~8 days from “tune N” to “leave the shallow basin.” Case-6 proves *your stack can reach* a deep-ish design on at least one topology — the failure mode is search/geometry, not an absolute simulator ceiling of +0.45.

One-liner: **diagnosis A+, current competitive trajectory F unless you execute the geometry bets.**

---

## How it works

### Score object

Loss ≈ mean of `log10(S(f) / S_Voyager(f))` over 50 log-spaced frequencies **20–5000 Hz**, plus a power penalty. Lower = more sensitive than Voyager.

| Band | Hz | Plateau N mean | Case-6 |
|------|-----|----------------|--------|
| LF | 20–60 | +0.277 | +0.315 |
| mid-LF | 60–200 | +0.420 | −0.149 |
| mid-HF | 200–1000 | +0.478 | −0.591 |
| HF | 1000–5000 | +0.416 | −0.564 |
| **mid190** | **190–5000** | **+0.447** | **−0.569** |

*(MEASURED from `diagnostics.log10_ratio_by_frequency` in r3diag retention; plateau = 11 N arms with loss>0.35.)*

Claude’s “flat ~+0.45 across 190 Hz–5 kHz” vs “~−0.5 deep” is confirmed. Case-6 is slightly deeper than the verbal −0.5.

### Why squeeze cannot close ~1.0

A perfect **10 dB** squeezer shifts shot-noise-limited bands by at most  
`log10(√10) ≈ 0.5`.  
Measured gap mid190 ≈ **1.02**. Even a magical full-band 10 dB improvement leaves you ~0.5 short of case-6’s midband — and angle-oracle work showed many N/sqz designs **decouple** squeezers entirely (zero angle sensitivity), so you often buy *nothing*. Squeeze is a local tool inside a basin, not a portal to the deep one.

### Physical / competitive picture

1. **Hard-power wall:** N designs sit at **97–99.8%** of the 3.5 MW cavity-power limit. Feasible set is a curved boundary; bouncing off a soft penalty keeps you in the same shallow pocket.
2. **Resonance / tuning manifold:** Mirrors/BS live on circles; near resonance the meaningful step is cavity **linewidth** (~1e-3–1e-1°). N accidentally protects donor resonances via **sigmoid saturation** at ±360°. Triangle maps with ~36° steps destroyed them (+3.7). Wrong coordinates = wrong basin.
3. **Routing / squeezing:** Without an inner-optimized squeeze angle, coupling that would help has no gradient (or is punished by anti-squeezing). Structural routing never learns.
4. **Competitive timing:** Winner is already **~−0.08 at 15 min** while N is still **~+0.50**. Gap is early and structural, not late refinement. Rank-2 matches your call signature; winner uses ~70× *fewer* evals — so throughput is not the lever.

**SCHEMATIC** dual-basin landscape (see `learn2design-basin-3d.*`): shallow red well = N plateau; deep green well = good corpus / case-6-like designs. A saddle sits between them. Local gradients from N stay local.

**Not in retention:** good-corpus frequency curves at ~−0.5 midband (corpus best ~−0.40 is score-only). Best *other* measured curve in tree: sqzloose c5 mid190 ≈ **−0.311** (loss +0.122) — deeper than plateau N, still far from case-6’s midband.

---

## What to push next for rank 1 (ordered)

Aligned with `docs/research/2026-10-07-handoff-geometry.md`. Screen big ideas at **60 min** on retired cases 1/3/5/9 vs same-A100 N; confirm **4 h × ≥2 seeds**. Keep **N366** as upload fallback until a method clearly beats N’s mean *and* package validates.

| # | Bet | Why | Expected if it works | Kill criterion |
|---|-----|-----|----------------------|----------------|
| **0** | **Clean `submission.py`** (regular module, documented Objective only, `validate_submission.py`, short GPU parity) | Organizers hand-repaired R2+R3; H100 ZIP never verified | Risk reduction, not score | Skip only if already shipping tomorrow |
| **1** | **HVP / truncated Newton-CG** (batched ~8 chains from N screened starts; legal curvature via jvp-of-grad) | L-BFGS/Adam stuck (Δ0.001–0.005); full Hessian illegal-costly | Escape shallow local opt without illegal Fisher | No move vs N at 60 min on 1/3/5/9 |
| **2** | **Linewidth-aware tuning steps** (local d²L/dθ² → step radius) | Keep resonances without relying on sigmoid saturation | Reach deep basin without triangle-map death | Resonances destroyed or no mid190 gain |
| **3** | **Hard-power boundary geometry** (laser rescale to 1−ε; tangent / log-barrier) | Optima glued to 3.5 MW wall | Slide along feasible surface into better routing | Still stuck at wall with mid190~+0.45 |
| **4** | **Inner-optimized squeeze angle** (eval candidate at best angle batch) | Dead coupling is the missing squeeze mechanism | Partial mid/HF gain *inside* a better geometry | Still zero angle sensitivity after inner loop |
| **5** | **Resonance-lock phase** (max stored hard-group power before sensitivity opt) | Real detectors lock first | Better starts for (1)–(3) | No improvement vs N screen at 60 min |
| **Safety** | **Keep N366** + restart portfolio; early-stop ideas that are still >~+0.2 at 60 min | Rank floor; don’t gamble the upload | Preserve ~rank-17 floor | — |

**Do not:** more N±0.05 panels, persona reviews, donor-free random layout, triangle maps, exact full Hessians, claiming A100 finals as H100 per-case scores.

**Rank-1 bar:** mean ≲ **−0.25** (ideally matching top-3 anytime shape: deep by ~15–60 min). Case-6 (−0.315) is a single-topology existence proof — you still need that depth **across** the private 10.

---

## Artifacts

| File | Kind |
|------|------|
| `learn2design-basin-3d.png` | MEASURED curve stack (left) + SCHEMATIC dual wells (right) |
| `learn2design-basin-3d.html` | Interactive Plotly (browser) |
| `learn2design-band-profiles-anim.gif` | Freq sweep → morph → rotating schematic (~2.6 MB) |
| `learn2design-rank1-roadmap.png` | Ordered bets vs expected payoff |
| `learn2design-band-profiles-measured.png` | Prior 2D measured profiles |
| `learn2design-score-gap-bar-measured.png` | Prior gap bar |
| `learn2design-basin-deep-chat.txt` | Chat-ready summary |

Sources: `run_data/r3diag-20261006/` diagnostics @ tip `402217f3`; handoff `2026-10-07-handoff-geometry.md`.
