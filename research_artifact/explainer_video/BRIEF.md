# BRIEF — Learn2Design explainer (v1, 2026-10-07)

## What this film is
A 60–70 s silent explainer of the NeurIPS 2026 **Learn2Design** challenge and of where
Sebastian's entry stands in it. Built in a studio pipeline (brief → style → shots →
style frame → contact sheets → export). Not a one-shot prompt render.

## Audience
A smart viewer with **no physics background**. Must work muted, on LinkedIn/X feeds
(16:9 and a separately composed 9:16). Every beat must be understood from picture + ≤ ~14
words of on-screen text.

## The ONE thing to remember
> **The score is a landscape, and the winning designs live in a different valley.**

Everything else (ripple, L-detector, Voyager line, knobs) exists only to make that
sentence legible.

## Facts the film may use (and nothing else)
Sources: `gw-primer-20261007/`, `learn2design-glance.md`, `learn2design-basin-deep-dive.md`,
`learn2design-basin-deep-summary.json`, `r3diag-cache/` (tip `402217f3`).

| Fact | Value | Kind |
|---|---|---|
| Challenge | NeurIPS 2026 Learn2Design — design gravitational-wave detectors with Differometor | — |
| Search space | ~200 continuous parameters on UIFO topologies | — |
| Rule | submit an **algorithm** with a ~4 h budget, not one frozen design | — |
| Organizers | Tübingen Artificial Scientist Lab (Mario Krenn et al.) | — |
| Deadline | 15 Oct 2026 AoE | — |
| Band | 20 Hz – 5 kHz (50 log-spaced frequencies) | — |
| Score | ≈ mean log10(S / S_Voyager); lower is better; 0 = Voyager | — |
| Round 2 | submission 213 → 0.1786, rank 10/60 | MEASURED (official) |
| Plateau | N366-family, mid190 (190 Hz–5 kHz) = +0.447 (n = 11 runs) | MEASURED |
| Basin | case-6, mid190 = −0.569 | MEASURED |
| Gap | ≈ 1.02 | MEASURED |
| Squeeze ceiling | perfect 10 dB squeeze ≤ log10(√10) ≈ 0.5 | physics bound |
| Curves | per-frequency log10(S/S_Voyager), 11 plateau runs + case-6 | MEASURED (r3diag) |
| Beat-4 example | one plateau run, case 1 (`w1-c0-N`), loss +0.438 = mean of its 50-point curve | MEASURED (r3diag) |

v2: the "smaller than a proton" hook was dropped (no repo source). Screen and voice now say
"an unimaginably tiny stretch".

Anything drawn to explain an idea (ripple grid, L-detector, absolute noise shape, knobs,
terrain surface) is **SCHEMATIC** and carries that badge on screen. Anything plotted from
the repo carries a **MEASURED** badge with provenance.

## Unacceptable (auto-reject at review)
- The generic AI-video look: centered text on a gradient, everything fading in, logo at the end as the only branding.
- Fake data: any curve, number or depth that isn't in the table above, or a schematic drawn as if measured.
- Walls of text: > 2 text lines of body copy at once; any line a viewer can't read in the hold time.
- Thin, unlabeled, decorative shapes that don't carry meaning.
- Motion with no hierarchy (several things moving at once with equal weight).

## Allowed to be invented
Camera moves, layouts, the terrain's *shape* (schematic), ripple/knob motion, typography.
