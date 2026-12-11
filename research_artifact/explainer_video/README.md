# Learn2Design — a lesson from zero (film, trailers, blog clips)

One studio renders everything: a 19-chapter explainer (≈17 min, 1920×1080, 30 fps), a 63 s trailer, chapter
clips and silent concept loops for the blog. The look started from the October 14 lesson rebuild
(Skia, own 3D engine, Instrument Serif / Inter / IBM Plex Mono). Changes since that rebuild:

- **Readable type.** Labels below 30 px are scaled up (`core.ts`, 14 px → ≈19 px), so they hold at a 720p embed.
- **Captions.** The cut is silent apart from the score, so every content cue is shown as a caption.
- **Accent colour.** A second accent (`OURS`, pale blue) marks our methods in charts. SIGNAL orange stays reserved for loss < 0 and deep basins.
- **Vignette.** A soft vignette sits behind every frame.
- **Light theme by default** (`L2D_THEME=dark` restores the dark look). Display type is Inter; there are no eyebrows or chrome.
- **Sound and voice.** `sound_design.py` replaces the music with synthesized UI sound design. `tts_maya.py` narrates with Maya1 (Apache-2.0) on PyTorch MPS, and cue timing follows the voice.
- **No badges.** Provenance badges are off in the published cut (`L2D_BADGES=1` turns them on). The table below is the record instead.
- **Four new chapters.** Chapters 10–13 add the October work: the donor library, the first-hour race, which donors travel, and where we stand.

The older 75 s and long-form films and their studios were removed on Oct 14. They remain in git history
(before `research_artifact/explainer_video` was restructured).

## Chapters (v2, ≈17 min)

The film follows [`OUTLINE_v2.md`](OUTLINE_v2.md) in five acts, with a cold open (chapter 0) before them:

- **I — Why care:** 1 a ripple in space (LIGO 2015), 2 the challenge.
- **II — How a detector works:** 3 waves that cancel, 4 light comes in grains, 5 light also pushes, 6 cavities, 7 squeezed light.
- **III — The search:** 8 a design is a list of numbers, 9 one number, 10 ten to the two hundred, 11 a landscape with walls, 12 gradients for free (now also: where the direction comes from — one nudge, one slope, one arrow, why not guess, step size, the canyon, a broken slope).
- **IV — What we tried:** 13 better walkers, 14 the gap, 15 recipes for a new kitchen, 16 the first hour, 17 designs that travel.
- **V — Where we stand:** 18.

Scenes are assigned per cue in `studio/film.py` (`SEG`). The v1 visuals are reused, and the new scenes live in
`studio/ch_phys.py` (acts I–II) and `studio/ch_search.py` and `studio/ch_descent.py` / `ch_descent2.py` (inserts in acts III–IV; the direction scenes take their numbers from `descent_math.py`, all worked toys except the measured NaN bars). Sources for the new numbers
are in the "v2 additions" table at the end of `RESEARCH.md`.

## Measured and schematic

