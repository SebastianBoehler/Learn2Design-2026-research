# Learn2Design challenge explainer

Narrated 75-second film (1920×1080, 30 fps, H.264 + AAC) of the NeurIPS 2026
Learn2Design challenge and of the measured gap between the N366 plateau and the
case-6 basin. Shipped master:
[`v1/learn2design-explainer-16x9-narrated.mp4`](v1/learn2design-explainer-16x9-narrated.mp4).
Contact sheet (one frame per beat): [`contact-wide-final.png`](contact-wide-final.png).
Audio check: [`audio-review-waveform.png`](audio-review-waveform.png).
The five-minute long-form film is in [longform](longform/README.md).
A lesson rebuild (design locked, render not yet made) is in [lesson](lesson/README.md).

The picture carries the argument. A gravitational wave is a stretch of space. An
L-shaped interferometer turns that stretch into a flicker of light. Each design
has a noise floor; the score is how far that floor sits above the Voyager
reference (lower is better). Contestants submit a search algorithm over about
200 continuous parameters, run for about four hours, not a frozen design. On the
retained Round 3 diagnostics the typical N366-family mid-band (190 Hz–5 kHz)
sits at **+0.447** (11 arms) while case-6 sits at **−0.569**. The gap is about
**1.02**. A perfect 10 dB squeezer can move a shot-noise-limited band by at most
`log10(√10) ≈ 0.5`, so squeezing cannot close it. The winning designs live in a
different valley. Numbers are the October 7 retention at tip `402217f3`
([basin package](../../docs/research/basin-gap-20261007/README.md)).

## Measured and schematic

On-screen badges follow [`SHOTS.md`](SHOTS.md).

| Beat | What you see | Kind |
|---|---|---|
| Ripple, detector, knobs | Lattice, L-interferometer, ~200 parameter ticks, budget bar | Schematic |
| Noise floor (shot 3) | Absolute Voyager and design curves on 20 Hz–5 kHz | Schematic. The design curve is that Voyager sketch scaled by the measured ratio of run `w1-c0-N`, so the next division is exact |
| Score | Elevation after dividing by Voyager; case-1 loss +0.438 (`w1-c0-N`) | Measured |
| Two designs | 11 plateau curves and case-6 (`w6-c5-N`); +0.447, −0.569, gap ≈ 1.02 | Measured |
| Squeeze | Gap rule beside the 0.5 physics ceiling | Measured gap, physics bound |
| Landscape | Ridge-line terrain with pins at the two depths | Schematic surface. The depths +0.447 and −0.569 are the measured mid190 means |
| End card | Round 2 submission 213, score 0.1786, rank 10/60, deadline 15 Oct 2026 AoE | Official |

## Rebuild

Studio docs, in order: [`BRIEF.md`](BRIEF.md), [`STYLE.md`](STYLE.md),
[`SHOTS.md`](SHOTS.md), [`NARRATION.md`](NARRATION.md),
[`RENDER_CONTRACT.md`](RENDER_CONTRACT.md), [`REVIEW.md`](REVIEW.md).
Frames are pure functions in `studio/film.py` (Skia). Timing is only in
`studio/timeline.py`. Voice is Kokoro-82M (`audio_tts.py`); the mix is
`audio_mix.py`.

From this directory, with the repository `.venv` (skia-python, numpy, scipy,
soundfile, pyloudnorm, kokoro-onnx) and ffmpeg:

```sh
../../.venv/bin/python render.py sheet --fmt wide -o out/contact-wide.png
PY=../../.venv/bin/python ./make_all.sh
```

`make_all.sh` writes silent and narrated masters under `out/`. Copy a new
master over `v1/` when that render should become the shipped film. A fresh
voice track needs the Kokoro weights at
`/workspace/artifacts/video-studio/models/kokoro-v1.0.onnx` and
`voices-v1.0.bin`. Drawing text needs Instrument Serif, Inter, and IBM Plex Mono
under `/usr/share/fonts/truetype/sand-box/google/` (`studio/core.py`). Weights
and fonts stay on the render machine. `audio/vo/meta.json` and
`audio/mix-report.json` are the receipts from the shipped mix; wav stems stay
local.

## Curve cache

`studio/data.py` reads a local cache. Curves stay in the retained result
files. The loader is fixed at `A = '/workspace/artifacts/'`:

- `/workspace/artifacts/learn2design-basin-deep-summary.json` with `plateau_ids`,
  `mid_n`, and `mid_c6` (the film asserts `mid_n ≈ +0.447` and `mid_c6 ≈ −0.569`).
- `/workspace/artifacts/r3diag-cache/<task-id>.json` for every id in
  `plateau_ids`, plus `w6-c5-N` and `w1-c0-N`.

Each cache file is the task `result.json`: `diagnostics.log10_ratio_by_frequency`
(50 samples, 20 Hz–5 kHz) and `best_feasible_loss`. Those files are the tracked
retention under `run_data/r3diag-20261006/raw/`, not a second copy. Point the
cache at them with symlinks (run from the repository root):

```sh
CACHE=/workspace/artifacts/r3diag-cache
mkdir -p "$CACHE"
RAW=run_data/r3diag-20261006/raw
link() { ln -sfn "$PWD/$1" "$CACHE/$2.json"; }
for id in w1-c0-N w1-c2-N w1-c4-N w1-c8-N; do
  link "$RAW/r3diag-20261006/tasks/$id/result.json" "$id"
done
for id in w5-c2-N w5-c4-N w5-c8-N w6-c1-N w6-c5-N; do
  link "$RAW/r3diag-w4-20261006/tasks/$id/result.json" "$id"
done
for id in w8-c2-N.s1 w8-c4-N.s1 w8-c8-N.s1; do
  link "$RAW/r3diag-w8-20261007/tasks/$id/result.json" "$id"
done
```

Place the summary JSON beside that cache at
`/workspace/artifacts/learn2design-basin-deep-summary.json`. To use another
directory, change `A` in `studio/data.py`. Importing `studio.data` loads the
cache immediately, so a frame render needs those paths in place.
