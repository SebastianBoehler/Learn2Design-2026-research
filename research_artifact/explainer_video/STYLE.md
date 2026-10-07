# STYLE — visual grammar (v2, locked after review round 2)

Reference grammar: **3Blue1Brown clarity** (one idea at a time, objects transform rather
than get replaced) × **Stripe/Linear product-film precision** (hairlines, a strict grid,
mono data labels, restrained accent) × **scientific editorial** (Nature figure captions,
provenance on every plot).

## Canvas
- Background **INK `#0E0E0C`** — flat, warm off-black. **No gradients, no vignettes, no glow.**
- Faint construction grid (12 columns, `#1B1B18`, 1 px) is allowed to show in beats 3–7
  like graph paper; it never moves.
- Safe margins: wide 120 px L/R, 96 px T/B. Vertical 84 px L/R, 140 px T/B.

## Color (one accent)
| Token | Hex | Use |
|---|---|---|
| INK | `#0E0E0C` | background, terrain occlusion fill |
| PAPER | `#ECE6D8` | primary lines, headline type |
| STONE | `#8C887E` | secondary type, plateau curves, axes |
| HAIR | `#3A3934` | ticks, grid, inactive |
| SIGNAL | `#FF5A26` | **the one accent, with one meaning: "signal / below Voyager / the other valley".** Wave stretch, detector flicker, case-6, terrain below sea level, the bet path, the deadline. Never used for plateau numbers (v2 change: the beat-4 score was SIGNAL in v1 and broke the semantics). |

Voyager reference = PAPER, dashed (9/7) = sea level. Plateau = STONE (runs) / PAPER (level + number). Basin = SIGNAL.

## Type
- **Headline:** Instrument Serif, 76 px wide / 92 px vertical, tracking 0, leading 1.04.
  Left-aligned to the grid, never centered. ≤ 8 words. One per beat.
- **Body/sub:** Inter 400, 30 px wide / 40 px vertical, STONE. ≤ 12 words.
- **Data labels & chrome:** IBM Plex Mono 500, 17–20 px, UPPERCASE, letter-spacing +6%.
  Numbers in IBM Plex Mono with sign always shown (`+0.447`, `−0.569`, true minus sign).
- Big numbers: IBM Plex Mono 300, 88–120 px.

## Chrome (persistent, every frame)
- Top-left: `01 — THE RIPPLE` beat index (mono, STONE; index in PAPER).
- Top-right: `LEARN2DESIGN · NEURIPS 2026`.
- Bottom-left: provenance badge — `SCHEMATIC` (hollow box, STONE) or
  `MEASURED · r3diag @402217f3` (filled PAPER box, INK text). Switches with a snap.
- Bottom-right: a thin progress rule across beats (9 segments).

## Line weights
- Diagram primary 2.0 px, secondary 1.25 px, hairline 1 px. Accent curves 3 px.
- Terrain ridge lines 1.25 px, PAPER at alpha 0.35→0.9 by depth.

## Motion rules (per object class)
| Class | Rule |
|---|---|
| **Headline** | Masked rise: each line slides up 0.55 em from behind its own baseline clip, 12 frames, ease-out-expo; lines stagger 4 f. Holds ≥ 0.3 s/word + 1 s. Exits by sliding up out of the mask in 8 f. **No opacity fades.** |
| **Mono label / chrome** | Snap: 5 f, x-offset 10 px → 0, ease-out-quart, opacity 0→1 in the same 5 f (fast enough to read as a snap). Leader line draws on first (6 f). |
| **Diagram / curve** | Draw on via path trim, ease-in-out-cubic, speed ≈ 1100 px/s (min 12 f, max 45 f). Exit by un-drawing from the start (trim start→1), 10 f. |
| **Data points** | Stagger 1 f each, scale 0→1 (critically damped, no overshoot). |
| **Number** | Count up 24–36 f ease-out-cubic to the exact value, then **hold ≥ 45 f**. Tabular digits. |
| **Panel / chart move** | Critically damped spring-equivalent (ease-in-out-quint), 18–24 f. Settles, no overshoot. |
| **Pins (focal markers)** | The *only* overshoot class: drop with damped spring ζ = 0.55, 20 f. |
| **Camera (terrain)** | Ease-in-out-sine over the whole beat; ≤ 6°/s rotation, ≤ 10 %/s dolly. Never stops dead mid-beat. |
| **Physics motion (wave, light pulses)** | Linear in time (it's physics, not UI). |

Hierarchy rule: at any instant **one** thing is entering; everything else is holding.
If two objects animate together, one must be ≥ 2× slower/smaller.

## Knockouts
Labels that sit on top of data (GAP, PERFECT SQUEEZE, pin values) get an INK knockout box
behind them — never a translucent card, never a shadow.

## Composition
- Wide: text block lives in the left 5 columns, diagram in the right 7 — or text top-left
  above a full-width diagram. Never text centered on the diagram.
- Vertical: text top third, diagram middle, chrome bottom. Fewer labels (drop secondary ones).
  Type scale up (headline 92, body 40, labels 26). Key content stays inside y 250–1650
  (social caption/UI safe zone); only chrome sits below.
- Terrain = ridge lines (one row per depth, occluding INK fill beneath each), rows always
  perpendicular to the view so occlusion stays correct as the camera yaws.

## Borrowed from REFERENCES.md (user's style references, folded in at v2)
- **Explainer spine** (alex_prompter): problem → what → how → proof → name. Our beats map
  ripple/detector (what) → noise/score (how it's judged) → knobs (the task) → evidence/limit
  (proof) → landscape/bet (name the idea).
- **Kinetic type word-by-word** (ik_builds): headlines now rise word-by-word (45 ms stagger)
  inside their line mask. Kept restrained — no squash/stretch, no spring on type.
- **Marker notes via stroke-dashoffset** → our draw-on rule for every diagram and curve.
- **A new idea every ~1.5–2 s**: each beat has 3–4 sub-events (label, curve, number, bracket)
  spaced ~1–1.5 s; long beats hold only on the payoff numbers.
- **Set every from-state at t=0 / seek-safe; separate 9:16 scene list, not a crop; contact
  sheet before MP4; no invented results** — already in RENDER_CONTRACT/BRIEF; confirmed.
- **Not borrowed:** hard light↔dark flips and "huge kinetic type" (would fight the data
  plots), glowing-sphere focal objects, sound-on-every-hit (no audio this round).
