# REVIEW — checklist + critique log

## Checklist (every round, every format)
- [ ] One focal point per frame; the eye knows where to go after each move.
- [ ] No centered-text-on-gradient, no generic fade-ins (entrances are masks, draw-ons, snaps).
- [ ] Headline ≤ 8 words, body ≤ 12 words, holds ≥ 0.3 s/word + 1 s.
- [ ] Every plot carries SCHEMATIC or MEASURED; measured numbers match BRIEF table exactly.
- [ ] SIGNAL used only for signal / below-Voyager / basin / bet.
- [ ] No label collides with data or other labels; knockouts where a label sits on data.
- [ ] Content inside safe margins (wide 120/96 px; vertical 84 px + y 250–1650).
- [ ] Fast transitions checked as strips (no dead frames > 0.5 s without a focal point).
- [ ] Deterministic: same frame hashes twice (`render.py check`).

## Gate 1 — style frame
- `out/style-frame-v1.png` (t=56.5): terrain too flat (pitch 0.30), basin floor hidden behind
  the near rim, no SIGNAL below-sea-level lines visible, basin pin dangling under the surface.
- Camera test at pitch 0.55 / 0.75 / 0.95 → chose ~0.8 end pitch (basin reads, plateau still
  reads as a dish). Terrain pushed right/down; pin labels get INK knockouts; legend moved
  under the headline.
- `out/style-frame-v2.png` **accepted**. Side-by-side vs the rejected Remotion look:
  `out/style-frame-vs-old.png` (old: gradient header bar, matplotlib chart, paragraph
  captions, centered title; new: off-black editorial grid, one accent with meaning,
  serif headline left-aligned, measured numbers as typographic objects, real terrain).

## Round 1 — `out/contact-wide-r1.png` + `out/strip-wide-r1.png`
Critique against BRIEF/STYLE:
1. **02 detector** — arms are single hairlines: reads "thin schematic", the exact complaint.
   Output trace sat under the east arm, crowding MIRROR/ARM labels; top-right quadrant empty.
2. **03→04** — docked L icon at bottom-left was orphaned clutter (eye jumps to a corner for
   no reason); its label collided with the arm.
3. **04 score** — mean line + number in SIGNAL contradicted the accent's meaning (this is a
   plateau run, above Voyager).
4. **05 knobs** — sub-label "POWERS · REFLECTIVITIES…" overlapped the first knob row.
5. **06 evidence** — "GAP ≈ 1.02" overprinted the gap rule and the SEA LEVEL label.
6. **07 limit** — ghost squeeze line landed at −0.05, almost on the dashed sea-level line:
   two dashed lines 6 px apart = unreadable; "PERFECT SQUEEZE" label collided with both.
7. **09 bet** — end card overlapped the terrain (right side); no clear reading order.
8. Strips: ~0.6 s near-empty at 5.8–6.4 s and 51.9–52.3 s; 14.4–14.6 s empty while docking.

## Round 2 — fixes, then `out/contact-wide-r2.png`, `out/contact-vertical-r1.png`
- Arms are now vacuum tubes (two STONE walls + PAPER beam); output trace moved to the empty
  top-right with a TIME axis; "ARMS UNBALANCED" moved under the east arm (it collided with the
  trace label in r2 — fixed).
- L icon docks into the chart's top-right corner ("this curve = this machine") and leaves at
  the ÷ VOYAGER morph.
- Beat-4 mean/number → PAPER. SIGNAL semantics written into STYLE v2.
- Knob labels re-spaced. GAP label gets an INK knockout; SEA LEVEL label only in beat 4.
- Beat 7 rebuilt: a solid PAPER bracket (0.5) grows down beside the gap rule, then the
  remainder fills as a dotted SIGNAL bracket "STILL ≈ HALF THE GAP"; both labels knocked out;
  GAP label snaps out so the two brackets are the only story; sea level dims.
- End card moved to the left column under the bet headline.
- Collapse point now a SIGNAL dot (focal point in the 6 s gap); chart axes start during the
  dock; terrain build starts on the first frame of beat 8 (one ~0.15 s black frame remains —
  kept as a deliberate cut into the payoff).

### Vertical r1 critique (`out/contact-vertical-r1.png`)
- Labels at 19 px are unreadable on a phone → vertical type scale raised (labels 26 px,
  body 40, headline 92); chart enlarged to 640×700.
- Knob field 10×20 read as sparse columns → 12×17 (=204, still "≈200") square-ish grid.
- Beat 9: card + signature collided with the plateau pin → card under the headline and the
  terrain settles 210 px lower during beat 9 (vertical-only camera move).

