# PB1 protocol: is there a deeper, different design family, and does relaxed exploration reach it? (November 30, 2026)

Pre-registration, committed before any scored PB1 run. Authority: the owner via the coordinating thread on
November 30 ("move freely between ML Cloud Galvani, Ferranti and Leonardo", 1675 only on Leonardo, no GPU caps, log
A100-h; steer: explore with the power limits relaxed or ignored first, from generic, cold and diverse starts, then
bring the limits back in stages; several global-search approaches side by side, paired and on-cluster). Post-
competition research; no Codabench action.

## Why

Our deepest four-hour Round 4 endpoint per case averages −0.686. ST1 polishes it to −0.728, and even doubling every
power limit (not feasible) reaches only −0.809. seament averages −0.935, and our best-ever design never beats it on
any case ([ST1](2026-11-29-st1-result.md), [GX1](2026-11-30-gx1-result.md)). Our family (series 4 km arms at the
3.5 MW limit through a directional-beamsplitter pair, light-mirror optomechanical gain;
[mechanism analysis](2026-10-20-mechanism-analysis.md)) has a ceiling about 0.2 short. ST1 relaxed the limits only
from our own endpoints, and those designs kept their routing. Relaxed exploration from library-free starts was
tried only for 1,500 steps (Z2 at 4×, GC1), never over hours.

## Check 0 (existing data, done before this note)

`lab/pb1/check0.py` (atlas `topologies.jsonl`, ST1 starts, official `runs.csv`):

- On the ten Round 4 cases our best-ever depth tracks the number of directional-beamsplitter (circulator) cells,
  Spearman ρ −0.80. seament's does not (ρ −0.04); asuka's (−0.56) and wzyfromhust's (−0.47) lean the same way as
  ours, with ten cases each.
- Our gap to seament is smallest where circulators are many: 0.07 on c10 (7 of 9 cells) against 0.33–0.37 on c2,
  c8 and c9 (2–3 cells); ρ −0.60 between gap and circulator count.
- Across the atlas's 54 topologies with five or more runs, our best per topology also tracks circulator count (ρ −0.46).

Reading: our family is built on circulator series pairs and loses most where circulators are scarce. seament's
family works equally well on beamsplitter-rich topologies; for the other two leaders ten cases cannot tell. This
sets the cell-type diagnostic below (which cells carry the power).

## Design

**Cases.** The ten official Round 4 topologies with their official optimizer seeds. One run per arm and case.

**Runner.** `lab/pb1/pb1_runner.py`, a lab `runner` method submitted with `lab run submit --stage r4 --budget 3600`
(recorder off for every arm). The engine files are unchanged:
1. *Explore:* `fused_runner.py` (S2fTX) for 0.5 × budget = 1,800 s, with all three power limits (hard, soft,
   detector) scaled by the arm's margin K (fused_runner's `--power-margin`). The top 8 distinct designs are dumped.
2. *Re-impose:* three `polish_runner.py` stages of 300 s each at the arm's stage margins, the last at 1.0. Stage 1
   polishes the 8 explore designs; later stages start from the previous stage's best.

The run's value is the best design feasible at the official limits on one objective clock: the explore phase counts
only when K = 1, and the stages count only at margin 1.0. Objective time is 2,700 s (45 min); the rest of the job's
wall time covers the four start-ups. This is a fast screen (owner, Nov 30: "speed matters more than polish", score at
15/30 min, look at routing early); four-hour runs follow only for an arm whose routing or depth differs.

**Arms.** All on Galvani (owner: "Galvani is yours"; lab cap raised from 16 to 34 of the 36, leaving the two difo
jobs), so every contrast is on one cluster. Ten Round 4 cases, official optimizer seeds, one run each.

| arm | starts | explore margin K | stage margins |
|---|---|---|---|
| UNI-K100 | uniform cold starts, empty library, 200 natives | 100 (limits effectively off) | 6, 2, 1 |
| RES-K100 | resonant zero-shot (PF1/H2H), empty library, 200 natives | 100 | 6, 2, 1 |
| LIB-K100 | lib-v5 transplants (S2fTX default), limits off for the whole free phase | 100 | 6, 2, 1 |
| LIB-K1 | lib-v5 transplants | 1 (control) | 1, 1, 1 |
| RES-K1 | resonant, empty library | 1 (control) | 1, 1, 1 |

50 runs of about 1.2 GPU-hours. No other campaign's job is touched. Physics-built multi-arm starts are a separate,
later arm; they need a constructor first.

