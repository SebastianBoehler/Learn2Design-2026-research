# Round 2 basin screen — implementation specification

Status: local design, not launch-ready preregistration. Twelve science GPU-hours
already reserved in `lab/round2.json`; no extra allowance and no launch while
EXP-082 and EXP-083 occupy both slots. Freeze exact seeds/source/runtime before use.

## Question and comparison

Does corpus-based proposal improve feasible basin quality compared with equally
funded independent random starts, and does either beat submission 48 at one hour?
Four fresh topology groups, three arms each, 60 scored minutes per arm: 12 hours.
Use one optimizer seed per topology and rotate arm order across groups. These
are four independent groups, not twelve independent observations.

- Control: byte-identical submission 48, uninterrupted 60 minutes.
- Random proposals: four independent random starts, eight minutes refinement
  each; continue the best feasible chain with its full Adam state for 28 minutes.
- Corpus proposals: same four-chain screen/continuation schedule, but starts
  derived from four lineage-diverse corpus donors using exact documented roles.

Chain selection is fixed in `lab/basin_selection.py`: prefer the smallest
feasible archive loss; if all four have none, select the smallest finite loss
and explicitly record that the entire screen was infeasible. Ties use chain
index. No finite evaluation is an error. Continue the selected chain's current
parameters and full optimizer state; do not restore archive parameters into a
state belonging to another point. Its archive remains eligible for final score.

## Proposal contract to implement and test

Use the already audited negative-loss corpus and its full metadata fingerprint.
Selection uses public instance context only. No target result-producing evaluation
before logging. Do not use private evaluator internals.

Resolve ancestry first; three large families are not hundreds of independent
sources. Freeze a deterministic donor shortlist with different recorded roots
where available, and report root IDs. Rank compatibility using exact documented
component/property roles; matching vector length or stripped coordinate digits
alone is insufficient. Preserve the donor's joint parameter vector on matched
roles rather than averaging all donors into one static prior.

Map matched roles in normalized bounded coordinates, with audited boundary
correction through `lab.corpus_bounds.prepare_bounded_donor`. Retain the paired
random proposal's coordinates where no role matches, and report matched fraction.
Reject ambiguous role correspondences instead of silently picking one. Test an
identity transplant, changed bounds, unmatched roles and duplicate-role rejection.
Do not claim a donor is currently feasible from its stored loss.

The random arm uses the same underlying four seeded random draws as the corpus
arm. Only the mapped subset differs. Keep proposal seeds distinct from topology
and optimization seeds. Persist proposal/source/base fingerprints and full state
for the selected continuation, including its feasible archive and optimizer state.

## Decision and limits

Report all three pairwise differences by topology, feasible evaluations, screening
and continuation bests, selected donor/root, matched fraction, and time to best.
No pooling chains as independent topologies. Retain exact worst harm and complete
failure rows. A benefit over random screening without a benefit over submission
48 is evidence about proposals, not a candidate to promote.

This short screen is for mechanism selection. Any candidate still needs the
reserved untouched four-hour confirmation. Do not combine with EXP-082 curvature
until a separate tested composition fits the deadline and existing budget.

## Local implementation checkpoint

`lab/corpus_bounds.py` and `lab/corpus_transfer.py` implement audited boundary
correction and exact-role mapping; ten focused tests pass. The full real-donor
identity-transfer check passed for all 823 donors via `run_data/round2/build_donor_artifact.py`.
The completed `donor_artifact.json` SHA256 is
`fb23ff0c9d8de63aa4b8be4e32d2f02072673d4102e4a1956e236509887555e5`;
this artifact records ancestry and evaluator source hashes, not current feasibility.

`lab/corpus_selection.py` now chooses four distinct roots deterministically:
coverage first, then max-min RMS separation on shared mapped coordinates, then
stored loss and hash as tie-breaks. Fewer than four compatible roots is an
explicit failure. Selection has three focused tests and a real-artifact smoke
check; target screening and continuation are still to be implemented.

`lab/basin_optimizer.py` implements the fixed 4 x 8-minute screen plus
28-minute continuation with full Adam state. Split continuation matches an
uninterrupted reference in its focused test. A launch adapter, exact seeds,
source freeze, raw-row persistence and prospective runtime checks remain.

The scientific matrix is now specified in `lab/experiments/exp084/`: four
groups (340–343), three arms, distinct optimizer/proposal seeds. No job has
launched. Worker, validation, source freeze and operational gates remain.
