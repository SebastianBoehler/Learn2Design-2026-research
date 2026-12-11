# Approach explainer (~4 min): outline

Written October 22, 2026, while the SPRIND embargo held; it lifted December 11, 2026.

> **Corrections (December 11, 2026).** Three voice lines in the rendered film overstate the evidence. Beat 6:
> the first-15-minute gap holds for second and third place in Round 4, while first place was shallower at
> 15 minutes and overtook them after about two hours; "where you start matters more than how you walk" is our
> pre-deadline reading for Adam-based search, not a general result. Beat 7: the library holds 278 optimised
> designs from our campaigns (800 entries with rotations), not every deep design we found. Beat 9: the commit
> happens at fixed checks from a third of the budget, once a chain is feasible and below zero, for up to two
> lineages. The current account is `technical_report/arxiv/main.tex`.
Audience: general tech (LinkedIn). Goal: someone with no optimisation background can retell the method.

## Rules for every shot

1. One concept per shot. With the sound off, the picture alone should still make the point.
2. Vocabulary first, then never change it: **ball = one design**, **height = loss (down is better)**,
   **valley = a good design family**, **OURS blue = our designs**, **SIGNAL orange = the deepest ground / the winner**.
   The "worse / better" arrow on the left edge stays on screen from beat 3 on.
3. Simple before complex: one knob → a curve, two knobs → a surface, 200 knobs → "same idea, can't draw it".
   From then on the film stays on the 1-D curve of report Fig. 1 (schematic, illustrative).
4. Motion with meaning only: rolling, dropping, overshooting and shrinking strides are the method, not decoration.
5. The joke always lives inside the diagram and lands the concept (worn rut after 120 runs, a tube of 16 balls,
   a magnifying glass for a 0.007 win).

## Beats