| Picture | Kind | Source |
|---|---|---|
| Noise-curve shapes (ch 3), terrains and method paths (ch 7, 8, 10) | Schematic | drawn; depths pinned to measured +0.447 / −0.569 |
| Per-frequency ratio, loss +0.438 (ch 4) | Measured | run `w1-c0-N`, `run_data/r3diag-20261006/raw` |
| 2-D slice and laser-scale cuts (ch 5, 6) | Measured | `sim/grid.jsonl` (154 sims), 12 r3diag designs × 9 scales |
| Plateau vs case-6 waterfall, gap 1.02 (ch 9) | Measured | r3diag mid-band means (`build_cache.py`) |
| Library size 800 / 237 layouts; ladder +0.886 → −0.372 (ch 10) | Measured, mixed panels | official R1–R3; C2 local re-run of the 10 R3 layouts; LC16 vs L on 22 paired fresh layouts |
| Race curves (ch 11) | Measured | official R3 checkpoints (upper bounds before 240 min) + C2 local A100 re-run |
| Lock-time bars, post-lock slide (ch 11) | Measured | 156 local 4 h runs (`.journal/day-review-20261011/debate4/first-principles.md`) |
| 1,834 transplants, 342 locks, top-25 share 57 % (ch 12) | Measured | `adm_records.json` |
| Lean 15–33 % vs busy 3–16 %, depth AUC 0.69 (ch 12) | Measured, quoted | fable-log Oct 13 23:20 |
| Sealed-circuit glyph (ch 12) | Schematic | — |
| Slope, arrow, step size, canyon, alignment histograms (ch 12) | Worked toys / math | `studio/descent_math.py` |
| 84 % nonfinite gradient entries (ch 12) | Measured | `docs/research/review-20261003/gradient-de-diagnosis-20261006.md` |
| Leaderboard of 67 (ch 13) | Measured | `competition_data/round3/leaderboard.csv` |
| C2 “would place 3rd” (ch 13) | Measured, local | A100 re-run, not an official score |
| Physics band −0.75 … −0.95 (ch 13) | Estimate | `handoff-research/physics-limits.md` |

`sim/oct14.json` holds every October number the film plots. It is written by `sim/extract_oct14.py` from
the official round-3 CSVs and the local run receipts.

## Render

The studio venv is outside the repo:

```sh
uv venv ~/.cache/l2d-studio/venv --python 3.12
VIRTUAL_ENV=~/.cache/l2d-studio/venv uv pip install skia-python numpy scipy pillow soundfile pyloudnorm
```

It needs the Google Fonts TTFs (Instrument Serif, Inter variable, IBM Plex Mono Light/Regular/Medium) in
`~/.cache/l2d-studio/fonts` (or set `L2D_FONTS`), plus ffmpeg. From this directory:

```sh
PY=~/.cache/l2d-studio/venv/bin/python
$PY build_cache.py                     # link retained r3diag results into .cache/
$PY sim/extract_oct14.py               # refresh October numbers (needs the local .journal receipts)
$PY review.py out/rv.png 0.8 k1 k6     # review stills by cue id
./make_all.sh                          # film + score, trailer, chapters, loops
```

Outputs land in `out/` (gitignored): `learn2design-lesson-16x9.mp4` (master), `…-720p.mp4`,
`edits/trailer-16x9.mp4`, `blog/chapter-NN-*.mp4`, `blog/loop-*.mp4` with poster JPGs, and
`blog/index.html` (a local gallery). Voice is optional. If `audio/vo/meta.json` exists (Kokoro cues),
`timeline.py` and `audio_mix.py` use it. Otherwise cue timing follows reading speed.

Studio map: `studio/narration.py` (cues and takeaways), `timeline.py` (timing), `ch2d.py` (ch 1–4),
`ch3d.py` (5–6), `ch3d_b.py` (7–9), `ch_lib.py` (10–11), `ch_now.py` (12–13), `parts.py` (glyphs, chart
helpers), `cuts.py` (trailer, loops). Older planning notes: `LESSON.md`, `BEATS.md`, `RESEARCH.md`
(claims C01–C91 for chapters 1–9), `REVIEW.md`.

## Arcade trailer (Oct 21)

A voiced trailer (full cut 77 s, method-only cut 59 s) of the final method as a ball game on a schematic landscape: cold open,
drop from the library, the 219 → 96 → 32 → 16 audition, commit at 33 %, leader + annealing copy at 75 %, then
(full cut only) the 13–21× solver and the 26 bands, and an end card. It reuses the studio's camera
(`g3d.Camera`) and type, in the light house look (contour-shaded surface, OURS balls, SIGNAL only in the deepest valley): `studio/arcade_world.py` (landscape, balls),
`arcade_hud.py`, `arcade_beats.py` and `arcade_script.py` (voice lines, beat timing, the `CUT` flag).

