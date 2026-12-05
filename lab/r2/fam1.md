# fam1: megawatt legs without directional beamsplitters (December 5, 2026)

`lab/r2/fam1.py` is reskeep256 with 256 of its 1,024 starts replaced by rule-built "leg-chain" starts. This note
gives the physics behind the rule, what the CPU checks showed, and the run that would decide whether to keep it.
All of it is CPU work on the stock simulator (x64); scripts and raw outputs are in `.journal/2026-12-05-fam1/`.
The study itself ran nothing on a cluster and makes no four-hour claim. The pool test in section 3 finished after
the module had been committed and submitted (b138, see `STATUS.md`); section 3 and the figure are the later part.

## 1. Why our designs are shallower where directional beamsplitters are scarce

**The soft-side cap decides where megawatts can be.** Feasibility has three groups (`calculate_powers` in
`differometor/utils.py`): 3.5 MW on the brighter face of every mirror and beamsplitter, 2 kW on its other face and
on every port of a directional beamsplitter, 10 mW at the detectors. Megawatt light can therefore exist only inside
a 4-km space, between the back faces of two mirrors. Each megawatt leg is its own two-mirror cavity with a build-up
of at least 1,750, and every cell interior is a junction below 2 kW. One standing wave folded through fully
reflecting beamsplitters across two 4-km spaces, the folded link as first proposed, is not feasible: the cell
mirrors on its path would carry megawatts on both faces.

**Our family fills only two kinds of leg.** We traced the carrier in the ten archive-best Round-4 endpoints
(`leg_census.py`, `leg_readout.py`; 24 legs per grid). Of the 26 legs above 3 MW at 4 km, 24 touch a directional
beamsplitter cell and 2 are boundary legs behind their own laser on an ordinary cell. Of the 63 legs that touch
neither a directional beamsplitter nor a laser, none is above 3 MW and one is above 1 MW. c9 has 15 such legs out
of 24, c8 has 9 and c2 has 5; c4, c5 and c10 have 2 to 4. The gap to the top-three mean falls with the number of
legs that touch a directional beamsplitter (Spearman −0.74, n = 10). That is the known circulator correlation seen
through the legs, not independent evidence.

**Reading.** A directional beamsplitter passes light on and does not send the reflection back to its source. A leg
behind one is resonant by itself when its two tunings sit at the bound, which is exactly what resonance completion
writes. Two legs joined through an ordinary beamsplitter are coupled in both directions, so their resonance is a
joint condition of the whole chain. A transplant from another grid does not carry that condition for this grid,
and the endpoints show Adam did not build it from our starts. On c2, c8 and c9 a third to two thirds of the legs
therefore stay dark in our designs. The census shows where the power is; it does not show that filling those legs
makes a design deeper.

## 2. The template: leg chains

**Rule** (from the topology string, the keys and the tuning mask only). From a laser boundary, walk into the grid:
the boundary leg, then at each ordinary beamsplitter cell either go straight (centre reflectivity 0) or fold
(centre reflectivity near 1, to the side this cell's orientation reflects to: A and B join left–top and
right–bottom, C and D join top–right and bottom–left), and take the next 4-km leg. Stop at a directional
beamsplitter, a boundary or an element already used; keep an odd number of legs, at least three.

- *Lengths:* every chain leg 4 km (tied inter-cell lengths included).
- *Mirrors:* input coupler transmission 5e-5 to 5e-4, the two mirrors at every link equal and between 1e-5 and
  4e-4 (this keeps the link below 2 kW at 3.5 MW in the leg), end mirror 1e-6 to 3e-5, all chain mirrors 200 kg.
- *Tunings:* everything at the ±360° bound; the two mirrors of a chain leg on opposite sides of the bound, so
  their offsets cancel and the leg is exactly resonant.
- *Laser:* set from the on-resonance gain of the bright legs to 0.3–0.9 of the cap (clipped at 200 W).
- *Light mirrors:* not placed by the rule. Half of the template rows are written onto a resonance-completed
  transplant, which keeps the donor's light mirrors, readout and lock signs outside the chain; half onto a fresh
  resonant row with 12 % of the masses at 10 g.
