# Per-band plateau vs deep basin (plain language)

**Correction (2026-12-11).** The retained band profiles verify +0.447 for the selected shallow arms and −0.569 for case 6. The corpus evidence is a broadband score of about −0.40, with no retained frequency profile to support the claimed mid-band value. [Retained profiles and missing series](learn2design-band-basin-explain.md#measured-update-tip-402217f3--402217f33226)

**Punchline:** Most N runs aren’t “almost there.” Across GW frequency bands they sit on a flat mediocre sensitivity curve (~**+0.45**). Good corpus designs and our own **case-6** sit near **−0.5** from ~190 Hz to 5 kHz. That ~**1.0** gap is bigger than what squeezing can buy (~0.5 for a perfect 10 dB squeezer), so it’s a **different basin**—geometry / resonances / power routing—not a late polish miss.

## What a “per-band profile” is here

The loss is basically the mean of  
`log10(S(f) / S_Voyager(f))`  
over 50 log-spaced frequencies from 20 Hz to 5 kHz (plus a power penalty). Lower is better: more sensitive than Voyager.

Diagnostics (`lab/r3_replay/diag.py` → `log10_ratio_by_frequency`) dump that 50-point curve. Summaries roll it into four bands (`lab/r3_replay/summarize.py`):

| Band | Hz |
|------|-----|
| LF | 20–60 |
| mid-LF | 60–200 |
| mid-HF | 200–1000 |
| HF | 1000–5000 |

Claude’s “190 Hz–5 kHz” ≈ the mid-HF + HF window where good designs dig deep.

## What “N plateau ~+0.45” vs “−0.5” means

- **Typical N endpoints:** flat-ish **~+0.45** across bands → sensitivity ~2.8× *worse* than Voyager on average in those bands. Competitively that’s mediocre: official R3 mean for N is **+0.179** (rank 17), with early checkpoints already stuck near **+0.45–0.50**.
- **Good corpus / case-6:** about **−0.5** across that mid–HF window → ~3× *better* than Voyager there. Case-6 official final **−0.315**; best corpus entry ~**−0.40**; R3 top-3 means **−0.540 / −0.444 / −0.238**.

Visually: two horizontal levels on the frequency axis, not a small wiggle around the same design.

## Why squeezing alone can’t close ~1.0

A perfect 10 dB squeezer shifts shot-noise-limited bands by at most  
`log10(√10) ≈ 0.5`.  
Claude’s gap from +0.45 → −0.5 is ~**0.95–1.0**. Angle-oracle work also showed many N/sqz designs **don’t couple** squeezed light to the readout anyway. So “turn on squeezing” is at best a partial local move inside the current basin—not a jump to the deep one.

Oct 6–7 review: L-BFGS polish from N gains **0.001–0.005**; N sits on the **3.5 MW hard-power wall** with donor resonances protected by sigmoid saturation. Local tweaks stay local.

## What “Next I’ll investigate what physically dist…” likely means

Likely: **what physically distinguishes** the mediocre N basin from the deep good-design basin—e.g. which mirrors/squeezers are routed, resonance lock vs power/bandwidth trade-off, cavity geometry on the hard-power boundary, not just Adam hyperparameters.

## Data note

- **Band edges / aggregation:** `lab/r3_replay/summarize.py` (`BANDS`, `FREQS`) and `lab/r3_replay/diag.py` (`log10_ratio_by_frequency`) at tip `402217f3`.
- **Earlier schematic figures** used Claude’s stated ~+0.45 / −0.5 levels before retention landed; see **Measured update** below for real curves.

## Measured update (tip `402217f3` / `402217f33226`)

Codex retained Round 3 replay results under `run_data/r3diag-20261006/` (see `docs/research/r3diag-measured-data.md`). **53 / 92** `result.json` files carry `diagnostics.log10_ratio_by_frequency` (50 log-spaced samples, 20–5000 Hz; same grid as `lab/r3_replay/diag.py` + `summarize.FREQS` / `BANDS`).

### Series used in the MEASURED figures

| Series | Source path (under `run_data/r3diag-20261006/raw/`) | Overall loss | mid190 mean (190 Hz–5 kHz) | Band means LF / mid-LF / mid-HF / HF |
|--------|-----------------------------------------------------|--------------|----------------------------|-------------------------------------|
| **Typical N plateau** (n=11, loss > 0.35) | mean of 11 N arms | +0.354…+0.479 | **+0.447** | +0.277, +0.420, +0.478, +0.416 |
| **Case-6 N** | `r3diag-w4-20261006/tasks/w6-c5-N/result.json` | **-0.3046** | **-0.569** | +0.315, -0.149, -0.591, -0.564 |
| Best other in tree | `r3diag-w4-20261006/tasks/w4-c4-sqzloose/result.json` (sqzloose c5) | +0.1222 | -0.311 | +1.187, +0.318, -0.288, -0.348 |

Plateau N task ids: w1-c2-N, w1-c4-N, w1-c8-N, w1-c0-N, w5-c2-N, w5-c4-N, w5-c8-N, w6-c1-N, w8-c2-N.s1, w8-c4-N.s1, w8-c8-N.s1.

### Does Claude’s ~+0.45 / −0.5 claim hold?

**Yes.** Measured typical-N mid190 = **+0.447** (stated ~+0.45). Case-6 mid190 = **-0.569** (stated ~−0.5; slightly deeper). Gap ≈ **1.02**, still larger than a perfect 10 dB squeezer (~0.5).

### Gaps / missing series

- **Good corpus designs at ~−0.5 across mid–HF:** frequency curves **not** in this published retention. Strategic review cites corpus best score ~−0.40 (score-only). `triangle` variants in r3diag are failed runs (~+3.7), not the good corpus basin.
- Layout/NLS arms under `layout-20261006-v3/` have no `log10_ratio_by_frequency`.
- Conceptual landscape `learn2design-basin-gap.png` left as schematic (no measured 2D landscape).

### Artifacts

- `learn2design-band-profiles-measured.png` (+ refreshed `learn2design-band-profiles.png`)
- `learn2design-score-gap-bar-measured.png` (+ refreshed `learn2design-score-gap-bar.png`)
