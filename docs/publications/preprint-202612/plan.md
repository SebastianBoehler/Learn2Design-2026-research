# December 2026 preprint: working plan (exploration, not a decision)

**Owner decision 2026-12-11:** no preprint text and no draft rewrites until the VALLEY replication, the speed
comparison and the push-further experiments are in. Length, structure and content are decided after the data.
The ledger's eight mismatches and three stale items (`claim-ledger.md`) are applied at that rewrite, not before.

**Owner decision 2026-12-14 (gate after b210–b213):** the Fable start program at 4 h (b210 against b177/b204)
and K3 branching (b211 against b177; b212 against b213) decide the next step. If either shows a paired gain on
c3–c10 that is clear against its uncertainty and points to a further lever (for example the 192-lane branch gaining
more than the 768-lane one, or the program's gain holding on held-out cases), we spend about one more day pushing
it. Otherwise the challenge work closes and the preprint starts. The preprint is a refined follow-up to the
technical report submitted to the organizers. It covers the post-deadline results: the VALLEY-inspired step on our
fast solver (replication, speed), donor-free transferable global search (start laws, agent-written starts and
programs, branching), and what these runs show about the landscape. The readout reports effect sizes with
uncertainty; the go/no-go is read from them together with the owner, not from a fixed cutoff.

Owner request 2026-12-11: an arXiv preprint around our contribution; VALLEY (Ament, arXiv:2612.12932, first place)
as related work; a paired pilot of {Adam, VALLEY-inspired} × {reference evaluator, difo}; ML Cloud (Galvani,
Ferranti) authorized for the pilot. Four hours on held-out topologies only if the pilot justifies it.

## Fixed facts

- Official result, unchanged: Codabench #629, rank 13 of 110, mean feasible loss −0.418 (receipts: claim ledger).
- The original competition report (`technical_report/submission-20261104/`) is preserved as submitted in git history
  (commit `3869c68e9`); it was retired from the tree on 2026-12-11.
- VALLEY code and its refined donor library are not public (`related/README.md`). Our implementation is
  VALLEY-inspired, rebuilt from §3 of the paper; we compare against it, never against "VALLEY" itself.
- Cluster engine: differometor_fast 0.1.0 (GS1-G tree, Ferranti `lab/dff`). Public difo is 0.2.0; the preprint
  names the version timed and states parity between them.

## The question the pilot answers

Does a faster exact evaluator buy more depth under a curvature-aware optimizer than under Adam? Our earlier
post-hoc result (Adam-family S2fT: faster core closes about a quarter of the gap) was measured with one optimizer.
The interaction (speed × step) is the candidate main result; the 2×2 contrast is
(VALLEY·difo − VALLEY·ref) − (Adam·difo − Adam·ref), paired by topology, start pool and optimizer seed.

VALLEY's halving points are absolute query counts, so a 1-h run is a prefix of a 4-h run (not a compressed run):
its 15-min and 1-h reads are honest early reads of the 4-h method on the same hardware.

## Stages

0. Local: unit tests; parity of loss, gradient (same y-coordinates) and feasibility between reference and difo;
   10- vs 50-frequency rank agreement; CPU smoke. Independent Opus/Fable review of the implementation against §3.
1. Pilot (Ferranti H100, 1 h): 3 development topologies × 4 arms × 1 draw ≈ 12 H100-h. Read: crashes, time split
   (evaluator / optimizer linear algebra / compile), queries per hour per arm, best feasible vs time and vs queries,
   all endpoints rescored on the reference 50-frequency evaluator.
2. Decisive (only if stage 1 is clean): ≥ 10 development topologies × 4 arms, 4 h (each run gives 15 min, 1 h,
   4 h). Noise σ ≈ 0.078 per topology pair (1,200 s): 10 pairs resolve about 0.05 at 2 SE.
3. Held-out (proposal only): the 10 official Round 4 topologies and seeds, VALLEY-inspired on difo vs reference,
   two draws; compared with the official leaderboard rows (−0.935 first place) as context, not as a paired control.

## Revisions after the independent critique (`critique.md`, 2026-12-11)

- Allocation must be declared before running: VALLEY's schedule is fixed in queries, so on a faster evaluator it
  finishes its cascade early. Arms on difo: `same` (paper schedule; spare queries go to the finalists = depth) and
  `wide` (lanes and halving points scaled by the measured speed ratio = breadth). Optimizer linear algebra
  (per-step eigen-update) is charged on the clock, never subtracted.
- Query-indexed reading first: if reference and difo give equivalent trajectories on replayed trial sequences, the
  evaluator factor reduces to a budget factor; then wall time = queries ÷ measured H100 throughput per arm.
- Two cheap checks that can change the physics story (run before the 4-h stage):
  (a) VALLEY-inspired polish from our ten deepest Round-4 endpoints for 150 min, rescored on the reference
  evaluator. If it goes well below −0.82, "the power-limited family's floor" is an Adam limit, not physics.
  (b) Roughness: scatter of the loss at deep points (±1e-12 perturbations) under the reference vs difo. If the
  reference scatter is much larger, VALLEY's roughness rule partly compensates for the reference's accuracy defect.
- Report minutes-to-reach a fixed loss (e.g. −0.9) beside the 4-h value: speed may matter at 30–60 min and not at 4 h.
- Wording: "the gap is set early" holds for 2nd/3rd place, not for first place (−0.07 at 15 min on VALLEY's 50-topology curve,
  −0.04 on the official ten-case checkpoints; lead built after about 2 h). "Speed is not the main lever" is scoped to our Adam-based method at 4 h.

## Outputs

- `claim-ledger.md/.json`: every number → raw receipt → code (Codex audit).
- `critique.md`: novelty, controls, manuscript (independent Claude review).
- Implementation: `lab/valley/` with tests in `lab/tests/test_valley_*.py`.
