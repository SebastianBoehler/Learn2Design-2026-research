# RENDER CONTRACT

## Renderer: custom Python frame function on Skia (skia-python) + ffmpeg
`frame(t, fmt) -> RGBA image` is a **pure function** of time and format. Nothing else.

Why this and not Manim CE / Remotion:
- **Seekable by construction.** Every frame is a deterministic query: `frame(41.5)` is
  computed without playing 0→41.5 s. Manim's animation model plays scenes forward
  (seek = re-run); that makes contact sheets and single-frame fixes slow.
- **Premium 2D primitives.** Skia gives sub-pixel anti-aliased hairlines, path trimming
  (draw-on), dash effects, real font files (Instrument Serif, Inter, IBM Plex Mono) — the
  exact look the STYLE needs — without a browser or LaTeX install.
- **Data-native.** Measured curves are loaded straight from `r3diag-cache` JSON in numpy;
  no hand-copied SVG numbers.
- **Terrain.** A small numpy projector draws the schematic surface as occluding ridge lines
  (painter's order), which reads more editorial than a shaded 3-D mesh.
- Remotion was rejected for this film because the previous Remotion pass produced the
  rejected look and its 3-D/curve work would be hand-SVG anyway; it stays the choice for
  the brand trailers.

## Determinism rules
- No wall clock, no global mutable animation state, no `random` without a fixed seed.
  All pseudo-random values (knob phases, lattice jitter) come from `numpy.random.default_rng(SEED)`
  computed once at import. `SEED = 2026_10_15`.
- All timing lives in `studio/timeline.py` (beat table). Change a time there, re-render one frame.
- Same input → byte-identical PNG (checked by `render.py --check`).

## Formats (separate compositions, never a crop)
| Variant | Size | fps | Notes |
|---|---|---|---|
| wide | 1920×1080 | 30 | master |
| vertical | 1080×1920 | 30 | own layout per beat: bigger type, stacked text-over-diagram, fewer labels |

Each beat's draw function receives a `Layout` object (`L.W, L.H, L.vertical`, margins,
type scale) and positions everything from it.

## Encode
H.264 High, yuv420p, CRF 16, `-preset slow`, `+faststart` (silent masters `*-silent.mp4`).
Narrated: video stream copied + AAC-LC 192 kbps 48 kHz stereo, `+faststart` (`*-narrated.mp4`).
Share copies: 720p (1280×720 / 720×1280), CRF 23, AAC 160 kbps, `+faststart` (`out/share/`).

## Audio (same timeline)
- `studio/narration.py` cues are placed at `start_of(beat) + offset` (real seconds).
- `HOLDS` in `timeline.py` slow a code-time span of a beat; whole seconds only so every cut
  stays on the 60 BPM music grid. `warp()/unwarp()` convert real↔code time.
- `audio_tts.py` (Kokoro-82M, local) → `audio/vo/*.wav`; `audio_mix.py` (numpy score, seeded
  noise, look-ahead ducking, look-ahead limiter, pyloudnorm) → `audio/mix.wav` + stems +
  `audio/mix-report.json`; `audio_plot.py` → review PNG; `audio_verify.py` → cue-placement check
  on the muxed MP4.

## Outputs
- `out/style-frame-vN.png`
- `out/contact-wide-rN.png`, `out/contact-vertical-rN.png`
- `out/learn2design-explainer-16x9.mp4`, `out/learn2design-explainer-9x16.mp4`

## Commands
```
../.venv/bin/python render.py still 50.0 --fmt wide -o out/x.png
../.venv/bin/python render.py sheet --fmt wide -o out/contact-wide-r1.png
../.venv/bin/python render.py video --fmt wide
```