**Smoke.** Local CPU (scratch differometor-fast tree): the stage child at margin 2 polishes R4 c10's best-ever
design and records the scaled thresholds; a full CPU runner pass on c10 (RES-K4 shape) was in progress at
submission. The first finished Galvani run of each arm is checked for all four phases before reading the batch.

## Measurements

For every run, from `result.json` and the CPU reference simulator (`lab/st1/diagnose.py`, atlas physics worker):

- **Relaxed depth:** the explore best at margin K (`pb1.relaxed_best`).
- **Routing of the relaxed best and the final design:** components above 3.5 MW, legs above 1 MW and 3 MW, series
  pairs on a circulator, and the share of hard-side power on cells with a plain beamsplitter versus a circulator
  (from the top legs' end cells and the topology string).
- **Basin against our family:** `lab basins` share criterion (power-share overlap ≥ 0.5) between the final design
  and our best-ever endpoint on the case (ST1 `starts.jsonl`).
- **Official value:** the best feasible loss at the official limits at 45 min, and at 15 and 30 min for K = 1 arms.

## Readout and how each result changes the next step

Paired over the ten cases with a bootstrap 95 % CI and wins out of 10 (`lab/pb1/readout.py`, written before any
result is pulled):

1. **Relaxed exploration finds other routing.** Compare the relaxed best's gain over the same-start K = 1 arm with
   the fixed-structure bound for more power, 0.5·log10 K (0.30 at ×4, 1.0 at ×100; shot-noise scaling, ST1's ×2
   gain of 0.12 sat inside its 0.15 bound). A gain beyond the bound, or relaxed designs that spread megawatts over
   more legs or onto plain-beamsplitter cells with power-share overlap below 0.5 against our family, means the
   relaxed landscape holds a different family. Gains within the bound on our routing mean relaxation only adds
   power to the same family, as in ST1.
2. **The family survives the limits.** Final official value of each relaxed arm minus its K = 1 control, and minus
   our best-ever per case (−0.686 mean).
   - Deeper than best-ever, outside our basin: a new family that survives. Next step: characterise it on the CPU
     simulator and make it reachable early (start construction for the 15-minute horizon).
   - Deeper than its control but not than best-ever: relaxation helps generic search but does not reach a better
     family than our library; report the routing.
   - Level with or behind the control: relaxed exploration from these starts does not reach a feasible family
     beyond ours at this horizon.
3. **Cell types.** If the deepest feasible designs of any arm put most hard-side power on plain-beamsplitter cells,
   that supports Check 0's reading; physics-built beamsplitter families (Michelson with arm cavities and a light-
   mirror amplifier) are then the next probe.

All claims are limited to 45 minutes of objective time, one seed per case, and the S2fTX/polish engines.

## Deviations

- **Nov 30, first submission.** Slurm's `--export` splits on commas, so `--stage-margins 6,2,1 --explore-frac 0.5`
  arrived as `--stage-margins 6`. The ×100 batches b056–b058 exited at argument parsing (no evaluations) and are
  void. The fix with `:` (b061–b063) was refused by the Galvani controller, which allows only `[A-Za-z0-9._=, -]` in
  flags; nothing was submitted and the rows were withdrawn. The runner now takes `6_2_1`.
- **Controls re-planned.** b059 (LIB-K1) and b060 (RES-K1) were planned against the first runner (c0789cdc). Staging
  b060 later overwrote the remote `methods/c0789cdc05a9-pb1_runner.py` with the edited bytes, and the lab watcher
  stopped on the hash mismatch. All 14 of their jobs were cancelled by exact ID (two b059 runs had run 6 minutes,
  the rest were pending), b060's 6 queued rows were withdrawn, and the remote file was restored to its c0789cdc
  bytes. Both controls were re-planned against the current runner with the intended shape (explore 0.5, stages
  `1_1_1`), so the earlier control-shape deviation no longer applies.
- **Final batches.** UNI-K100 b066, LIB-K100 b067, RES-K100 b068, LIB-K1 b069, RES-K1 b070, all against runner
  b7d8cc3d (`_` separator). The refused `:` attempts b061–b065 were never submitted and are withdrawn; the remote
  `68cf35922430` file, overwritten the same way, was restored to its own bytes.
- **Lesson.** Do not edit a lab method file while rows planned against it are queued; the pump stages the current
  local bytes under the planned name. Withdraw first, or copy the method to a new file.