- *Readout:* each fold centre gets a leak of 1e-6 to 3e-4, routed to a detector or homodyne boundary through
  transparent cells when a path exists.

**Why it should hold power.** Coupled resonant cavities in a line have a mode at the carrier frequency when their
number is odd; in it legs 1, 3, 5 are bright with alternating sign and the links carry only what the coupling
needs. No directional beamsplitter is involved.

**Carrier evidence** (`carrier_check.py`, 12 template rows per case, stock carrier solve at the written start):

| case | chains | chains with two or more legs above 1 MW | brightest leg, median | brightest link centre per chain, median | rows inside the soft-side cap |
|---|---|---|---|---|---|
| c9 | 12 | 58 % | 1.9 MW | 132 W | 12/12 |
| c2 | 29 | 79 % | 2.2 MW | 118 W | 10/12 |
| c8 | 19 | 84 % | 2.2 MW | 85 W | 12/12 |

On c9 the single usable laser (200 W at boundary 30) fills three legs at 2.8, 2.6 and 2.7 MW through two ordinary
cells with 31–54 W at the link centres, and that row is feasible as written. In our archive-best c9 design the
brightest leg away from a directional beamsplitter holds 0.73 MW.

**What the rule does not deliver.**
- Only 1 to 4 of 12 rows per case are feasible as written. The usual violation is detector power (the fold leak
  and the background reach the readout), and on c2 several chains per row push a mirror above 3.5 MW. Links are
  not always quiet: the largest link centre is 1.7 kW on c9 and 0.29 MW on c2 (2 of 12 rows over the soft cap
  there), so "links below 400 W" in the module docstring describes most chains, not all.
- The written starts score +4 to +8, like raw transplants; depth has to come from the optimiser.
- The signal path is not designed. We first argued that a fold between a horizontal and a vertical leg is a dark
  port for the carrier. The carrier solve does not support that: the links carry 40–160 W (interquartile range). We withdraw that
  argument; the leak is kept small and the rest is left to the optimiser.
- Our first template, a line of transparent cells forming one long cavity, violates the soft-side cap by
  construction and was dropped.

## 3. CPU test against transplants at equal cost

**Design** (`pool_test.py`, `pool_readout.py`; c2, c8, c9 and the circulator-rich control c10). Per case a pool
of 40 rows: 20 resonance-completed transplants as reskeep256 draws them, 10 chain starts written onto the first 10
of those same donors (paired), and 10 chain starts on fresh resonant rows. Every row gets the same work, which is
the module's own first two rungs: two races of 50 Adam steps with tunings frozen, learning rate 0.1, on the stock
objective at 10 frequencies with all three caps enforced (merit = loss when feasible, 1000 + penalty otherwise).
The cuts are emulated with the module's proportions (768 transplants, 256 templates, keep 512 and then 256).
Intervals are bootstraps over rows with the four cases pooled. The planned free-tuning stage did not fit the CPU
budget (about 40 s per step for 40 rows on the shared machine), so the test ends at step 100.

![Best-so-far merit by arm](../../.journal/2026-12-05-fam1/pool-test.png)

**Results at step 100.** All merits are between +0.7 and +4; no row is near the depth that matters.

- *A chain row descends at least as fast as its own donor.* Same donor with and without the chain, both feasible
  (30 of 40 pairs): −0.68 in best-so-far merit (−0.97 to −0.38), median −0.51 (−1.15 to −0.19). At step 50 it is
  −0.87 (−1.13 to −0.61) on 27 pairs.
- *The best rows are level.* Best of 10 rows, chain on donors minus transplants, mean over the four cases: −0.08
  (−0.24 to +0.72). Rescored at 50 frequencies, the best chain-on-donor row minus the best transplant is −0.09
  (c2), −0.08 (c8), +0.45 (c9) and +0.04 (c10).
- *The race keeps chain rows less often.* Share of rows kept at the 512 cut: transplants 0.53 (0.41 to 0.64), chain
  on donors 0.55 (0.40 to 0.70), chain on fresh rows 0.43 (0.28 to 0.58). At the 256 cut: 0.30 (0.20 to 0.40), 0.18
  (0.08 to 0.30) and 0.08 (0.00 to 0.18); 0.25 would be parity. Chain rows are feasible less often (30, 0 and 30 %
  of chain-on-donor rows at the start on c2, c8, c9, against 35, 40 and 75 % of the transplants; 80, 70 and 100 %
  against 90, 95 and 100 % at step 100), and the cut ranks the top quarter, where their median advantage does not
  show.
