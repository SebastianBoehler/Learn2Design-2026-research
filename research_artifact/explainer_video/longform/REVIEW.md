# REVIEW — Learn2Design longform explainer

Folder: `/workspace/artifacts/video-studio/learn2design-longform/`. 16:9, 1920×1080, 30 fps, 304.5 s (5:04.5), 7 chapters.
Renderer: deterministic `frame(t)` (skia-python), piped to libx264. Audio: Kokoro `bm_george` VO + original synthesized score, mixed in `audio_mix.py`.

## NOTE FOR SEBASTIAN: decide on the Round 3 rank (f6)

Chapter 6, cue f6 shows and says: *"Round two: rank ten of sixty. Round three, the same score: rank seventeen of sixty-seven."*
The R3 numbers are sourced: HAND "Round 3: our N scored +0.179 (rank 17/67)"; REV "our N +0.179 (rank 17)".
They are shown by default because the brief asked for the most recent data. If you would rather not publish the R3 rank, drop the second sentence of f6 and the ROUND 3 card. That needs a re-TTS of f6 and a re-render (about 10 minutes).

## Gates

| gate | what | result |
|---|---|---|
| 1 | RESEARCH.md (claims C01–C94 with quotes, MEASURED/SCHEMATIC labels, §8 "must not say", §9/§9b SIM) + OUTLINE.md | done |
| 2 | Style frames for new chapter looks: `out/style-frame-card05-final.png` (instrument-plate card), `out/style-frame-ch3-cut-final.png` (measured laser-scale cut), `out/style-frame-ch3-gridfill-final.png` (simulation grid filling in), `out/style-frame-ch5-methods-final.png` (methods map with fences + power wall + ledger) | done (r1 → final) |
| 3 | Contact sheets: round 0 (`sheet-r0-*`), round 1 (`sheet-r1-*`), round 2 (`sheet-r2-*`) plus targeted stills; final chapter sheet `out/contact-chapters-final.png` | 3 rounds |
| 4 | Final render: `out/learn2design-longform-16x9.mp4` (1080p) + `out/learn2design-longform-16x9-720p.mp4` | see README |
| 5 | Audio verification: `audio/mix-report.json`, `out/audio-verify.txt` (VO cross-correlation), `out/audio-review-waveform.png` | see below |

## Review rounds (what changed)

**Round 0 → 1:** the a2 curve now sinks below Voyager instead of rising. Stems above zero are STONE, below zero SIGNAL. Missing glyphs replaced (log₁₀, ≈). The deep valley moved front-right and widened, with a base slope and a higher pitch so it is no longer hidden. The wall height was cut to 0.55. Pins now use leader lines and knockouts. Ch5 got method titles and a larger ledger. The c2 chart y-range overflow was fixed (clipping, fewer ticks). The grid-fill base plane, which drew stray lines, was removed. The d5 label was right-aligned. The g2 labels were corrected (4 h vs 200 steps). f4 changed from 107 W to ~100 W.

**Round 1 → 2:**
- The grid-fill and star camera moved right, so they no longer collide with the text. The power-wall label got a knockout.
- Ch4 d2 gained a **measured one-mirror tuning cut** (local SIM, 15 evaluations).
- The "Δ"/"δ"/superscript glyphs (missing from the mono font) were replaced.

**Round 2 → 3 (colour rule audit, user steering on methods):**
- **Colour rule enforced:** SIGNAL orange is now used only for loss < 0 (below Voyager) and for the deep valley / case 6. These moved from SIGNAL to PAPER/STONE: the power-wall line and label (c2), the b2 sample dots, the clock rings (a3), the star axes (c5), the meter bar (c6), the zig-zag (d4), the sigmoid freeze marker (d5), the power gauge (d6), the ×1.1 crosses (d7), the pwall slide and "≤ 0.5" squeeze bracket (e7), the unfreeze and triangle paths (e8/e9), the gap bracket (f3), the start ring (g1) and the grid-fill newest stem. Some motifs were also changed.
- Ch5 map: permanent labels **POWER WALL · 3.5 MW** (on the curtain) and **PARAMETER BOUND** (on the fence).
- Random-search dots that fall beyond the wall are drawn as × (infeasible), and none land in the deep valley.
- e8 now shows **case 6 climbing out of its valley** (dashed, labelled "CASE 6 −0.305 → +0.1", C59).
- The ledger was split and relabelled to be honest about units. "gain" rows are improvements (L-BFGS-B 0.001…0.005, HVP 0.000…0.016, power wall 0.000, squeeze ≤ 0.02). Unfreeze is "+0.064 vs N". Triangle is "+3.7 @30 min" (absolute loss, REV table case 1). GADE is split out as 1.43…3.17, because it was not a wash but clearly worse. Restarts/NLS is "−0.011 vs N / none".
- g2 bars are now horizontal, with "shorter is better", instead of inverted "lower = taller" bars.
- c4 counter now reads "grid points of 18 × 18 · illustration" (it is schematic).
- Determinism check (`render.py check`, 5 timestamps × 2 renders): identical hashes.

