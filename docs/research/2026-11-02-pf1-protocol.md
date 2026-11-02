# PF1 protocol: do physics-built starts close the gap to library transplants? (pre-registered November 2, 2026)

**Status.** Written and committed before any PF1 run on a cluster. Nothing is submitted. Launch needs the user's go
for this specific campaign (smoke, then the screen) on Leonardo, account `aifac_p02_1675` only. This is exploration
toward the paper topic, not the decision ([design pass](2026-11-01-pf1-design.md)).

**Question.** Library transplants beat every generic start method by about one merit unit at 1500 steps (NC1: power
+1.23, CI +1.13 to +1.33; GC1 similar). PF0 found that library designs are phase-locked (81 % of tunings on
resonance), routed (2–3 arms near 3.5 MW, mostly in series through directional beamsplitters) and saturated, and that
generic finals are none of these. PF1 asks how much of the gap each ingredient closes when it is written into the
start instead of inherited from a solved design.

## Arms and controls

All three arms start from NC1's own power starts: the same seed (`--nc1-seed 20261031`, arm index of `power`), so
every PF1 start is paired with an NC1 power start and differs only by what the arm writes.

| arm | what changes relative to the NC1 power start |
|---|---|
| resonly | every tuning set to ±360° (sign random), 2e-6 of the range inside the bound |
| pfres | resonly plus one random series chain of 2–3 legs joined at directional beamsplitter cells: legs at maximum length where free, chain masses at maximum, junction mirrors couplers (R 0.99), other chain mirrors walls |
| pfroute | pfres, then 100 Adam steps on carrier power alone (chain legs towards 3.5 MW, every power limit as penalty, tunings frozen); these steps count against the 300-step budget |

pfres and pfroute use the same chain per start (`chain_pick`), so pfroute − pfres isolates the routing stage.

- **Controls, already measured on the same 20 targets:**
  - library: INIT1 stage A (`data/init1-20261030/raw/isw-*/sweep.json`), every lib-v4 donor transplanted, same budget;
  - NC1 power (`data/nc1-20261031/raw`), the paired start.
- **Budget, as NC1:** 1184 starts, 300 steps, the best 64 continued to 1500 steps, same merit.
- **Code:** `fused2/pf_sweep.py`; each result records the SHA-256 of it and its imports. Targets in
  `fused2/leonardo/pf1_cases.txt` (the NC1 r4 and r3 cases).
- **Launcher:** `fused2/leonardo/pf1.sbatch`, five nodes of four targets, one A100 and 8 CPUs per target, 5 h
  limit. NC1 took 1.8–2.5 A100-h per target on Galvani, so the screen should cost about 50 A100-h of the 5,000.
- **Smoke first:** every target at a tiny budget on the debug QOS (`PF1_SMOKE=1`), because Q5's R3 c6 hung in warmup.
  A target that does not compile in the smoke is reported as missing, not replaced.

## Readout (`fused2/pf1_readout.py`, committed with this protocol)

- **Primary:** per target, each arm's best and 8th-best merit at 1500 steps minus the library's, and minus NC1
  power's; mean with bootstrap 95 % CI over the 20 targets, and the number of targets where the arm is deeper.
- **Gap closed:** for each arm, the share of NC1 power's gap to the library that the arm closes,
  1 − (arm − library) / (NC1 power − library), on the target means, with the CI from the same bootstrap.
- **Ingredients:** pfres − resonly (chain written) and pfroute − pfres (routing stage), paired per target.
- **Secondary:** the same at 300 steps; starts below 0 at 1500 of the 64 continued; R4 and R3 separately; the finals
  census (hot legs above 3 MW, series pairs, resonant tunings) against PF0's library and generic numbers.
- **Missing targets** are listed and excluded from all paired statistics; no rerun replaces them in this readout.

## How we will read it

We report effect sizes with intervals and no pass/fail cut. The interpretations below say which claim each pattern
would support.

- **resonly closes most of the gap:** the library's value in UIFO is mainly its phase lock, a value prior that
  physics can write directly. This supports the paper's "value scale, not structure" line (B4) in the flagship
  family, and a resonant start prior becomes a library-free baseline to test on other families.
- **Only pfroute closes it:** the routing is the structure that matters, and a library is a cache of routed designs.
- **No arm closes much of it:** what the library supplies is neither lock nor routing; the readout network or the
  joint values matter. The PF0 census of the finals then says which ingredient the arms failed to keep.
- **Any arm deeper than the library:** a physics constructor beats transplants at equal cost, which would be checked
  at four hours before any claim.

**Limits.** 1500 Adam steps, not the four-hour official horizon; one chain per start; one constructor design, so a null
result rejects this constructor, not physics-built starts in general.

## Pre-run local check (R3 c2, CPU)

Before writing this protocol we ran the committed `pf_sweep.py` (SHA-256 5ac388cc…) on the Mac CPU with the
differometor-fast objective. It used R3 c2 only, 32 power starts drawn with NC1's generator and seed, 300 steps and the best 8
continued to 600 steps (`fused2/data/pf1-local-20261102/`). It checks that the arms run and are not dead by
construction. It does not estimate the screen's result.

*Correction, November 2 evening:* the NC1 generator's stream depends on the number of starts, so 32 starts drawn at
n = 32 are not NC1's first 32 starts. The NC1 row is therefore the same distribution, not the same starts. The
screen ran at n = 1184 and is paired exactly: step-0 merits match on R3 c2.

| | best at 300 | best at 600 | feasible starts at 300 |
|---|---|---|---|
| NC1 power, its first 32 starts | 2.97 | — | 32/32 |
| resonly | 0.46 | 0.37 | 12/32 |
| pfres | 0.40 | 0.36 | 11/32 |
| pfroute | 0.70 | 0.44 | 32/32 |

- **Feasibility:** resonant starts begin infeasible, and only about a third become feasible within 300 steps. The
  arms keep this cost, because it is part of what writing the lock into a start costs.
- **Routing:** after 100 routing steps the starts are all feasible, but few chain legs exceed 1 MW (none to three per
  start). So 100 steps route less than the 200–400 steps in the design pass.
- **Comparison:** on this target the resonant arms reach in 300 steps what NC1 power did not reach in 1500 (0.49 for
  its best of 1184). The library's best at 300 steps is −0.44. We draw no conclusion from one target and 32 starts.
