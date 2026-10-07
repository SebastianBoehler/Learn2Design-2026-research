# Learn2Design long-form explainer

Narrated 304-second film (5:04.5), 16:9, 30 fps. The file in this folder is the
720p share copy: [`learn2design-longform-16x9-720p.mp4`](learn2design-longform-16x9-720p.mp4)
(1280×720, H.264 + AAC). Chapter contact sheet:
[`l2d-longform-contact.png`](l2d-longform-contact.png). Audio check:
[`l2d-longform-waveform.png`](l2d-longform-waveform.png).

Claims C01–C94, with quotes and labels, are in [`RESEARCH.md`](RESEARCH.md).
The picture order is [`OUTLINE.md`](OUTLINE.md). Spoken cues are
[`NARRATION.md`](NARRATION.md). The review record is [`REVIEW.md`](REVIEW.md).

## What the film explains

Seven chapters. The score is a landscape built from loss values: one setting of
the knobs goes into Differometor, fifty pitches from 20 Hz to 5 kHz become
`log10(S / S_Voyager)`, and the loss is that mean plus a penalty for excess
light. Zero is Voyager. Lower is better. The picture of that landscape is a
**2D slice of the ~200-dimensional parameter space**. It is a pair of
directions through the real knobs, with loss stacked as height. It is not a
learned latent space. What is optimized is the search algorithm, under a
four-hour budget on ten unseen layouts, not one frozen detector.

Chapter 5 places every method that was tested on one map. Random search
scatters and stays high. Plain Adam rolls into the nearest dip. N, the public
rank-four recipe, screens borrowed starts and settles in the nearest valley.
Quasi-Newton and curvature steps polish by thousandths. Sliding on the power
wall gains nothing. Pinning squeezers at 10 dB does not open the deep valley.
Unfreezing stuck knobs scatters outcomes, including case 6. Even tuning steps
kill resonances. Gradient-assisted evolution, restarts, and structural moves
stay local. Physical bounds are drawn as walls: sigmoid fences at the parameter
limits, and the 3.5 MW coated-mirror power wall.

## Measured and schematic

**Measured** (official scores, retained diagnostics, or the local cuts shipped
in `sim/`):

- Organizer baselines and the method ledger in chapter 5 (random search, Adam,
  N, polish, power-wall slide, squeeze pin, unfreeze, triangle steps, GADE,
  restarts, structural search).
- N in Round 2: submission score **0.178576**, rank **10/60**.
- Round 3: **0.179**, rank **17/67**, kept on screen and in the narration.
- Ledger values quoted in [`RESEARCH.md`](RESEARCH.md) and [`REVIEW.md`](REVIEW.md).
- r3diag laser-scale cuts: **13 designs**, **117** simulations.
- Mid-band plateau **+0.447** versus case-6 basin **−0.569** (gap about 1.02).

**Schematic:** every 2D terrain (the slice being built, the methods map, the
closing map) and every method path drawn on that map. Runs keep endpoints and
scores. They do not keep the per-step parameter tracks those paths would need.
Absolute noise-curve sketches in the opening chapters are illustrative. The
ratio curve after dividing by Voyager is the measured `w1-c0-N` run.

## Audio

Voice is Kokoro-82M **`bm_george`** (en-gb, speed 0.95) from
`studio/narration.py`, synthesized by `audio_tts.py`. The score is synthesized
in `audio_mix.py` (pads, arpeggio, drone, stingers, data ticks). The mix is
leveled to **−15 LUFS**.

## This commit

This commit adds the film, the contact sheet, the waveform, and the studio
source. No experiments, cloud runs, or Codabench actions were performed for it.
The scripts and logs under `sim/` are the retained local cut receipts the
frames read. They were not run again here.

## Re-render

Frames are `frame(t)` in `studio/film.py` (skia-python), piped through ffmpeg
by `render.py`. From this directory, with a Python that has skia-python and
numpy, and with ffmpeg on `PATH`:

```sh
python render.py video --fmt wide
# writes out/learn2design-longform-16x9-silent.mp4 (1920×1080)
./finish.sh
# muxes audio/mix.wav and writes the 1080p master plus the 720p share copy
```

`finish.sh` calls `/workspace/artifacts/video-studio/.venv/bin/python` for the
audio check. Point that line at a venv with the same packages if yours lives
elsewhere. A fresh soundtrack is `audio_tts.py` then `audio_mix.py`, which
need Kokoro weights at `/workspace/artifacts/video-studio/models/`
(`kokoro-v1.0.onnx`, `voices-v1.0.bin`). Those weights and the wav stems are
not in this folder.

`studio/data.py` loads the same local cache as the short film
(`A = '/workspace/artifacts/'`: `learn2design-basin-deep-summary.json` and
`r3diag-cache/<task-id>.json`). The symlink recipe is in the
[short-film README](../README.md). Family nudges and the one-mirror tuning cut
are the jsonl files already in `sim/`. Importing `studio.data` reads the cache
immediately, so a frame render needs those paths in place. A new render lands
in `out/` and does not replace the shipped 720p file.