## MEASURED vs SCHEMATIC (on screen)

MEASURED (repo, official or local SIM, quoted in RESEARCH.md):
- Organizer baselines: Random 4.8, Adam 1.1, our R1 entry 0.886 (31/43).
- N R2 0.178576 (10/60) and R3 0.179 (17/67).
- All Ch5 ledger values (C50–C67).
- w1-c0-N ratio curve and +0.438 (Ch2).
- r3diag laser-scale cuts, 13 designs / 117 sims, ×1.1 infeasible on 13/13 (Ch3, Ch4 d7).
- SIM family nudges (+4.519 / +0.824 / flats).
- SIM one-mirror tuning cut (0.00001° → +0.223; 1e-4…10° infeasible).
- Hessian range and flats (C33/C34); |z|≈27.6 freeze (C37); 97–99.8% of 3.5 MW (C40).
- Per-band plateau vs case 6 (+0.447 / −0.569, gap 1.02).
- ~100 W vs ~620 W; race checkpoints 15/30/60 min; start probe 0.538 / 0.330 / 0.394; −0.25 bar.

SCHEMATIC (labelled on screen):
- All 2-D terrains (Ch3 c4/c5, Ch5 map, Ch7 g1). They are illustrations of how a slice is built.
- Every **path** on the Ch5 map, because repo runs do not save per-step parameter vectors. Only endpoints and scores are measured.
- The absolute noise-curve shapes in b1 and a2, the d4 zig-zag and the d5 sigmoid (STANDARD).

Never claimed: a learned latent space (on screen in c1 and implied by "SCHEMATIC SLICE"); squeezing helping; results of the still-running p1/s1/s2 tests.

## Audio

- **Voice:** Kokoro-82M `bm_george` (en-gb, speed 0.95), one voice. 146 wpm while speaking, 128 wpm over the film.
- **Voice choice:** ASR check across voices: all WER 0.108; `bm_george` mean logprob −0.100, versus af_heart −0.093 and bf_emma −0.098. Chosen as the British/deeper option the brief asked for.
- **Score** (all synthesized in `audio_mix.py`, nothing downloaded):
  - per-chapter detuned pads (Dm9 → Bbmaj7 → Fmaj9 → Gm9 → Ebmaj7♯11/Cm9 alternating per method → Am7 → Bb6/9 → D(add9) resolve) plus an airy octave layer;
  - a gentle plucked arpeggio (8ths in ch1/2/6/7, quarters in 3–5);
  - a low drone under the landscape chapters 3, 5 and 7;
  - chapter stingers (FM bell + whoosh + sub boom);
  - soft whooshes into each method;
  - data ticks: 50 sample ticks (b2), **one tick per real simulation (117) in c2/c3**, grid-fill ticks (c4), 13 crosses (d7), ledger-row ticks, number bells (b6/f3/g3);
  - synthetic-IR reverb.
- **Mix:** look-ahead ducking (music −8 dB, fx −3 dB under voice), limiter. Values are in `audio/mix-report.json` and the verification results in `out/audio-verify.txt`.

## Honest weaknesses

- **No human has listened.** Voice choice, music balance and the arpeggio density were judged by metrics and plots only. The arpeggio may feel busy in chapters 1/2/6/7; the gain is `arp * 0.33` in `audio_mix.py`.
- Kokoro's articulation inside phrases is quick (median ~197 wpm on word onsets), even though the overall speaking rate is 146 wpm. Slowing further would push the runtime well past 5:00.
- The runtime is 5:04.5, slightly over the 3–5 min brief.
- The Ch5 map and all method paths are schematic. The 2-D landscape could not be simulated on this CPU box (6–213 s per evaluation); only 1-D cuts are measured.
- The SIM is a case-6 reproduction (matches the retained loss to 3e-9), not an official run.
- Numbers on screen are exact; spoken numbers are rounded ("plus four point five" for +4.519).