```sh
PY=~/.cache/l2d-studio/venv/bin/python
$PY arcade_tts.py                                   # Maya1 lines -> audio/vo_arcade/, 1.2x pace (timing follows the voice)
for CUT in full method; do export CUT
  $PY arcade.py video --workers 3                   # out/arcade/$CUT-silent.mp4 (720p)
  $PY arcade_audio.py out/arcade/$CUT.wav
  ffmpeg -y -i out/arcade/$CUT-silent.mp4 -i out/arcade/$CUT.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest out/arcade-trailer-$CUT-preview.mp4
done
```

`CUT=method` leaves out the post-competition beats (speed, worlds). The SPRIND embargo that kept this material private lifted on December 11, 2026. Sources per beat: `out/arcade-trailer-sources.md`.

## Approach explainer (Oct 22)

A ~5 min voiced explainer of our method for a general tech audience, built from the bottom up (detector → how it
works: interference, power trade-off and caps, cavities, squeezing → knobs →
one score → landscape → the trap → library → audition → commit → leader and annealing copy → result → recap). Plan,
rules and per-beat sources: [`APPROACH_OUTLINE.md`](APPROACH_OUTLINE.md). Look A (flat diagram, `studio/ex_flat.py`)
carries the film; look B (tabletop model, `studio/ex_table.py`) is used for the hero shots. Beats: `studio/ap_beats1.py`,
`ap_physics.py` (how a detector works), `ap_beats2.py`, the tested scenes in `ex_scenes.py`; script and timing `ap_script.py`; frames `ap_film.py`.

```sh
PY=~/.cache/l2d-studio/venv/bin/python
$PY arcade_tts.py --script ap_script --out audio/vo_approach --tempo 1.1   # Maya1 voice; the film uses 1.1x (default 1.2x re-times every cue)
for CUT in full method; do export CUT
  $PY approach.py video --workers 3                             # out/approach/$CUT-silent.mp4 (720p)
  $PY approach_audio.py out/approach/$CUT.wav
  ffmpeg -y -i out/approach/$CUT-silent.mp4 -i out/approach/$CUT.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 160k -shortest out/approach-explainer-$CUT.mp4
done
```

The closing slide is exported as a 4K still with `approach.py recap`: [`stills/approach-recap-drop-wide.png`](stills/approach-recap-drop-wide.png).
`CUT=method` leaves out the post-competition beat (13–21× solver, 26 bands). The SPRIND embargo that kept this material private lifted on December 11, 2026. Corrections to the
film's script are listed at the top of [`APPROACH_OUTLINE.md`](APPROACH_OUTLINE.md).

## Ruggedness dial (Oct 25)

A ~3.4 min voiced segment on what makes a loss landscape rugged: one toy landscape morphs from a bowl to an egg carton,
the drivers come in one at a time (waves, sharp resonances, power walls, hidden switches, overparameterisation, symmetry),
then six measured problems go on the dial by cold-start share, and the twist (same share, opposite donor outcome).
The landscape is a schematic toy (`studio/rg_land.py`); `out/ruggedness-dial.html` is a self-contained interactive
version of the same toy (sliders, ball drop, presets). Sources: `out/ruggedness-sources.md`. Files: `studio/rg_script.py`
(voice lines, timing), `rg_world.py` (surface, drops), `rg_beats.py`, `rg_dial.py`, `rg_film.py`.

```sh
PY=~/.cache/l2d-studio/venv/bin/python
$PY arcade_tts.py --script rg_script --out audio/vo_rugged --tempo 1.15
$PY rugged.py video --workers 2 --size 1920:1080          # out/rugged/rugged-silent.mp4
$PY rugged_audio.py out/rugged/rugged.wav
ffmpeg -y -i out/rugged/rugged-silent.mp4 -i out/rugged/rugged.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest out/ruggedness-dial-full.mp4
```

The measured rates are post-competition testbed results. The SPRIND embargo that kept this material private lifted on December 11, 2026.