| # | Time | Concept | Single-idea visual | Voice draft | Source |
|---|---|---|---|---|---|
| 1 | 0:00–0:12 | Why care | Two-arm detector glyph; a ripple passes, one arm stretches | "A gravitational-wave detector is a laser, a few mirrors and a lot of patience. Learn2Design asked: can an algorithm design a better one?" | "Less than a hundredth of a proton": `RESEARCH.md` (GW150914 row) |
| 1b | 0:18–0:31 | How it hears: interference | The beat-1 glyph shrinks left; light pulses go out and back along both arms. Right: arm 1 + arm 2 = output, flat (dark) until one arm stretches, then a little light and rings at the photodetector | "Inside, a laser is split in two, sent down both arms, and recombined. The returns are set to cancel, so the output is dark. Stretch one arm, and a little light leaks out. That leak is the signal." | Standard Michelson physics (no numbers on screen); ported from lesson ch. 3 (`ch_phys.delay`) |
| 1c | 0:31–0:53 | Power: a trade-off and a cap | One noise-vs-power chart: shot noise falls (grains panel), radiation pressure rises (mirror shakes), sum has a sweet spot; a cap slides in left of it, the design dot is pushed back against it and turns SIGNAL ("the deepest designs"); right column lists the three caps | "More power makes the leak easier to read… But light also pushes… A trade-off. The challenge also caps power: 3.5 MW on a mirror, 2 kW through glass, 10 mW at the detector. The deepest designs sit right at the first two." | Caps: `RESEARCH.md` C13 (hard = reflected, soft = transmitted: `docs/research/2026-10-08-literature.md` §0). Deep designs at the 3.5 MW and 2 kW limits: report Sec. 5 "The physics, within the model". Trade-off curves schematic, ported from lesson ch. 5 (`ch_phys.push`) |
| 1d | 0:53–1:07 | Cavities store light | Laser → two mirrors; the bounce pattern thickens while a counter climbs 100 W → 3.5 MW. Then a resonance peak; the dot slides off by a hair and the stored light collapses | "Megawatts come from cavities: two mirrors trap the light, and it builds up. About a hundred watts in, three and a half megawatts stored. But only if the spacing is tuned just right. Off by a hair, and it is gone." | ~100 W in, 3.5 MW stored: `RESEARCH.md` C83 (plateau designs; case 6 uses ~620 W). Tuning as a knob: C30. Ported from lesson ch. 6 (`ch_phys.cavity`) |
| 1e | 1:07–1:27 | Squeezing is a knob, not the source of depth | Noise circle squeezes into an ellipse (up to 10 dB, the challenge's bound). Then two switches, measured in the deepest designs: squeezing off → loss bar unchanged (≤ 0.001), ellipse back to a circle; mirrors frozen → signal bar collapses (10³–10⁵×). "Depth from mirror motion · mechanism not yet identified" | "Squeezed light is one more knob… Yet in the deepest designs, switching it off changes the loss by at most a thousandth. Freeze the mirrors, and the signal drops a thousandfold or more. Their depth comes from mirror motion under radiation pressure, by a mechanism not yet identified." | Report Sec. 5 "The physics, within the model" (ablations: injected squeezing ≤ 1e-3 in loss; rigid masses remove 10³–10⁵ of the signal; mechanism not identified). 10 dB bound: C30/C42. Replaces the lesson's "17 dB self-squeezing" estimate (`ch_phys.squeeze`), which the report does not support |
| 2 | 0:12–0:27 | A design is a list of knobs | Parts of the glyph detach into a row of sliders (reflectivity, length, power…) | "Every mirror, every length, every laser setting is a knob. About two hundred of them. One setting of all knobs: one design." | `docs/research/2026-10-06-strategic-review.md` (174–207 parameters) |
| 3 | 0:27–0:39 | One score | Sliders move; a noise curve against a reference collapses into one dot on the worse/better axis | "A simulator turns each design into one number: how quiet the detector is. Lower is better." | Official objective |
| 4 | 0:39–0:59 | The landscape | Sweep one slider: the dot traces a curve. Add a second: a surface rises. Then "200 knobs" and back to the curve | "Turn one knob and the score traces a curve. Two knobs, a landscape. Two hundred knobs, we can't draw it, but the idea holds: good designs sit in valleys." | Schematic |
| 5 | 0:59–1:12 | Gradient descent and its trap | **Test scene 1**: a ball rolls into the nearest dip; 120 re-runs wear a rut; zoom out to the deep valleys never visited | "Gradient descent rolls downhill into the nearest valley… and 120 experiments later, it's still there." | Strategic review Oct 6 (~120 experiments); report Sec. 3 |
| 6 | 1:12–1:24 | The insight | Same curve: a second ball dropped elsewhere lands deep; small inset "gap opened in the first 15 min" | "The gap to the leaders opened in the first fifteen minutes. Where you start matters more than how you walk." | Report Sec. 3 |
| 7 | 1:24–1:42 | The library | Solved designs as recipe cards; one card is laid onto a new layout part by part, unmatched parts take the donor median | "So we kept every deep design we had found: 800 of them, on 237 layouts, and transplant them onto each new layout." | Report Sec. 2, "Endpoint library" |
| 8 | 1:42–1:57 | Audition | **Test scene 2**: 219 drops, three rounds, 219 → 96 → 32 → 16, the survivors fill the deep pit | "Drop 219 starts. Let each roll a few steps; the shallow ones are out. Three rounds later, sixteen are left." | Fig. 1; Sec. 2, "Audition" |
| 9 | 1:57–2:09 | Commit | A single budget bar; at the 33 % mark every valley but two greys out; two balls get a "fresh momentum" pulse | "At a third of the budget we commit to the two best lineages and give them fresh momentum." | Sec. 2, "Committed refinement" |
| 10 | 2:09–2:24 | Leader and annealing copy | **Test scene 3**: split; constant vs shrinking strides; magnifier; 12 of 13, by 0.007 | "At three quarters the leader splits. The leader keeps its stride; the copy shortens it, step by step. The copy ends deeper: by a hair, but in twelve of thirteen runs." | Sec. 2; STATUS Oct 16 |
| 11 | 2:24–2:39 | Does it work? | One paired chart: incumbent vs our pipeline on 8 fresh layouts (+0.140 vs +0.001, better on 7 of 8) | "On eight layouts it had never seen, starting from the library beat refining the incumbent in seven of eight." | Report Fig. `fig_challenge` b; per-layout pairs from `figures.py` `PANEL7` |
| 12 | 2:39–2:52 | After the deadline (post-competition) | Speed coin: 13–21× faster exact solver; 26 band tiles fill in | "After the deadline: an exact solver 13 to 21 times faster, and the same recipe found deeper designs in all 26 frequency bands we tried. Preliminary." | Report Sec. 5 |
| 13 | 2:52–3:02 | Recap | The three pictures in a row: drop wide · keep the deep ones · go to the bottom | "Drop wide. Keep the deep ones. Then go to the bottom." | Report Sec. 3 |

## Look tests (Oct 22)

`explainer_tests.py` renders test scenes 1, 2 and 10 twice, in **A: flat diagram** (`studio/ex_flat.py`) and
**B: tabletop model** (`studio/ex_table.py`), from the same scene states (`studio/ex_scenes.py`, `ex_curve.py`).
Output: `out/explainer-tests-AB.mp4` and `out/explainer-tests-AB-sheet.png`. Captions are scratch narration.
Proposal before the choice: A as the backbone (clearest), B for two or three hero shots (beats 4, 8, 13).

## Build (Oct 22)

Built per this outline: final voice lines in `studio/ap_script.py` (they differ slightly from the drafts above),
beats in `ap_beats1.py` / `ap_beats2.py` plus the three tested scenes, frames in `ap_film.py`. Look A carries the film;
look B is used for the two-knob landscape (beat 4), the drop (beat 8) and the recap (beat 13). Scene clocks are
pinned to the voice (`ap_film.warp`). Oct 22 revision: fuller narration (29 lines; the library beat now says the transplanted recipes are the balls dropped on a new landscape), music about 5 dB lower, captions paged per line, voice at 1.1x. Full cut 4:13, method-only cut 3:51.
Oct 22, later: a "how a detector works" segment (beats 1b–1e, `studio/ap_physics.py`, 68 s) between the detector and the
knobs: interference, the power trade-off and the challenge's caps, cavities, squeezing. Ported from the lesson film's
`ch_phys` scenes into look A; the squeezing beat follows report Sec. 5 (injected squeezing ≤ 1e-3 in loss, depth from
mirror motion, mechanism not identified) instead of the lesson's 17 dB estimate. Full cut 5:22, method-only cut 4:59.
Renders: `out/approach-explainer-full.mp4`, `out/approach-explainer-method.mp4` (720p).
