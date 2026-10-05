# Evidence map and scope boundary

Interpret "since last round submission" first as N366 submitted September 30
02:51 Berlin. Include work begun before then but completed afterward; distinguish
pre-submission comparator context from newly obtained evidence. Explicitly report
this temporal boundary. The prior S213 round remains background where needed.

## Core retained panels

1. **Round 3 original and F3 supplement:**
   docs/research/2026-09-30-round3-original-results.md and
   docs/research/2026-09-30-round3-final-results.md. Compare initial N/R/S on
   matching F1/F2 only; F3 has N/R and was added later. Trace report links into
   run_data/round3-preparation-20260929; retain exact executed-source lineage.
2. **N/R second-seed repeats:**
   docs/research/2026-09-30-round3-repeat-final-results.md;
   run_data/round3-repeat-20260930/retention-closed.json and analysis/final/.
   F1/F3 repeats are seeds, not new topology breadth. N wins both repeats;
   effect size shrinks. Reconstruct topology-weighted means rather than pooling
   five paired runs as five independent cases. No S repeat exists.
3. **N/NR overnight plus zero-GPU prospective forecasting:**
   docs/research/overnight-20260930/final-results.md;
   run_data/overnight-20260930/paired-report/ and frozen retained snapshot links.
   Six full endpoints, O1/O2/O3; mean N .1747830929, NR .1843686377.
   Omitting O2 reverses the mean. Nine forecast cells are three cutoffs on
   three bases; prospective continuation forecasts are not intervention labels.
   O2 had zero recent gain at two hours, then gained .1706577155 by four.
   Preserve the qualification failure and exact corrected-source lineage.
4. **Final four lanes, including failed SG and interrupted R2:**
   docs/research/final-round-20261001/four-base-results.md, sg-failure.md,
   r2-failure.md and final-results.md;
   run_data/final-four-20261001/frozen-v2/results/ and its closure receipts.
   Four complete N/B base pairs, one separate J1 N repeat; two SG J1 failures.
   Original SG J2–J4 and both J2 repeats never started. No failed prefix is an
   endpoint. Source: 83d4bfdcf25162d4de1dc16e8b18b8b6fca4ca6c24e3bc29a7e66cbdc6d5395e.
5. **Failure-informed repaired SGR, separate amendment:**
   run_data/final-four-sgr-20261001/frozen/results/ and
   docs/research/final-round-20261001/final-results.md.
   Common J2/J3/J4 means N .2427378792, B .3157857211, SGR .2247667948.
   SGR wins two of three; every single-base omission preserves mean ordering.
   No geometry proposal was accepted. J3 exercised unsafe-candidate rejection;
   J3/J4 feasible trials worsened sensitivity. SGR CPU differs from N/B.
   Source: ce2b229ecad53b071562812b9da36f92b2251263ed915c86446b8f9af01787b7.

## Most recent complete raw closure

Combined: run_data/final-four-sgr-20261001/retention-closed-20261002T021319.832130Z.json
(551 hashed retained files, including failures, control and runtime).
Paired analysis: run_data/final-four-sgr-20261001/analysis/J2-J4-complete-20261002T021319.832130Z.json.
Curves: run_data/final-four-sgr-20261001/analysis/complete-curves-20261002-v3.json.
Audit: run_data/final-four-sgr-20261001/verification/20261002T022418.008453Z/audit.json
(2,058 tests passed, three warnings; artifact, doctor, graph, compile valid).
Source-bound receipts outrank prose. Hash-check data actually used. Reproduce
endpoints with each own frozen validator without new Objective evaluations.

## Background and coverage discipline

Read dated September 30 and October 1 persona reports in
 docs/research/review-20260930/ and docs/research/final-round-20261001/.
Use coverage-snapshot.json and the catalog for targeted older context. Earlier
R selection, Q derivative/finite-scale failures, P/Q refinement and breadth
policies matter where they shaped an expectation; do not redo the entire history.
Report every panel/arm as inspected raw, report-derived, failed, unstarted or
unavailable. "All data" requires an inventory; it does not justify claiming every
sample was manually read. Keep signed loss (including negatives), feasibility,
full horizon, topology weights and missing coverage correct in every plot.