## Round 3 — `out/contact-wide-r3.png`, `out/contact-vertical-r2.png`, `out/strip-wide-r2/r3.png`
- All r1/r2 collisions resolved in both formats. Hierarchy: every beat has one entering
  element; numbers hold ≥ 1.5 s. Determinism check: 3 frames × 2 renders → identical hashes.
- Remaining (accepted for v1, see weaknesses): see "Known weaknesses" below.

## Borrowed from REFERENCES.md
Explainer spine, word-by-word kinetic headlines, draw-on as "marker notes", 1.5–2 s idea
cadence inside beats, seek-safe/separate-variant/contact-sheet rules (already policy).
Rejected for this film: hard light/dark flips, huge kinetic type, glow objects. Details in
STYLE.md.

## Known weaknesses (honest)
- **No audio.** Next step: a sparse sound bed + clicks on label snaps, a low tone on the
  ÷ VOYAGER morph and on the basin pin — on the same `timeline.py` timestamps.
- The ridge-line terrain is a 2-well schematic; the real design space is ~200-D. Labelled,
  but a physicist may still read it literally.
- Beat 3's absolute noise curves are SCHEMATIC (Voyager shape is invented, the design curve =
  that shape × the measured ratio) — honest by construction, but the absolute shape isn't real.
- The "smaller than a proton" hook is standard LIGO-class physics, not from the repo sources.
- Beat 5's "score responds" wobble is schematic, not a real Differometor response.
- Vertical chart labels are at the edge of phone legibility; the 9:16 cut would benefit
  from dropping the band ticks entirely.
- Headline word-by-word rise is subtle at 30 fps; a reviewer may still read it as "slide-up".

## Round 4 — `out/contact-wide-r4.png`, `out/contact-vertical-r3.png`, `out/strip-*-r3/r4/r5-bet.png`
Found in this round and fixed:
- **03 noise:** VOYAGER / REFERENCE DESIGN label overprinted the solid design curve (wide) and
  then the x-axis (after a first move). Label now sits centred under the dashed curve's lowest
  point; the absolute-mode y-range got 0.4 log-units of floor room.
- **03 dock:** icon overlapped "ONE DESIGN" in vertical → icon docks top-centre of the chart.
- **04 badge honesty:** the MEASURED badge snapped on at 21.25 s while the curves were still
  the SCHEMATIC absolute shapes. Badge now stays SCHEMATIC until the ÷ VOYAGER morph lands
  (lt 2.0 s), then snaps to MEASURED.
- **08→09 headline flash (strip at 60.8–61.2 s):** beat 8 exited its headline at 8.6 s and beat 9
  re-drew it at 9.0 s, then exited it again. Beat 8 no longer exits it; beat 9 owns the swap.
- Determinism re-checked (4 frames × 2 renders identical).

**Gate 2 passed** → `out/contact-wide-final.png`, `out/contact-vertical-final.png` are the
sheets of the locked code that the MP4s are rendered from.

## Gate 3 — export
- `out/learn2design-explainer-16x9.mp4` — 1920×1080, 30 fps, 2040 frames, 68.0 s, H.264 CRF 16, no audio.
- `out/learn2design-explainer-9x16.mp4` — 1080×1920, 30 fps, 2040 frames, 68.0 s, separate composition.
- Post-export check: frames 90/645/1320/1520/1830/2030 pulled from both MP4s
  (`out/verify-mp4-wide.png`, `out/verify-mp4-vertical.png`) match the final contact sheets
  (badge honesty at 21.5 s and the 61.0 s headline handoff confirmed in the encoded files).

## Next steps
1. **Audio** on the `timeline.py` timestamps (see weaknesses).
2. Optional 30 s social cut: beats 1, 4, 6, 8, 9 only.
3. Ask Sebastian whether to show his name on the end card publicly and whether "rank 10/60
   (Round 2)" or the newer R3 standing should be the public number.

---
# Audio round (v2, narrated) — 2026-10-07

## Build
- **Voice:** Kokoro-82M v1.0 via `kokoro-onnx` (local, open-source; no TTS API keys present in
  the environment — checked ELEVENLABS/OPENAI/XI/AZURE/GOOGLE without printing). Voice
  `af_heart` (warm, neutral American English), speed 1.0. 16 per-line clips, each placed at
  its beat's start + offset from `timeline.py` (not one long file).
