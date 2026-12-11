# Closing the final-round gap: where −0.418 loses to −0.9, and what to run (October 30, 2026)

**Correction (2026-12-11).** The Round 4 S2fT rerun logged 23.75× as many evaluations and closed about a quarter of the four-hour gap with that Adam-based method. Official checkpoints are upper bounds. Second and third place were deep by 15 minutes, while first place reached comparable depth by two hours. Timing, INIT1's oracle and Adam power-cap probes do not decompose the leader gap. [Claim ledger A3–A4, C4, E1 and G8–G9](../publications/preprint-202612/claim-ledger.md)

Post-competition research. Submission 629 is unchanged; no Codabench action. The INIT1 campaign below was
launched on Galvani at the human's request in this session ("feel free to on galvani run follow up exp").
Running log: `.journal/day-review-20261011/fable-log.md`, Oct 28 13:26 onward and Oct 30 13:05.

## 1. Target, from frozen raw

Source: the official Round 4 release, upstream commit f071e0b2, copied to
`.journal/day-review-20261011/fused2/data/official-round4/`. Today we added the release's `runs.csv` and
`checkpoints.csv` from the same commit; both SHA-256 values equal the release `manifest.json`.

The "≈ −0.9" target is in raw. Three teams sit there: seament −0.935 (SEM 0.015), asuka −0.915 and
wzyfromhust −0.904. Below them the field thins out quickly: judewallis −0.789, penntagon −0.689, then a
cluster from −0.57 to −0.40 that contains our −0.418 (SEM 0.055, rank 13 of 110). Only 24 of 110 teams
average below zero.

The leaders' result is not a lucky draw of topologies:
- All 30 runs of the top three lie between −0.998 and −0.835.
- On the organizers' 50-topology comparison, seament averages −0.940 (SEM 0.006), and its worst of 50 topologies is −0.83.

So a loss near −0.9 is attainable on essentially every random UIFO within the official budget. Our best run (−0.638) is
shallower than every one of the leaders' 30 runs.

Paired against seament on the same topology and optimizer seed, we lose on every case. The mean gap is 0.516 (SE 0.061).
Our worst cases are runs 9 (gap 0.88), 1 (0.70), 2 and 3 (0.59 each); the closest are runs 6 (0.20) and 4 (0.33).
Case difficulty does not explain this. Our per-case ranking and the top three's are unrelated (Spearman −0.02), and the
leaders are flat across cases. Our spread across cases is method variance, not topology hardness.

## 2. Where the gap comes from

**Feasibility: none.** We had zero failed runs and zero fallbacks, and 93–97 % of our history is feasible.

**Evaluation throughput and time budget: a minority.** The cleanest test reruns our final method on the same ten Round 4
topologies and optimizer seeds with our exact fast solver (`fused2/data/r4-dff-20261029/`, Ferranti H100). That rerun gets
about 22× the evaluations and improves the mean from −0.418 to −0.549 (Δ −0.131, bootstrap 95 % CI −0.24 to −0.01,
8/10 better), so even this large increase closes about a quarter of the gap. Longer horizons on the Round 3 cases add little
on top: 8 h and 16 h fast-core runs moved the mean by −0.005 to −0.10
([findings](2026-10-17-fast-simulator-findings.md), fable-log Oct 18–19).

seament settles the question for our regime. It makes about 137k Objective calls per run (we make 110k) and runs at
9.5 evaluations/s against our 7.6. Its checkpoint mean is −0.78 at 60 minutes and −0.92 at 120. With the same budget
and the same simulator, the deep basin is reachable in about an hour.

**Reaching the deep basin early: the main term.** The checkpoints show where the gap opens. Our mean is +0.33 at
15 minutes, −0.05 at 30 and −0.18 at 60. Over the same checkpoints seament goes from −0.04 to −0.47 to −0.78, while
asuka and wzyfromhust are already at −0.87 and −0.86 after 15 minutes using ≤5k Objective calls.

Our runs are still descending at 240 minutes, with all ten best times above 236 minutes. The leaders are flat after
120 minutes. In our own runs the starts are transplanted library donors: their depth was −0.3 to −0.8 on their source
topologies, but after S2fT's 90-step audition they sit at merit +0.04 to +1.3 on the target (phase log of
`r4fr3dff-c10`). The first hour is then spent re-solving the operating point. Earlier work shows that donors matter: they
beat cold starts by 0.66 on 20 fresh topologies ([zero-shot](2026-10-25-zero-shot-result.md)). Swapping in larger libraries
under the same selection changed 4 h results by only about ±0.01 (E1 +0.011, E3 −0.012).

**Class ceiling: a smaller term.** Our deepest designs on the competition template reach −0.82 (Round 4 run 10, fast core)
and −0.83 (Round 3 polish). The leaders' median run is −0.95. 9 of our 10 Round 4 fast-core best designs sit at the
3.5 MW hard-side power limit. The exception is run 9 (2.9 MW, −0.39), which never reached the saturated class.

Across the ten designs, the number of components carrying more than 1 MW tracks depth (r ≈ −0.70; association only, n = 10;
`fused2/r4_power.py`, `data/r4-dff-20261029/power-margins.json`). This matches the [pruning study](2026-10-19-pruning-study.md):
the hard power limit, not optical loss, holds our designs. Our class is power-limited roughly 0.1 short of the leaders.

