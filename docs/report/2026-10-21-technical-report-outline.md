# Technical report (2–4 pages): first draft outline, October 21, 2026

Purpose (from the organizers' rules, `upstream/README.md`): a confidential 2–4 page report that describes the submitted
method; it is the starting point for each team's section in the joint competition-review paper. So the report leads with
the challenge method and evidence (~3 pages) and closes with one page of post-competition results that point to
follow-up papers. If you prefer the opposite weighting, pages 3–4 below swap roles; the structure stays the same.

Working title: **Donor transplants and committed refinement for constrained interferometer design — and what a faster
exact simulator reveals afterwards**

Draft abstract (~120 words). We describe our Learn2Design 2026 submission (Codabench 629, method S2fT) for finding
feasible low-loss 3×3 UIFO interferometers within four hours. The method transplants solved designs from a library of our
own endpoints (with exact C4 rotations) onto a new topology, auditions them by successive halving, and refines the best in
parallel Adam chains that commit to two lineages and add an annealing clone. All development decisions were taken with
predeclared paired rules. After the competition, an exact sparse backend for differometor (13–21× throughput, verified
against a refined reference and Finesse 3) lets the same method go deeper; designs transfer across 26 frequency bands and
beat the best GraviTune designs on every band. Donor transfer helps where cold-start search rarely finds the good basin.

## Page budget

| § | Section | Pages | Figure / table |
|---|---|---|---|
| 1 | Problem and result | 0.3 | – |
| 2 | Method (S2fT) | 1.1 | Fig. 1 pipeline diagram |
| 3 | How the method was developed (evidence discipline) | 0.6 | Table 1 submission history |
| 4 | Challenge results and lessons | 0.9 | Fig. 2 per-case loss, Table 2 ablations |
| 5 | After the competition | 0.9 | Fig. 3 ours vs GraviTune across bands |
| 6 | Availability, attribution | 0.2 | – |

## 1. Problem and result (0.3 p)
- Task: minimise mean feasible log-sensitivity loss over 10 hidden 3×3 UIFO topologies, 4 h on one H100, all evaluation
  through the dfbench `Objective`.
- Our final submission: Codabench 629 (S2fT-final, SHA 9e811bf0…); final standing [verify with organizers before
  writing a rank]. One-sentence summary of what made it work: donor transplants + committed refinement.

## 2. Method (1.1 p)
Each component one short paragraph with its measured contribution (sources in the fable-log and `docs/research`):
1. **Endpoint library** of our own deep designs (800 entries, 237 topologies, exact C4 quarter turns), keyed by component
   property so any design transplants onto any topology; own-orbit exclusion keeps evaluation leak-free.
2. **Prior-ranked successive-halving audition** (≈ 90 steps) over library transplants plus native starts.
3. **16 Adam chains in sigmoid-logit space**; at progress 0.33 **commit** to the 2 best lineages with fresh moments;
   at 0.75 a **solo + annealing clone** (the S2fT tail rule: clone − leader −0.0068, 12/13 better).
4. Clean-room implementation, fail-closed checks, only the documented Objective lifecycle.
Fig. 1: one-row pipeline (library → transplant → audition → chains → commit → clone).

## 3. How the method was developed (0.6 p)
- Agent-steered research loop with **predeclared decision rules**, paired direct comparisons on identical topologies and
  seeds, CUPED variance reduction; topology and optimizer seeds kept separate.
- Table 1: submission history (N366 → 557 CR-lean+LC16 → 598 S2f → 629 S2fT) with the local paired evidence that
  justified each step. Keep it to the decisions, not the chronology.
- One honest paragraph on what did not help (e.g. more chains, splitting runs) and on the hardware gap (local A100 vs
  official H100).

## 4. Challenge results and lessons (0.9 p)
- Fig. 2: per-case Round 3 loss of the submission (official if available, else our H100 replica −0.419 mean, same
  seeds), with the spread over seeds.
- Table 2: ablations that carry the method (library vs natives, commit, clone).
- Lessons: (i) structure from solved instances matters more than optimizer tweaks; (ii) after the competition we found the
  simulator itself was the bottleneck — the same S2fT on an exact faster backend gains 0.079 per run (−0.419 → −0.497,
  9/10 cases), so throughput is a first-order lever once it changes by a large factor.

## 5. After the competition (0.9 p) — one dense page
- **Fast exact simulator** differometor-fast: grouped component evaluation, static-pattern sparse LU, iterative
  refinement; 13–21× H100 throughput; matches a refined reference to ~1e-10 and **Finesse 3 on all 19 checked designs**
  (loss ≤ 6.3e-5, powers ≤ 1e-10). It exposed two issues in the reference: loss error up to 1.5e-3 at saturated points,
  and no vacuum at open circulator ports, which makes GraviTune's deepest pruned designs unphysical (Finesse agrees).
- **Deep designs across bands** (Fig. 3): our best beats GraviTune's best physical design on **all 26 bands**
  (broadband −0.83 vs −0.41; e.g. 29–166 Hz −0.85 vs −0.18; 4–8 Hz −1.36 vs −1.34) [after the sweep verification lands].
- **Transfer**: broadband donors beat no donors on 30/30 pairs (fresh topologies too), beat 4× compute (24/24), and
  shuffled donors recover < half the gain → the discrete design skeleton transfers. Across fields: synthetic market yes
  (cold-start lock 2 %), quantum-optics graphs no (84 %), photonics and esQueranto pending → transfer gain tracks
  landscape ruggedness.
- **Physics, carefully**: depth is beyond-passive optomechanical gain at the 3.5 MW / 2 kW power caps; designs are
  knife-edge (≈ 3 fm tuning tolerance); a 10 % power margin fixes feasibility at 0.018 cost. Stability and realistic
  noise are under analysis — state them as open.

## 6. Availability and attribution (0.2 p)
Code, designs and verification rows (private repository, public release planned); differometor-fast (MIT); credit to
Imbernoulli's parallel Adam submission (MIT) as in `technical_report/sections/attribution.tex`; organizers' simulator.

## Before writing
- Confirm the final standing and the official Round 3 numbers for 629.
- Wait for: sweep verification (verall), stability analysis, GraviTune-optimizer baseline — they change § 5 wording.
- Replace the current `main.tex` (Oct 6 draft, 5 pages) rather than editing it; keep `attribution.tex`.