- **Picture/timing sync:** narration needed 7 s more than the silent cut → HOLDS (score +2,
  knobs +1, two +2, squeeze +1, bet +1). Film 68 → 75 s; all cuts still on whole seconds.
  Two picture tweaks for the VO: GAP label now holds until 1.2 s into beat 7 (VO says "that gap
  is about one" there); squeeze label enters at 1.3 s to avoid overlapping it.
- **Script:** proton claim dropped → "by an unimaginably tiny amount". Schematic beats are
  voiced as "this sketch" / "picture the score as a landscape". Numbers spoken rounded.
- **Music:** original, synthesized in numpy (`audio_mix.py`), seek-safe (every oscillator is a
  function of absolute t; riser noise from the fixed SEED). One pad chord per beat, crossfading
  over 1.4 s across each cut; 60 BPM heartbeat pulse in beats 2–7 and softly in 9; risers into
  `two` (2.5 s) and `landscape` (3.5 s, + low landing tone at the cut); D(add9) resolution at
  the end.
- **Ticks:** soft sine ticks where the counts land: +0.447 @ 45.40 s (f1362), −0.569 @ 46.00 s
  (f1380), gap 1.02 @ 46.60 s (f1398, two-tone). Frames verified in the encoded MP4
  (`out/verify-narrated-cuepoints.png`): numbers have landed on those exact frames.
- **Ducking:** voice envelope (80 ms look-ahead, 25 ms attack, 420 ms release) → up to −6 dB
  on the music.

## Measurements
| | target | measured |
|---|---|---|
| Mix integrated (both MP4s, ffmpeg ebur128) | −14 … −16 LUFS | **−15.0 LUFS** |
| True peak | ≤ −1 dBTP | **−1.4 dBFS peak** (−1.43 dBTP oversampled, pre-AAC) |
| Voice stem | — | −16.0 LUFS |
| Music bed pre-duck | −18 … −20 LUFS | **−19.0 LUFS** |
| Music bed after ducking (integrated) | — | −23.1 LUFS (it sits under VO ~80 % of the film) |
| VO cue placement in muxed MP4s (x-corr, all 16 cues) | on beat offsets | **max error 0 ms** (`out/audio-verify-*.txt`) |
| Streams | H.264 + AAC | 16:9 & 9:16: h264 High yuv420p + AAC-LC 192k 48 kHz, faststart (moov first) |

## Listen-test proxy (`out/audio-review-waveform.png`)
- Every VO span sits inside its beat; every cut line falls in a VO gap (the tightest tails:
  score ends 0.43 s before the cut, two 0.34 s, ripple 0.61 s).
- Short-term loudness is flat around −15 (no holes, no pumping spikes); the music never goes
  silent, swells before 40 s and 58 s as designed.
- Spectrogram: pads stay under ~2.4 kHz (low-passed), leaving the 2–5 kHz speech-presence band
  to the voice; ticks show as thin lines at 45.4/46.0/46.6 s.
- Clip-edge clicks prevented with 6 ms/30 ms fades per VO clip.

## Weaknesses (audio)
- Not listened to by a human ear: the review is metrics + waveform/spectrogram only.
- Kokoro speaks ~173 wpm *inside* phrases (142 wpm across the film). It is clear but a touch
  brisk for "calm"; slowing to 0.93× would need ~4 s more holds.
- The three ticks land under the "plateau / case six" VO line, so they're partly masked.
- Synth pads are simple additive tones; tasteful but generic — a human-composed or licensed
  bed would lift it.
- TTS prosody on numbers ("plus zero point four four") is a little mechanical.

## Scope change (22:43) + final fix
- Landscape only for the narrated pass (user watches on desktop). The 9:16 narrated MP4 and
  its share copy had already been encoded and were moved to `out/_dropped-vertical/` (not
  deleted). Silent 9:16 master stays as `out/learn2design-explainer-9x16-silent.mp4`.
- Caught in the 75 s contact sheet: beat 1's **on-screen** subline still said "smaller than a
  proton" while the VO had dropped it. Screen now reads "Detectors hear an unimaginably tiny
  stretch." Re-rendered, re-muxed, and checked at 4.0 s in the 720p share copy.
- Final 16:9: `out/learn2design-explainer-16x9-narrated.mp4` (1080p, 75.0 s, H.264 High +
  AAC 192k, −15.0 LUFS, −1.4 dBFS peak, faststart) and
  `out/share/learn2design-explainer-16x9-720p.mp4` (4.8 MB, CRF 23, AAC 160k). All 16 VO cues
  sit within 0 ms of their planned times in the encoded file.
- Rebuild everything with `./make_all.sh` (the vertical steps in it can be ignored).