- *Fresh backgrounds are worse.* Best of 10 rows, chain on fresh rows minus transplants: +0.47 (+0.30 to +1.25).
  With the kept shares above and the module's half-and-half split, about 32 of the 256 rows that leave the race
  would be chain rows (64 at parity); with three quarters on donors (`FRESH_SHARE = 0.25`) about 38. We left the
  module at one half: it was committed (6af42819d) and submitted as b138 before this test finished, and the
  working-tree file is identical to that source. The smaller fresh share is a suggestion for a successor.
- *No difference between circulator-poor cases and the control* is resolved at this horizon.
- *The 10-frequency merit is a fair stand-in here:* for the three best rows per arm and case, the 50-frequency
  stock loss differs from it by +0.03 on average (−0.08 to +0.12), and all 36 are feasible (c2 was rescored 10
  free-tuning steps later, when its worker was stopped).

**Plainly.** At equal cost the chain starts are not better than transplants where the race decides: the best rows
are level and fewer chain rows pass the 256 cut. They are also not the dead weight that fresh rule-built starts
have been: on the same donor, the chain speeds up the early descent. Forty rows per template arm and 100 steps do
not separate these readings further, and none of it bears on four-hour depth.

## 4. The decision-changing check

The CPU test covers the first 100 of roughly 9,000 coarse updates per surviving row, at merits between +0.7 and +4.
It can say whether the race admits chain starts. It cannot say whether a design with megawatt legs on ordinary
cells ends deeper. That needs the native horizon.

**Run.** fam1 against reskeep256 at native four hours on c2, c8, c9 and the circulator-rich cases, with the
topology and optimiser seeds of the existing reskeep256 batches so those serve as controls (one fam1 draw on the
ten Round-4 cases is about 40 A100-hours; two draws if lanes allow). b138 is the first such draw. Read in this
order:

1. *The module's own log:* "templates kept" at the 512 and 256 cuts and "templates among the 64" at the
   full-fidelity re-rank. If no chain row reaches the 64, the run is reskeep256 on 768 transplants and its
   four-hour difference only measures the lost starts.
2. *Leg census of the four-hour endpoints* (`leg_census.py`): megawatt legs that touch neither a directional
   beamsplitter nor a laser. Every current archive best has none above 3 MW, so this is the mechanistic signal
   that the family was carried to the end and not optimised away.
3. *The paired four-hour difference* fam1 − reskeep256 on c2, c8, c9 and on the circulator-rich cases, with its
   interval, next to the spread between same-arm draws (about 0.06).

**What each outcome would change.**
- Plain-cell megawatt legs in the endpoints and a gain on c2, c8, c9 that the circulator-rich cases do not show:
  the family is real. Next would be a library harvest of chain endpoints, so that transplants carry the joint
  resonance, and a larger template share.
- Chain rows reach the 64 and the endpoints keep the legs, but depth is level or worse: the legs can be filled
  and do not add signal. The limit is then the signal path or the light-mirror block, not power routing, and the
  template needs a designed readout before more compute.
- Chain rows do not reach the 64: the race did not admit them. That is a statement about admission at 1.4 % of
  the run, not about the family; the follow-up is a protected bracket for the chain rows, again at four hours.

## 5. Files

- `lab/r2/fam1.py`: the module. It makes the same random draw of 1,024 transplants as reskeep256 and overwrites
  the last 256 rows; with no usable laser, or a context without `topology` and `keys`, it is reskeep256.
- `.journal/2026-12-05-fam1/`: `leg_census.py`, `leg-census.jsonl`, `leg_readout.py`; `carrier_check.py`,
  `carrier-check-c{2,8,9}.json`; `pool_test.py`, `pool-c{2,8,9,10}-s0.npz`, `pool_readout.py`,
  `pool-readout.json`, `pool-test.png`; `smoke_real_keys.py`; `ctxlite.py` and `common.py` (CPU stand-in for the
  search context).