A rough accounting of the 0.52 gap is about 0.13 from throughput (measured, but not shippable under our reading of the
rules), about 0.1 from the class ceiling, and the rest, about 0.3, from not reaching our own class's depth within the
budget. The last two terms overlap and are estimates from a handful of designs.

## 3. Review of how S2fT picks starts

The relevant code is `fused2/s2ft_base.py` (`transplant`, `library_cap_order`, `run_audition`, `admit`), which is
byte-identical to the submitted package.

- **The transplant is positional.** Donor values go to the parameter with the same grid key. About 93 % of the target's
  keys match a donor exactly even when 12 of 21 cells or ports differ in type, so mismatched cells receive values that
  were solved for a different component or orientation. Structural similarity (`rank_donors`, Hamming distance) is used
  only for the late kick pool, never to choose the starts.
- **The pre-audition cap is set by prior, not by fit.** With more than 203 donors, the cap keeps the highest lock priors
  and breaks ties by raw transplant merit. Raw transplants are almost all infeasible (merit about 1000 plus penalty), so
  in practice the cap follows the priors, and most priors are the 0.2 default.
- **The audition is 90 Adam steps,** and admission ranks by merit with a small prior shift.
- **Diversity is weaker than it looks.** Rotated copies of a donor are distinct topology strings, so the per-topology
  cap of 2 still allows up to 8 starts from one source design.

None of these choices has been tested against a better selector. INIT1 measures what a perfect selector from our
current library would buy.

## 4. Three improvements, ranked by expected gain under the official budget

**1. Better start selection (INIT1, running).** This targets the largest term.
- *Decision-changing check:* replace S2fT's selection with an oracle (the 16 donors that reach the lowest merit after
  1500 Adam steps on the target) and compare 4 h results with S2fT's own selection from the same library, on the same
  topologies and seeds.
  - A large paired gain means selection is a lever. We then fit a cheap predictor on the stage A data and test it on the
    reference simulator.
  - No gain, but much deeper oracle starts, means the main loop rather than the start limits depth.
  - No gain and no deeper starts means the library content is the limit, and the next step is new donor sources.
- *Partial result (10 of 20 topologies):* oracle selection gains −0.12 (CI −0.21 to −0.05), and priors do not predict fit
  ([INIT1 partial](2026-10-31-init1-partial-and-plans.md)).
- *Compute:* about 215 A100-hours on Galvani, about a day of wall-clock. Controls are reused where they exist: on
  Round 3, the e4 (lib-v4) and s2ftx (v1) runs with seeds 2026101701/02. One new lib-v4 control arm covers Round 4.

**2. Discrete skeleton search (DM1, running).** The challenge is over, and this work feeds the follow-up paper,
so the fast solver is allowed in the method itself; we no longer treat it as a rules question.
- *Why the skeleton matters:* our deepest design sits on a bound in almost every coordinate. Reflectivities are at 0 or 1
  apart from a few couplers, masses at 10 g or 200 kg, lengths at 0.1 m or 4 km, and laser powers at 0 or 200 W.
  Squeezers sit near 0 of the allowed 10 dB.
- *Why our optimizer cannot change it:* in S2fT's sigmoid chart a saturated coordinate has no gradient, so Adam cannot
  change the skeleton. Only transplants and kicks can, which is why depth arrives in rare reconfiguration jumps.
- *Decision-changing check:* from our 20 deepest designs, take greedy single flips of one discrete element, each with a
  300-step re-solve. Compare them with an equal number of polish rows at the same cost, over six rounds.
  - Flips beating polish mean a population search over skeletons with fast re-solves is the new method to build.
  - Flips no better than polish mean single flips are too local for co-adapted designs, and the next probes are block
    moves (a whole cell or arm) and skeleton transplants.
- *Compute:* about 20 jobs of up to 3 h each on Galvani A100.
- *Result:* flips match polish on deep designs and finish only unfinished skeletons ([DM1 result](2026-10-30-dm1-result.md)).
- *Follow-ups:* joint block rebuilds (DM2) do no better than flips, and type-matched transplant starts (TS1) are
  worse than positional ones ([DM2/TS1 result](2026-10-31-dm2-ts1-result.md)).

**3. Power-aware structural moves on deep designs.** This targets the ceiling term of roughly 0.1.
- *Decision-changing check:* starting from our deepest power-saturated designs, compare moves that bring one more
  cavity arm up to the 3.5 MW limit (re-routing power through an additional series arm) against equal-cost Adam polish
  on the same designs. Polish alone gained a mean of −0.025 on Round 3.
- *Compute:* about 10–20 GPU-hours on the fast core, or CPU.

## 5. Recommendation

INIT1 and DM1 run side by side on Galvani, and together they separate three explanations:
- the start (INIT1 oracle gain);
- the skeleton search (DM1 flip gain);
- the class ceiling (neither helps, and our designs stay at the power limit).

The goal is a method that reaches about −0.9 with the fast solver, for the follow-up paper. Run item 3 only if both
probes leave our designs at our own ceiling of about −0.82.
