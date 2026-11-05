# Fable thread log (October 11)

- 12:05 Berlin: launched second optimizer seed (2026101202) for the paired fresh-7 cohort
  (`default_rng(20261012)` topologies): SPRINGFIRST v2 deployment `fr2v2s2-863cd412`
  (infra gate 2956438 COMPLETED 0:0; workers 2956444–2956450) and MAL5-new deployment
  `fr2m5s2-9ad6df23` (infra gate 2956439 COMPLETED 0:0; workers 2956452–2956458).
  Authority: Oct 11 handoff ("fill free capacity"; two seeds before calling a jump).
  Two started immediately (free slots), 12 queued on QOSMaxJobsPerUserLimit and start as the
  12:35/13:30 slots free. Job manifests: `fr2v2s2-jobs.json`, `fr2m5s2-jobs.json`.
- Decision-changing check for this launch: if v2 − MAL5-new on the two-seed fresh-7 cohort is
  ≤ −0.10 (and the R3 two-seed contrast stays ≤ −0.10), v2 becomes the safety-net candidate;
  if |Δ| < 0.05, MAL5-new/MAL4-old stay the safety net and v2 is only a start-generation lesson.
- 12:45 Berlin: offline checks on the deepest design (T460626202, −0.566): squeezers at 0 dB
  change nothing (−0.566); turning off lasers other than B02 kills the power (+10.8, 0 MW), so
  the ring is pumped through the 0.69 MW mr13|m14 leg (laser 14) and others, not the 200 W
  laser 02; single-element ablation (`review-fable/ablation-T460626202.json`): ~20 mirrors are
  critical as walls/corridors/couplers (e.g. ml21 R→1: +25; mb21 R→1: +3.9; m24 R→0: +4.1),
  the light pair m41|mb31 is worth 0.16 (m→200 kg: −0.402), masses elsewhere irrelevant.
  Keeping only the hot ring + readout and neutralising the rest gives +3.4…+22: the design is a
  grid-wide coupled multi-cavity network, not an isolable ring. Hand construction of this class
  is impractical before Oct 15; transfer + optimisation remains the route.
- 12:50: frozen `m5r3long-708ba2f0` (MAL5-new, 10 official R3 seed pairs, budget 28,800 s,
  wall 08:30) per the statistician's review; remote mkdir failed: the MFA-backed SSH master
  expired. Terminal tab "galvani MFA refresh" opened for the human; retention of sf2s2 (v2
  seed 2, R3) and this launch wait on it. Decision-changing check for the 8 h runs: mean ≤ −0.45
  on R3 → our class reaches rank-1 depth given time, so focus on lock time/capture; ≈ −0.3 →
  the class ceiling binds and only class work can close the gap.
- 13:05 Berlin: SSH re-authenticated by the human. `m5r3long-708ba2f0` dispatched: infra gate
  2956495 COMPLETED 0:0; ten MAL5-new science workers, official R3 seed pairs, budget 28,800 s,
  wall 08:30 (registered via the supervisor; they queue behind the 12 pending fr2 seed-2 jobs
  and start as the 13:30/14:20/15:40 slots free). Calibration from the official CSVs: our N
  package made 128k–147k evaluations per 4 h on the official H100 versus 120k–135k for MAL5-new
  on our A100s, so the official clock is only ≈10% faster; A100 results transfer almost
  directly and the 8 h runs measure the asymptote, not an H100 proxy.
- 14:40 Berlin: gap decomposition (`gapdecomp/REPORT.md`, 418 endpoints): best-of-all-our-runs
  per R3 case −0.332 (gap +0.208 to rank 1; cases 1/4/8/9 carry +0.31…+0.46, cases 2/5/10 are
  within 0.03). Per band, deep designs beat Voyager everywhere but least at 20–60 Hz; shallow
  designs lose at 20–200 Hz (51% of the best-vs-median deficit with 40% of the points); our
  bests on cases 8/9 are +0.46/+0.75 at 20–60 Hz while −0.5…−0.7 above 200 Hz.
  Noise decomposition (`review-fable/noise-decomposition.jsonl`, sensitivity =
  sqrt(q² + (4e-9·A)² + (1e-8·f·F)²)/S): quantum noise is ≥85% of the noise power in every band
  of every design checked (case 8 at 20–60 Hz: 60% quantum, 30% amplitude; quantum-only band
  value still +0.32). The low-frequency deficit is radiation-pressure back-action, not laser
  technical noise. The one design with strong low-f performance (R3 case 2, v2, −0.71 at
  20–60 Hz) shows the class can do it.
- 15:00 Berlin: candidate builds and gates (all frozen, uploaded, infra gates queued behind the
  15:40 slots). Dispatch order intended: fork2 (16 × 2100 s) and malCq (8 × 2100 s) first,
  then malA/malB stage-1 (25 × 4 h each); the A/B dispatch chain was stopped and is re-run by
  hand after malCq dispatches.
  * fork2 `fork2-5601f139` (package 8166e27f…): penalty-continuation kill gates from the
    retained MAL5-new chain states at +40 and 120 min on the primary eight topologies; arms
    control / pen0_100 / pen0_50 / relu (custom `value_function_aux` loop, every evaluation
    logged with aux). Go: an arm lowers the median chain by ≥0.10 or creates new locks (<0)
    in plateau chains on ≥3/8 topologies where control does not.
  * malA `malA-e24bb18c` (cf277dee…): MAL5-new with ma5_seconds 3600→1800. No-harm gate
    (mean Δ ≤ +0.05 vs frozen paired MAL5-new, ≥12/25 wins) → safety-net package.
  * malB `malB-a886e344` (b2127c63…): A + select_fracs (0.65, 0.85) + per-chain post-lock LR
    cut (tr_window_prog 0.03, tr_shrink 0.7, tr_grow 1.0, tr_lo 0.2). Δ ≤ −0.10 on the 15
    fresh topologies → stage 2.
  * malC `malC-lib` (1e3d0088…): A + library-majority admission (14 library slots, ≤2 per
    donor topology, 2 natives; no corpus/near candidates; ma5 off) + library-sourced kicks.
    Motivation: lock accounting — 35/59 library-origin slots lock vs 3/218 corpus, 2/114
    native, 1/368 kick donors, yet MAL5-new admits ≈2 library slots per run. Screen `malCq`
    (R3 cases 1–5 + 3 fresh, 2100 s): admission ≤30 min with 14 library slots and ≥2/8 locks
    by 35 min → stage 1 on the 25-topology cohort.
  * Noise decomposition and gap decomposition (see 14:40) are summarised in
    `review-fable/synthesis-draft2.md`.
  * Local CPU was overloaded (load 33/14): the two case-8 LF probes were killed; the case-9
    pair and the fork2 CPU smoke continue.
- 15:30 Berlin: two-seed Round 3 readout (`paired-r3-two-seed-1530.md`): MAL5-new −0.170, v2
  −0.248, v2−MAL5 −0.079 (SE 0.051, 7/10); v2 seed 2 missed cases 2/5/10. No upload change.
- 15:30 Berlin: **infrastructure failure, preserved, not replaced.** v2 8 h job `sf2r3l-03`
  (2956684, R3 case 3) was released at 12:21 UTC and then CANCELLED at 0:00 elapsed: the held
  `srun` client died with "Zero Bytes were transmitted or received" (srun-client.stderr), so
  Slurm dropped the allocation. Terminal record retained (`individual-terminal.json`,
  result_sha256 null). The v2 8 h arm therefore has 9/10 cases; a replacement needs the human's
  explicit OK (ML Cloud contract: no automatic replacement runs).
- 15:40 Berlin: staging of malCq-028abaf3, malA-e24bb18c, malB-a886e344 failed in
  `validate_manifest` ("unsafe package member"): my zips carried an `assets/` directory entry
  (the frozen packages have none). Gates 2956732/2956719/2956724 completed 0:0; no worker was
  registered; these three deployments stay as failed-staging records. The fork2-5601f139
  deployment has the same defect (its gate 2956711 completed; dispatch chain stopped). All
  four zips rebuilt without directory entries; fresh deployments follow.
- 15:50 Berlin: fresh-7 cohort (`default_rng(20261012)`, seed 2026101201), paired v2 − MAL5-new:
  −0.127 (SE 0.097, 6/7; one +0.238 miss on T1026914109). Cohort summary so far: R3 two-seed
  −0.079 (10), fresh-7 s1 −0.127 (7), fresh-8 (Oct 11 morning) −0.065 (8), primaries +0.087 (4);
  v2 leads by ≈0.05–0.1 with heavy-tailed misses on both sides; second fresh-7 seeds land ≈17:50.
- 15:55 Berlin: LF-reweighting probe on the case 9 best (lr 0.02 Adam, fresh moments, 191
  steps, CPU): both arms left the saved optimum and never beat it (true-loss arm drifted to
  −0.16, 20–200 Hz-weighted arm to −0.22 with the low band improving 0.26→0.13 at no high-band
  cost). Inconclusive for the mechanism, negative for "reweighting finds a nearby better basin";
  consistent with the physics review that the low-frequency deficit is a readout-structure
  problem, not a landscape-weighting problem. Dropped (`lfprobe/`). Per-frequency sensitivities
  are not exposed through the Objective aux anyway, so a reweighted objective is not a legal
  submission lever.
- 15:51 Berlin: fresh deployments dispatched after the zip fix: C screen `malCq-600fe427`
  (8 × 2100 s; 3 running), A `malA-50ae3f59` (25 × 4 h), B `malB-8760d981` (25 × 4 h); fork2
  `fork2-21145bc0` gate done, dispatch waits on the CPU smoke. Queue: 36 running, 55 pending.
- 16:00 Berlin: human authorized the replacement ("Also relaunch the failure that's ok").
  One fresh identity `sf2r3l03r` (v2, R3 case 3 seed pair, 28,800 s) is being gated and
  dispatched; the cancelled attempt 2956684 stays preserved under `sf2r3long-77f58bb6`.
- 16:05 Berlin: detuned output-cavity readout scan on the deep design T460626202 (150 variants:
  m20_ml21 0.2 m/4 km × m20 R {0.3,0.5,0.7} × m20 tuning ±10/30° × homodyne angle ±30/60°):
  no variant beats the base −0.566 (best −0.418). Negative for the deep design, as expected
  (it has no low-frequency deficit); the decisive scan is on the low-frequency-weak case 9
  design (`readout-case9-scan.log`, running).
- 16:10 Berlin: readout-mirror scan on the case 9 best (m10 R {0.9996,0.9,0.7,0.5,0.3} ×
  tuning {0,±10,±30,+90}° × m10_ml11 {0.1, 100, 4000 m}; D readout, no homodyne angle): no
  variant beats the base −0.263 (20–60 Hz stays +0.81; every change worsens). Single-mirror
  readout surgery does not create the frequency-dependent readout; like the third arm, it is a
  joint re-lock / constructor problem, not an offline one-step gain. Both readout scans are
  negative at this level; the low-frequency lever stays a search-side question.
- 16:15 Berlin: arm-count census (`review-fable/arm-census.{json,log}`, 75 designs: library
  entries ≤ +0.05 and retained endpoints ≤ −0.15): corr(loss, legs > 3 MW) = −0.12,
  corr(loss, series pairs on a dbs) = +0.06; mean loss by legs > 3 MW: 0 → −0.23 (n=6),
  1 → −0.28 (6), 2 → −0.23 (49), 3 → −0.31 (14). Arm count explains little of the depth
  variance in our population; the 1/N² shot-noise argument is not visible across endpoints, so
  "third arm" is not a population-level lever by itself (operating point / readout dominate).
  The plan's census gate therefore does NOT fire: no re-ranking of donors by arm count.
- 16:21 Berlin: fork2 CPU smoke passed (4 arms + state line, 65 logged evaluations, custom
  `value_function_aux` arms compiled and logged with aux); `fork2-21145bc0` dispatched: 16 ×
  2100 s probes (8 primary topologies × states at +40 min and 120 min). They queue behind the
  49 pending A/B science jobs (age priority) unless the human allows a Nice adjustment.
- 16:30 Berlin: **candidate C screen, first 3/8 (R3 cases 1–3, 2100 s):** admission completed
  in 943/943/1022 s (MAL5-new on the same cases: 1593–3605 s) with 14 library slots from 12/9/10
  donor topologies and 2 natives; best feasible at 35 min −0.041 / +0.350 / −0.086 (two below 0;
  MAL5-new's lock-by-35 rate is ≈0.2). The only "fail" line is the known benign native screen
  OOM fallback (excluded by `_mechanism_failures`). Screen gate (≥2/8 locks) met early → C stage 1
  (`malC`, same 25-topology cohort as A/B) is being gated and dispatched; remaining 5 screens
  read out ≈17:30. Readout: `.journal/day-review-20261011/malCq/` retained via retain_gapfill.
- 17:10 Berlin: **candidate C screen complete, 8/8 COMPLETED.** Best feasible at 35 min, C vs
  MAL5-new (same topology/optimizer seed, retained seed-1 runs): R3-1 −0.041 vs +0.095;
  R3-2 +0.350 vs +0.465; R3-3 −0.086 vs +0.405; R3-4 +0.029 vs +0.203; R3-5 −0.312 vs −0.112;
  T1026914109 −0.148 vs −0.129; T1311211840 +0.357 vs +0.434; T1818015127 −0.007 vs +0.443.
  Locks (<0) by 35 min: **5/8 vs 2/8**; C better on 8/8; means +0.018 vs +0.226 (Δ −0.21).
  Admission 935–1045 s with 14 library slots from 9–12 donor topologies in every run.
  Screen gate passed (rule ≥2/8). Caveat: 35-min values are kill-gate evidence only; the
  4 h stage 1 (`malC`, 25 topologies, queued behind A/B) decides. Retained under
  `deployments/day-review-20261011-malCq-600fe427/retained/`.
- 17:35 Berlin: **fresh-7 cohort, two seeds per arm: v2 −0.237 vs MAL5-new −0.098, v2−MAL5
  −0.126 (SE 0.085, 5/7).** With the R3 two-seed contrast (−0.079, SE 0.051, 7/10) the pooled
  two-seed estimate over 17 topologies is ≈ −0.10 for v2. By the statistician's predeclared
  safety-net rule (Δ ≤ 0 and ≥50% wins on outcome-blind topologies) v2 is the current
  safety-net candidate over MAL5-new; candidates A/B/C must now be read against v2 as well.
- 19:20 Berlin: external review (Claude Science, `external/claude-science-optical-spring-review.md`)
  compared with our measurements. Agrees: ponderomotive light-mirror cavity, PRX 2025 lineage,
  speed-meter-like flat low-frequency response, squeezing insensitivity (ours is measured: 20 dB
  changes <1e-6). Contradicted: it models the light pair as a *detuned* optical spring
  (K0 ∝ δ) and proposes a zero-detuning control; our pair is resonant to 1e-4° and ±0.03°
  detuning costs +1.1…+2.0 (its K0 formula gives zero at δ=0, so the active mechanism is
  ponderomotive quadrature rotation, not rigidity). Its seeding experiment (set m, T, δ, P of the
  short cavity, keep the rest nominal) is the SPRINGFIRST v1 / motif-injection pattern that
  already failed here (coupled network, ~20 critical mirrors). Simulator answers: 50 log-spaced
  points (40% below 200 Hz); quantum + laser amplitude/frequency noise only, no thermal noise
  (hence 0.1 m cavities are legal); R ∈ [1e-12, 1], loss 5e-6; independent tunings; lasers have
  power only; stability is not scored. Kept from it: f_s ∝ √(P_c/m) as the coordinate for
  audition children of locked chains; the sloshing-rate descriptor for donors.
- 21:50 Berlin: candidate A stage 1, first 11/25 retained (10 R3 + 1 fresh): A − MAL5-new on
  identical seeds −0.003 (SE 0.011, 4/11); per case within ±0.08, mostly within 0.01. The
  audition-cap change is harmless and worthless (no-harm gate passed; no gain). A − v2 +0.129
  (SE 0.088, 4/11). Remaining 14 A runs end ≈01:45; full readout then.
- 22:35 Berlin: **MAL5-new 8 h asymptote (10 official R3 seed pairs, budget 28,800 s, all
  COMPLETED; curves pulled from the cluster, histories retaining):** means 4 h-baseline
  (2 seeds) −0.170 | 8 h-run at 4 h −0.142 | at 6 h −0.193 | at 8 h −0.234 | rank 1 −0.540.
  Per case at 8 h: 1 −0.260, 2 −0.655 (beats rank 1's −0.544), 3 −0.200, 4 −0.080, 5 −0.330,
  6 −0.294, 7 −0.230, 8 −0.069, 9 −0.006, 10 −0.219; bests at 374–480 min (anneal to deadline).
  Reading: doubling time buys ≈0.06–0.09 on the mean; it deepens runs that already locked
  (case 2: −0.37 → −0.66) and does nothing for the never-locking topologies (4, 8, 9 stay
  ≈0). The predeclared gate fires on the **class/coverage-limited** side (≪ −0.45): the
  binding problem is finding the deep basin at all on hard topologies, not refinement time.
  Supports start-generation work (C) and says library coverage, not budget, is the ceiling.
- 22:40 Berlin: v2 8 h, first two cases (curves pulled): case 1 −0.065 at 4 h → −0.498 at
  8 h (rank 1 −0.618); case 2 −0.439 at 4 h → −0.556 at 8 h (beats rank 1's −0.544). v2's
  stretched schedule (lock phase 0.1·T, halving at 0.2·T) deepens far more with time than
  MAL5-new's; remaining 7 cases ≈23:40.
- 23:40 Berlin: **fork2 probes produced nothing.** All 16 `fk2-*` jobs (2956887–2956902) sat in
  the queue from 16:21 (age priority behind A/B), started 23:33–23:35 and COMPLETED in 3–10 s:
  the qualification manifest's `latest_start_utc` was staging time + 4 h (20:21), so the worker
  skipped them by design. Lesson: qualification-kind windows must cover the expected queue
  residence; `fork2_deploy.py` now uses +36 h. Re-deploying fork2 with a fresh identity. The
  C stage-1 gate (2956928) completed at 23:35 and its 25 workers are dispatching; the case-3
  replacement (2958280) is running.
- 23:40 Berlin: C stage 1 `malC-113c695e` dispatched: 3 running, 22 queued (take A's slots at
  ≈01:45 and B's at ≈03:45; readout ≈08:00). fork2 re-deployment with a 36 h start window is
  gating behind C. Overnight readouts armed: v2 8 h (9 cases) ≈23:45, full A ≈01:45, B ≈03:45,
  fork2 ≈04:45, C ≈08:00, case-3 replacement ≈07:40.
- 23:55 Berlin: **v2 8 h asymptote, 9/10 official R3 cases (case 3 replacement running):**
  4 h-baseline (2 seeds) −0.231 | 8 h-run at 4 h −0.227 | at 8 h **−0.363** | rank 1 on the same
  cases −0.534. Per case at 8 h: 1 −0.498, 2 −0.556 (> rank 1), 4 −0.117, 5 −0.182, 6 −0.619
  (> rank 1), 7 −0.441, 8 −0.333, 9 −0.339, 10 −0.183. v2 gains −0.136 from doubling (MAL5-new
  −0.092), and runs that were stuck at 4 h locked later (case 1 −0.065 → −0.498, case 8 −0.064
  → −0.333): with v2's schedule stretched (lock phase 48 min, halving at 96 min) more
  chain-hours in the search state buy more locks, consistent with the flat lock hazard. Reading:
  for v2 the ceiling is partly search time inside 4 h, i.e. capture rate; the lever is more
  lock-capable chain-hours before the deadline (C's 14 library slots; a v2 variant with more
  library-routed starts and a longer lock phase), not refinement.
- 00:10 Berlin (Oct 12): built `malC2-lib203` = C with the library refreshed (166 → 203 entries,
  79 topologies; +37 endpoints < −0.3 from the Oct 10–11 campaigns incl. the 8 h designs).
  Not deployed yet: its screen/stage goes into the slots that free after C's stage 1 (~08:00),
  conditional on C's stage-1 reading. Library growth is the coverage lever the 8 h asymptotes
  point at (never-locking topologies need donors that lock there).
- 02:22 Berlin (Oct 12): fork2 re-deployment `fork2-8183900c` dispatched (window to Oct 13
  12:22 UTC): 5 running, 11 queued. C stage 1: all 25 running since ≈01:45 (readout ≈06:00).
  B: 20 finished, 5 running (readout ≈03:45). Replacement case 3 running (≈07:40).
- 02:40 Berlin (Oct 12): **candidate A stage 1 complete (24 paired runs, pulled from the cluster):**
  A − MAL5-new −0.030 (SE 0.020, 10/24); fresh 15-topology subset −0.047 (6/14); A − v2 +0.099
  (SE 0.047, 7/24). The audition cap is a harmless, marginal change; v2 stays ≈0.1 ahead of the
  MAL5 family. Locks by 35 min: see readout (`scratchpad/malA-rows.jsonl`).
- 03:30 Berlin (Oct 12): **fork2 penalty-continuation kill gates: negative, all arms.** From the
  retained MAL5-new chain states at +40 min and 120 min on the primary eight topologies, 200
  steps each: pen0_100 (no power penalty for 100 steps, then true loss) Δmedian +0.027 / +0.017,
  pen0_50 +0.019 / +0.011, relu (unsquashed penalty) +0.001 / +0.007; median ≤ −0.10 on 0/8 in
  every arm; new locks 0. Rank 2's flat-then-floor curve is not a power-penalty continuation of
  this kind; the plateau is not held by the constraint handling. Retained under
  `deployments/day-review-20261011-fork2-8183900c/retained/`. Door closed (B4).
- 03:35 Berlin (Oct 12): C2 screen (`malC2q`, 8 × 2100 s, same cases as C's screen) deploying
  into the freed slots (29 running: 25 C, 3 B, 1 replacement). Readout vs C's screen follows
  automatically; decision rule in the jobs authority (≥ C's 5/8 locks, admission ≤ 20 min).
- 03:55 Berlin (Oct 12): **candidate B stage 1 complete (25 paired):** B − MAL5-new −0.014
  (SE 0.022, 14/25); fresh 15 −0.028 (9/15); B − v2 +0.110 (SE 0.045, 8/25); B mean −0.098;
  locks by 35 min 7/25. Later selection (0.65/0.85) plus the post-lock LR cut does not move the
  mean: stage-1 rule (Δ ≤ −0.10 on fresh) fails → **B dropped**. A and B both ≈ MAL5-new; the
  MAL5 family's knobs are exhausted; v2 stays ≈0.1 ahead; C decides at ≈06:00.
- 04:20 Berlin (Oct 12): **C2 screen (library 203) complete:** locks by 35 min 6/8 (C 5/8,
  MAL5-new 2/8); per case within ±0.03 of C; admission 1003–1141 s. Rule met → C2 stage 1 on the
  committed 25-topology cohort launches into the 10 free slots now (rest at ≈06:00 when C ends),
  giving a paired C vs C2 (library refresh) comparison plus C2 vs MAL5-new/v2.
- 04:30 Berlin (Oct 12): built candidate D `sf2D-L12` (v2 with 12 library-routed + 4 constructed
  starts, lock phase 0.15·T ≤ 2400 s, halving at +0.15·T, library 203). Screen (8 cases, 2100 s)
  queued behind C2's stage-1 starts; it takes slots when C's stage 1 ends ≈06:00.
- 04:25 Berlin (Oct 12): queue full again: 22 C + 13 C2 + replacement running, 12 C2 queued, D
  screen gating behind them. Readouts armed: C ≈06:00, D screen ≈07:00, replacement ≈07:40,
  C2 ≈09:00.
- 07:20 Berlin (Oct 12): **candidate C stage 1 complete (25 paired, pulled from the cluster):**
  C − MAL5-new −0.157 (SE 0.038, 21/25); fresh 15 −0.150 (12/15); C − v2 −0.033 (SE 0.037,
  13/25; fresh −0.056, 9/15); C mean −0.241 (MAL5-new −0.084, v2 −0.208 on the same contexts);
  locks by 35 min 13/25. R3 ten-case mean −0.282 (rank 1 −0.540). Stage-1 rule met → stage 2:
  second seed on the 10 R3 + 7 fresh-7 contexts (paired MAL5-new/v2 second-seed baselines exist)
  plus 8 new outcome-blind topologies from `default_rng(20261013)` with paired MAL5-new controls.
  D screen: 3/8 locks by 35 min (rule ≥5/8 not met; its 40-min lock phase biases the metric; no
  stage 1 unless slots idle). C2 stage 1 (25 running) reads ≈08:30.
- 07:27 Berlin (Oct 12): C stage 2 dispatched: `malCs2` (25 jobs: 10 R3 second seed
  official+1000003, 7 fresh-7 at 2026101202, 8 new topologies [915835144, 771345108, 192476178,
  505046809, 1131624331, 1464544333, 1896702485, 235323007] from `default_rng(20261013)` at
  2026101301) and `m5n3` (8 paired MAL5-new controls on the new topologies). 10 running, 23
  queued behind C2's stage 1 (25 running, ends 08:30–09:30). Stage-2 readout ≈13:30.
- 07:45 Berlin (Oct 12): **submission preparation.** Human approved fetching the upstream validator
  (`tools/validate_submission.py`, sha256 fdc0ae8d…, isolated under the scratchpad). Static checks:
  VALID, 0 warnings for the C zip (67f27c9d…), C2 (f3cb5505…), v2 (74347fa4…) and current 449.
  Organizer request after the Round 2/3 hand repairs (runtime `exec` of patched sources + wrapper
  classes) is met: C is one regular module, one direct OptimizationAlgorithm subclass, documented
  Objective API only, no exec/compile/importlib, no lab imports, assets under ./assets — the same
  form as 449. Two dead-code `from algos.reparam` lines (reparam=False) and an unused jaxtyping
  import are inherited from 449 (dfbench requires jaxtyping). `--run-local` 300 s on CPU running
  for C and v2 (`run_data/day-review-20261011/validator/`). Draft manifest:
  `submissions/candidate-C-20261012/manifest.json` (not uploaded; 449 remains current).
- 07:50 Berlin (Oct 12): case-3 replacement (v2 8 h) COMPLETED: −0.341 at 4 h → −0.399 at 8 h
  (rank 1 −0.596). Full v2 8 h set (10/10): mean −0.367 at 8 h vs −0.231 two-seed 4 h baseline;
  MAL5-new 8 h −0.234. Retained under `deployments/day-review-20261011-sf2r3l03r-eb0489e8/`.
- 08:00 Berlin (Oct 12): **C2 stage 1 complete (25 paired):** C2 − MAL5-new −0.180 (SE 0.041,
  21/25; fresh 15 −0.183, 13/15); C2 − v2 −0.056 (SE 0.034, 15/25; fresh −0.089, 10/15);
  C2 mean −0.264; locks by 35 min 17/25 (C 13/25). **C2 − C −0.022 (SE 0.029, 10/25)**: the
  library refresh (166 → 203) adds little at one seed; admission is the lever, library size a
  second-order term. C and C2 both pass stage 1.
- 10:05 Berlin (Oct 12): A stage-1 accounting: 24/25 ran. The A worker supervisor crashed with a
  JSONDecodeError reading a just-created (empty) `identity.json` before registering the 25th task
  (`malA-w1-1558598298`), which was therefore never submitted (control files only, no Slurm job).
  Preserved as an infrastructure failure; not replaced (A is a null candidate; the contract
  forbids automatic replacement). The A readout above is on 24 runs, as reported.
- 10:25 Berlin (Oct 12): diagnosis after C/C2: capture largely fixed (2/25 runs above 0, 12/25
  below −0.3; R3 cases 8/9 now −0.32…−0.43); the remaining gap to rank 1 is a uniform ≈0.25 depth
  deficit inside 4 h (the 8 h runs show the depth exists). Generation 3 built on C2 (knob-only,
  validator VALID): **E** `malE-c2-lockrefine` (select 0.65/0.85 + per-chain post-lock LR cut;
  B's knobs, which were null on MAL5-new when locks were rare) and **F** `malF-c2-exploit`
  (earlier exploitation, select 0.3/0.55/0.8). Both stage 1 on the committed 25-topology cohort,
  queued behind C/C2 stage 2 (start ≈13:30–15:30, readout ≈18:00–20:00). Rule: Δ vs C2 ≤ −0.05
  paired on 25 (or ≤ −0.10 on fresh 15) → stage 2. A shorter audition (start main loop at ≈5 min)
  was considered and deprioritised: 10 min more refinement is worth ≈0.01 by the 8 h slope.
- 13:15 Berlin (Oct 12): **candidate C stage 2 complete — ship rule met.** Stage-2 cohort alone
  (second seed on 10 R3 + 7 fresh-7, plus 8 new outcome-blind topologies with paired MAL5-new
  controls): C − MAL5-new **−0.106 (SE 0.046, t = −2.31, one-sided p ≈ 0.015; sign test 18/25,
  p ≈ 0.022)**. Pooled over both stages (50 pairs): ≈ −0.13. C − v2 on 17 second-seed pairs
  −0.055 (10/17); stage 1 −0.033. One large miss (R3 case 2 seed 2: +0.161 vs MAL5 −0.440).
  Per the predeclared rule C is shippable; package choice C vs C2 waits for C2 stage 2 (≈17:30).
- 14:15 Berlin (Oct 12): human asked for an upload-ready submission. Prepared
  `run_data/submission-C-20261012/learn2design-submission-C.zip` (sha256 67f27c9d…, 94.8 MB),
  byte-identical to the package all 58 C runs executed; upstream static validator VALID, 0 warnings;
  UPLOAD.md beside it; manifest `submissions/candidate-C-20261012/manifest.json`. CPU run-local
  stopped after 5.5 h without output (CPU too slow for warmups); GPU runs of the same bytes through
  the identical `optimize(objective, random_seed=…)` call are the execution evidence. Upload is
  manual by the human; C2 may replace C at ≈17:30 if its two-seed contrast is better.
- 16:05 Berlin (Oct 12): capacity collapsed after the SSH outage: partition full (234 pending, multi-day
  jobs), our fair-share 0.19 → 5 running, 70 pending on Priority. Human direction: use the runs to
  find the next breakthrough past rank 1 (package choice is secondary). Actions: pending C2 stage-2
  jobs (2960939–2960959, ours) set to Nice 5000 so E/F start first; built **fork3**
  (`run_data/day-review-20261011/fork3/`, 836c5161…): from 19 freshly-locked candidate-C chain
  states (lock + 10 min; extractor `forks/extract_locked_states.py`) it compares, at equal wall time
  (520 s each), Adam at the scheduled LR, Adam at LR×0.2, and optax L-BFGS (unlogged line-search
  evaluations via value_function; iterates logged with aux) on the best chain. 12 topologies, short
  2100 s jobs (backfill-friendly). Go: L-BFGS (or LR cut) beats control's best chain by ≥0.05 on
  ≥6/12 → post-lock refiner in C2 (the depth lever). Observation from extraction: at lock + 10 min
  the current iterate of the best chain is often back above 0 (hover), consistent with too-high LR.
- 16:50 Berlin (Oct 12): fork3 dispatched (12 × 2100 s, `fork3-9b05d2f7`); pending E/F set to
  Nice 3000 and C2 stage 2 to Nice 5000 so the short probes start first. Live numbers: QOS cap 36
  (MaxJobsPU 36, gres/gpu 36) — not the binding limit; partition 100 running / 195 pending; our
  fair-share 0.187; 5 of ours running. Slurm start estimates: E Oct 12 19:00 → Oct 13 16:00,
  F Oct 13 16:00–23:00, C2 stage 2 Oct 14 01:00–05:00 (before the Nice changes). Human note:
  Ferranti has issues, so Galvani demand is elevated. Hourly fair-use monitor started
  (`usage-monitor.log`). SSH MFA master lasts ≈1 h (ControlPersist 1h + server MFA), so unattended
  observation stalls hourly.
- 17:05 Berlin (Oct 12): **human approved ("Ok cancel") cancelling 58 exact pending job IDs**;
  each verified as ours, PENDING and correctly named before `scancel`: C2 stage 2 2960939–2960944,
  2960946–2960959 (20; the 5 running stay), F 2961343–2961367 (25), E outside the fork3 topology
  set 2961236, 2961237, 2961239, 2961242, 2961249, 2961250, 2961254, 2961256, 2961258–2961262
  (13). Result: cancelled 58, skipped 0. Queue now: fork3 6 running + 6 pending, E 12 pending
  (fork3's 12 topologies, paired with C2), C2 stage 2 5 running. Candidate G (C2 + float64
  L-BFGS polish of the best design for the last hour; the existing polish ran in float32) is
  built (c38567c3…, VALID) and CPU-smoking; launched only if fork3 favours L-BFGS.
- 18:10 Berlin (Oct 12): session restart wiped the scratchpad (tools rebuilt under
  `.journal/day-review-20261011/tools/`). **Node failure:** every job that started on
  galvani-cn232 at 17:05 failed in 1–5 s (exit 127: the node could not see the Lustre task
  directories): fork3 probes 2961456–2961459 and 2961461 and all 12 remaining E jobs
  (2961238, 2961240, 2961243–2961247, 2961251, 2961253, 2961255, 2961257, 2961263). Preserved;
  E not relaunched (superseded, below). `deploy_generic.py` now excludes cn213 and cn232 (gate
  2961781 verified the controller's ExcNodeList check).
- **fork3 readout (7/12 probes, identical freshly locked candidate-C states, 520 s per arm):**
  LR×0.2 beats the scheduled LR on the best chain on **7/7** (mean −0.065; ≤ −0.05 on 4/7; e.g.
  BAFACDCEC −0.226 → −0.360, BDHGBDBFE −0.084 → −0.186); deme median −0.034. L-BFGS lost
  (+0.033; only 5–6 iterations in 520 s because each zoom line search costs many unlogged
  evaluations). Locked chains descend faster with smaller steps: the scheduled LR (≈0.15–0.18 at
  lock) overshoots the basin floor.
- **Candidate H** `malH-c2-locklr` (e5a7f51d…, VALID): C2 + per-chain Adam step ×0.2 once a
  chain's best feasible merit is < 0. Stage 1 dispatched 18:09 on the committed 25-topology
  cohort, paired with C2 (rule: H − C2 ≤ −0.05 on 25 or ≤ −0.10 on fresh 15 → stage 2).
  Partition eased (95 running, 24 pending; fair-share 0.195).
- 18:40 Berlin (Oct 12): H early check: 24/25 healthy past the main-loop start (no tracebacks from
  the new code path; the 49 GB native-screen OOM line is the known benign fallback). One job,
  `malH-f2-885879397` (2961796, galvani-cn207), FAILED at 23:56 with a GPU hardware fault
  (CUDA_ERROR_CONTAINED, "invalid access of peer GPU memory over nvlink or a hardware error")
  raised inside JAX; result status failed. Preserved as infrastructure failure; H stage 1 will
  read on 24 pairs unless the human asks for a replacement.
- 19:30 Berlin (Oct 12): demand eased (partition 93 running / 16 pending; our fair-share 0.229).
  C2 stage 2, 3/5 finished: vs C on the same contexts −0.285 (R3 case 1: −0.566), −0.402 (case 2
  seed 2: −0.241 vs C's +0.161 miss), +0.022 (case 3). H stage 2 (`malHs2-0751da95`, 25 jobs on the
  C stage-2 contexts) launched in parallel with H stage 1 to save a cycle; interpreted only if H
  stage 1 passes. Deployer now also excludes galvani-cn207 (GPU hardware fault).
- 19:32 Berlin (Oct 12): C2 stage 2 complete for the 5 contexts that ran (others cancelled on
  approval): C2 − C −0.153 (SE 0.083, 3/5) on R3 second seeds 1–5. Pooled with stage 1 (30 pairs):
  see next line. C2 mean on these five −0.327 vs C −0.174.
  pooled C2 − C over 30 pairs: −0.044 (SE 0.029, 13/30 wins; mean favours C2, wins split). Package preference: C2 over C (larger library, no observed downside); H decides tonight.
- 20:57 Berlin (Oct 12, new thread): H not yet read (stage 1 ends ≈23:30). §6 persona debate round 1
  running (`debate/BRIEF.md`, `debate/round1-*.md`). C2 upload folder completed (UPLOAD.md,
  validator copy, static VALID 0 warnings; zip = executed malC2 package f3cb5505…). **Recorded before
  any H readout:** the statistician flags that the predeclared H rule has 25–42% power for a true
  −0.05 and that H stage 2 is paired against C (credits H with C2's library refresh; 17/25 contexts
  reuse stage-1 topologies). The predeclared rule stays the primary reading; a topology-level
  Bayesian expected-gain reading (prior N(0, 0.04²), ship if posterior mean < −0.005 and P(Δ<0) ≥ 0.75)
  will be reported alongside, and the stage-2 contrast will be reported both raw (vs C) and net of
  C2 − C. Final rule fixed in the debate synthesis before 23:30.
- fork3 re-read: in 7/7 probes most of the LR×0.2 gain arrives within the first 60 s, then
  saturates (e.g. probe 03: −0.108 at 60 s, −0.124 at 480 s) — step-size staircase signature;
  probe 02 reached −0.360 in 9 min vs that C run's 4 h final −0.364. Both arms reset Adam moments.
- 21:10 Berlin (Oct 12): zero-slot check of "clone the locked elite to multiply micro-events":
  run-best deepening rate (55 C/C2/Cs2/C2s2 runs locked by 45 min) −0.060/h (75–115 min) vs
  −0.058/h (125–165 min, after the 50% selection) and −0.050/h before/after the 80% selection
  (SE ≈0.005). Doubling the lanes on elite lineages does not speed the slide. Mechanism: selection
  clones best_x + 0.05·N(0,1) in unbounded space, ≈9° on an active tuning near the sigmoid centre
  — far outside the basin's phase tolerance, so clones restart rather than replicate. PBT-style
  cloning candidates closed.
- 21:30 Berlin (Oct 12): **§6 debate complete** (`debate/SYNTHESIS.md`; handoff §6 updated). Resolved:
  post-lock deepening ≈0.05/h independent of η (no H′, no decay/EMA, no PBT clones, no recycling);
  8 h depth not reachable by refinement; H decided by a topology-level Bayesian rule on H − C2 pairs
  only (prior N(0,0.04²); ship iff posterior mean ≤ −0.010, P(Δ<0) ≥ 0.80, blind-8 mean ≤ +0.03;
  stage 1 = futility only, stop if P < 0.25), fixed before any H readout. Original §7.1 rule reported
  alongside.
- 21:35 Berlin (Oct 12): `malC2s3-3f054411` prepared (C2 f3cb5505… on the 20 H stage-2 contexts
  without C2; 8 outcome-blind first), package uploaded (remote sha verified), infra gate 2962158
  PENDING behind the 13 queued H stage-2 jobs (cap 36). Workers staged after the gate completes.
- 22:05 Berlin (Oct 12): human: "plan with all 36 lanes overnight and until the deadline if demand
  allows". Queued gates (all PENDING behind the 13 H stage-2 jobs; workers staged only after the
  22:20 H futility read, in this order): C2s3 2962158 (20 C2 controls), panel P1 = 24 fresh
  outcome-blind topologies `default_rng(20261014).integers(0,2**31,24)`, optimizer seed 2026101401,
  halves a/b × {H e5a7f51d…, C2 f3cb5505…}: malHp1a-34bab10d 2962182, malC2p1a-1d289f2b 2962183,
  malHp1b-3b2194d5 2962184, malC2p1b-aa02a04a 2962185 (remote package hashes verified); fork4
  `fork4-f2904f01` 2962181 (b16b5ea1…; 12 fork3 states; arms deme ×0.2 vs 8 near-exact clones of the
  best chain, jitter 1e-3, LR mults {0.1,0.2,0.5}; 2 × 3300 s; go if clones ≤ deme − 0.02 on ≥ 8/12
  and clone spread ≥ 0.02). fork4 CPU smoke OK (`fork4/cpu-smoke.log`; 1e-3 jitter moves the
  locked best by ≤ 0.002). If H fails futility, the P1 H/C2 workers are not staged.
- 22:25 Berlin (Oct 12): **H stage 1 readout, 20/24 pairs vs C2** (4 jobs on cn222 still finishing;
  `malH-f2-885879397` infra-excluded): H − C2 −0.006 (SE 0.027, 9/20, median +0.013); posterior
  −0.004, P(Δ<0) 0.57 → **futility not met; H continues** (stage 2 + C2s3 controls decide). Old §7.1
  rule (≤ −0.05): fails. **Mechanism:** mean Δ at C2's lock+10/+30/+60 min, 2 h, 3 h, end:
  −0.059/−0.068/−0.053/−0.053/−0.032/−0.005. The lead erodes: Δ change 2 h→4 h +0.048 (SE 0.014,
  15/20 positive), 3 h→4 h +0.027 (SE 0.008, 17/20); locked runs deepen 2 h→end 0.063 (H) vs 0.091
  (C2). H hurts early lockers (lock ≤ 21 min: +0.06…+0.12 at end), helps late ones (corr(lock time,
  Δend) −0.46). Reading: the slide is η-independent for η ≈ 0.03–0.17 (fork3) but slows once H's step
  falls below ≈0.015 (0.013 → 0.004 over the last 2 h). This corrects SYNTHESIS point 1 at small η.
- 22:30 Berlin (Oct 12): **candidate J** `malJ-c2-lockcap` (b87532e5…, static VALID 0 warnings): H with
  the locked step = min(lr_t, 0.035) instead of 0.2·lr_t (0.035 = fork3's winning step; equals H
  early, equals C2 in the last ≈20 min). One-expression diff vs H; expression checked on CPU
  (float progress; lr_t ≥ 0.02). Full-package CPU smokes never finish (G); the H code path ran
  cleanly on 22 GPU runs. **J replaces H in the fresh panel P1** (J−C2 on 24 outcome-blind
  topologies; H's own decision continues on stage 1 + stage 2 + C2s3): deployments malJp1a-82035c58,
  malJp1b-18f51f5b, remote hashes verified, gates 2962500/2962501 pending. Worker staging order at
  ≈23:35: Jp1a, C2p1a, Jp1b, C2p1b, fork4. malHp1a/b are prepared and gated but will not be staged.
  J's rule (fixed now, before any J data): same as H's in SYNTHESIS.md, on J − C2 pairs from P1
  (seed 2026101401) plus J's stage 2 (second seed on P1 topologies + new blind topologies),
  pairs finished by Oct 14 06:00 Berlin; final choice among C2/H/J = largest posterior gain among
  candidates whose rule passes, tie → C2.
- 23:35 Berlin (Oct 12): **H stage 1 complete, 24/24 pairs vs C2** (cn222 stragglers in): H − C2
  +0.007 (SE 0.025, 10/24, median +0.013); fresh 14 +0.014; posterior +0.005, P(Δ<0) 0.41 →
  futility (P < 0.25) not triggered; H continues formally to its full rule. Δ by time: lock+10
  −0.026, +30 −0.045, +60 −0.033, 2 h −0.041, 3 h −0.022, end +0.006; erosion 2 h→4 h +0.048
  (SE 0.012, 18/24) — the J rationale strengthens. J gates still pending (lanes full: 36 running).
- 23:40 Berlin (Oct 12): workers staged in order (gates all COMPLETED 0:0): malJp1a (12), malC2p1a
  (12), malJp1b (12), malC2p1b (12), fork4 (12). Queue: 36 running (20 C2s3, 13 Hs2, 3 Jp1a),
  57 of ours pending. H stage 2, first 12/25: vs C2 on the 5 contexts with C2 +0.019 (SE 0.091,
  3/5); vs C on 12 contexts −0.021 (SE 0.048, 6/12). Consistent with H ≈ C2 at 4 h.
- 00:10–08:00 Berlin (Oct 13): SSH master (opened 17:20) died between 00:00 and 00:18 despite 20-min
  keepalive use (≈7 h lifetime); human re-authenticated 08:00. All overnight jobs ran unattended.
  At 08:02 only 21/36 lanes were busy (12 fork4, 9 C2p1b) — overnight idle lanes from 06:30.
- 08:05 Berlin (Oct 13): **H decision (SYNTHESIS rule): H FAILS.** All H − C2 pairs (stage 1 + stage 2
  + C2s3 controls): 49 pairs / 33 topologies, pair mean −0.003, topology mean −0.011 (SE 0.021),
  posterior −0.008 (needs ≤ −0.010), P(Δ<0) 0.67 (needs ≥ 0.80). Δ by time −0.027 (lock+10) … −0.045
  (2 h) … −0.003 (end). **J (panel P1, 15/24 pairs): J − C2 +0.030 (SE 0.025, 6/15), P(Δ<0) 0.15**, no
  early lead on fresh topologies — the post-lock step line is null at 4 h. C2 − C pooled 50 pairs
  −0.013 (P 0.68; fresh +0.003): C ≈ C2, C2 marginally ahead.
- 08:10 Berlin (Oct 13): **candidate L** `malL-c2-lib335` (1e274d8a…, static VALID): C2 bytes with the
  endpoint library harvested from every day-review-2026101x endpoint < −0.3 on Galvani (203 → 335
  entries, 79 → 108 topologies; admission cap 2 per donor topology — our hyperparameter, not a
  challenge rule). Rule fixed before any L data: ship L iff topology-level posterior mean of L − C2
  (prior N(0,0.04²)) ≤ 0 over P1 + P2 pairs finished by Oct 14 08:00, zero non-infrastructure failures.
  Launched: malLp1-c7bf2aed (24, on P1 contexts, paired with C2 P1), P2 = 24 new topologies
  `default_rng(20261015)` (no collision with any job or library topology), seed 2026101501:
  malLp2a-2ecf3cd7, malC2p2a-5de8ecfa, malLp2b-e9792e80, malC2p2b-db5581f2 (12 each). Remote hashes
  verified. Retention of overnight deployments running locally.
- 08:35 Berlin (Oct 13): **fork4 readout (11/12; `tools/fork4-rows.jsonl`):** clones of the best chain
  (jitter 1e-3, mults 0.1/0.2/0.5) − deme ×0.2: +0.013 (SE 0.018, ≤ −0.02 on 3/11; spread 0.018)
  → cloning closed. **Key finding:** the deme arm (8 chains of the best deme, fresh Adam, step
  0.2×scheduled ≈0.035, ONLY these 8 chains evaluated, 1.06 steps/s) reached −0.298 after 54 min vs
  the same C runs' in-run continuation from the same state −0.219 at +54 min and −0.271 at +108 min
  (finals −0.355): fork − in-run −0.082/−0.082/−0.079 at +15/+30/+54 min (SE ≈0.015), 10/11.
  Main loop evaluates 16 chains as two sequential vmap chunks of 8 (chunk_size=8, demes 8+8,
  ≈0.58 steps/s, ≈130k evals/run): a locked chain gets half the step rate. Candidate K (focus the
  locked deme) under construction; breakthrough review round 2 (`debate2/`) launched 08:45.
- 08:40 Berlin (Oct 13): **K (deme focus) dropped before staging any worker.** debate2 physicist,
  optimizer and statistician independently: fork4's −0.08 is the small-step hover harvest, not step
  rate — fork − in-run is −0.069 by +5 min and constant afterwards (+0.003, SE 0.007, +15→+54 min);
  fork3's control arm (8 chains, 2× rate, scheduled LR) gained only −0.006; freezing the trailing deme
  costs +0.011…+0.017 (final best came from the other deme in 6/27 resp. 8/21 locked C runs).
  Predicted K − C2 +0.010 (95% −0.035…+0.055). My 08:35 inference conflated step size with step rate.
  Gates for malKp1-bb9fe175 / malKLp2a-44d2a7a4 / malKLp2b-b7e541b0 and the K GPU smoke
  (malKsmoke-88d5a5dc, 1 × 2100 s) were already dispatched; their workers are not staged (smoke
  stays: cheap, verifies the focus code path in case a time-share variant is built). Declared panel
  P3 for L vs C2 (24 new topologies, default_rng(20261016), seed 2026101601) before reading any L data.
- 08:45–09:10 Berlin (Oct 13): **debate2 + code audits complete** (`debate2/SYNTHESIS.md`). Revised
  after the ML-transfer and physicist reviews: step rate at the *scheduled* step is untested (fork3's
  8-min control underpowered), so K returns as **K-share** (`malKs-c2-share`, 52a44c60…, VALID: trailing
  deme stepped every 3rd iteration, focus switch at 0.01 lead) — stage 1 on P1 (malKsp1-92fecf4d)
  staged only after its GPU smoke (malKssmoke-ea2f1e31, 7463fcbe…). Code audits: chunk probe never
  tries batch 16; admission re-heat (0.02 → 0.187 with zeroed moments); selection stalls the locked
  best (0.00 improvement rate in 150 s after 50%); kicks may overwrite pre-lock admitted slots;
  asymmetric demes; in-budget compile from a batch-3 remainder. Launched: **bench** (batch 1–16 timing,
  bench-58eb4c7e, cda97cbb…), **fork5** (rate2 vs rate1 at scheduled LR, fork5-6d984375, 11a7fe86…, CPU
  smoke OK), **R** (C2 + 300 s LR ramp-in at handover, `malR-c2-ramp` a61cab35…, VALID; stage 1 on P1,
  malRp1-82102456), **P3** for L (malLp3a/b, malC2p3a/b). Priority: bench/smokes/fork5 > R/K-share
  stage 1 > C2-P2 (nice 1000) > L-P2/P3 (nice 2000). Freeze-K gates (malKsmoke/malKp1/malKLp2a/b)
  ran as no-op 10 s gates; their workers were never staged.
- 12:45 Berlin (Oct 13): **L stage 1 (P1, 24 pairs): L − C2 −0.020 (SE 0.024, 13/24), posterior −0.015,
  P(<0) 0.77**, 0 failures. By time: +0.170 @20 min (longer audition), −0.054 @45, −0.044 @60, −0.015
  @120, −0.020 end — a first-hour lead transfers only ≈0.45× to 4 h. **J complete: +0.060 (SE 0.022,
  7/24), harm growing late** (+0.017 @2 h, +0.036 @3 h) → small mid-run steps slow the slide; built
  **W** = C2 + decay_onset 0.5 (lr 0.2 held to 50%, then linear; 03686187…, VALID; stage 1 on P1).
  Human (12:45): aim for rank 1 by a margin; treat the pipeline as chained parts, optimise
  initialisation with short runs. Built `init/truncate_pkg.py` (stop at 3600 s of the official clock,
  4 h budget kept → identical schedules; controls = existing C2 runs at 60 min). **Init screen S**
  (audition rungs ((512,10),(32,20)), b12ea7f3…, 49 contexts: P1 + committed cohort; go: best@60
  posterior ≤ −0.03, P ≥ 0.8). **bench failed** on my logging bug (int/str keys under sort_keys) after
  its warmups; it did report **A100-PCIE-40GB**, batch 16 OOMs (34 GiB) → batch-16 path untestable here,
  dropped. bench2 (batches 4/8/12) relaunched. ML-transfer reviewer computing the donor lock-prior
  table + admission patch (next init screen).
- 13:42 Berlin (Oct 13): **RunPod H100 for batch validation (human-approved "yes", budget = full
  balance $14.64).** Community H100 unavailable (all variants); created Secure H100 SXM 80 GB pod
  **0y7u252vrcgpdw** (`l2d-h100-batchbench`, AP-IN-1, $3.99/h, image runpod/pytorch:1.0.3-cu1281-
  torch291-ubuntu2404, terminate-after 2026-10-13T14:56:41Z → max ≈$13). Delete by exact ID when done.
- 14:00 Berlin (Oct 13): **H100 (pod 0y7u252vrcgpdw) batch timing, evaluator stack dfbench 0.3.3 / jax
  0.9.0.1 cuda13, driver 580:** vmap_value_and_grad_aux per call 4: 0.323 s, 8: 0.593 s, 12: 0.802 s,
  16: 1.063 s (fits; 64 GB of 80 used). One call of 16 is only ≈10% faster than two of 8 → **B16 not
  worth an untested path (dropped)**. Batch 4 halves per-chain step time vs 8 (relevant to any focus
  design). Raw H100 batch-8 call ≈1.45× faster than A100 (0.86 s), although official R3 eval counts
  were only ≈10% above ours — evaluator overhead unexplained. Now running the **exact L bytes**
  (1e274d8a…, unmodified) end-to-end on the H100 with max_time 4500 s to validate the 80 GB code path
  (native screen chunk 32 may fit there; on A100 it always falls back to 8).
- 15:20–15:55 Berlin (Oct 13): local network/DNS outage killed all background staging scripts (S, P,
  bench2, W) and the SSH master; human re-authenticated 15:55. The 14:35 lanes went to fork5 (9) and
  the K-share smoke (older submission age beat the nice-0 gates). **H100 L validation (exact bytes
  1e274d8a…, max_time 4500 s): success, no error, best −0.396, 59,760 evals (13.3/s vs ≈9/s A100); the
  native screen ran at chunk 32 on 80 GB (62 s; no fallback) — the H100-only path works.** Pod
  0y7u252vrcgpdw deleted 15:57 (pod list empty, spend/hr 0); balance $14.64 → $5.90 (≈$8.74; deletion
  delayed by the outage). **K-share GPU smoke passed** (success, share@ triggered, 17,028 evals, no
  error). Re-staging S, P, bench2, K-share stage 1, W (gates nice 0, fork5 pending 1500, R pending 800).
- 17:20–17:43 Berlin (Oct 13): second network outage; SSH master lost; human re-authenticated 17:43.
  The 16:20 lanes went to L-P2 (21), R (12), C2-P3 (3) — the S/P/bench2/W gates (priority ≈22k, nice 0)
  had not run; all lanes busy until ≈20:25. **R stage 1, first 12/24 pairs: R − C2 −0.047 (SE 0.033,
  8/12), posterior −0.028, P(<0) 0.86**; gain appears after 2 h. **fork5 (9/12): rate2 − rate1 at the
  scheduled LR −0.016/−0.024/−0.015/−0.018 at 5/15/30/54 min (SE ≈0.008), not growing, ≤ −0.03 on
  1/9 → step rate is not a depth lever; K-share dropped (workers never staged).** Staging scripts now
  wait up to 30 min for SSH re-auth; S/P halves on P1/P2 contexts get priority over the cohort/P3
  halves. Offered the human the option to cancel the 21 running L-P2 jobs to start S/P now
  (recommended against; awaiting answer).
- 20:35 Berlin (Oct 13): **L panel 2 (22/24 pairs): L − C2 −0.013 (SE 0.025, 12/22); pooled P1+P2 46 pairs
  −0.017 (SE 0.017, 25/46), posterior −0.014, P(<0) 0.82, 0 failures → L's non-inferiority rule
  currently passes; L is the default final (H100-validated).** Gates skipped a second time at 20:30
  (C2-P3 at nice 1000 out-aged them); pending C2-P3/L-P3/fork5 set to nice 10000 → gates now ≈20k vs
  ≈11.4k.
- 20:45 Berlin (Oct 13): **R stage 1 complete (24 pairs): R − C2 −0.017 (SE 0.024, 15/24), posterior
  −0.013, P(<0) 0.73** (first 12 −0.047, second 12 ≈+0.01); R − L on P1 +0.003. Not futile → stage 2 as
  **LR** = R code + L library (`malLR-ramp-lib335`, e0f62f7c…, VALID) on P2 contexts paired with C2 P2 and
  L P2. Rule fixed 20:50 before LR data: ship LR instead of L iff pooled R effect (R − C2 P1 + LR − L P2)
  posterior ≤ −0.010, P ≥ 0.80, LR − L (P2) ≤ +0.03, no failures; else L. Priorities: S/P first half 0,
  LR 200, S/P second half 300, W 500, C2-P3/L-P3 10000. Technical report: added the agent-run research
  loop subsection citing Anthropic's 13 Oct 2026 "Redesigning source control at Anthropic" post
  (quote verified at the source).
- 21:00 Berlin (Oct 13): **Plan revision (human):** official deadline Fri 16 Oct 13:59:59 Berlin (15 Oct AoE;
  github timeline). Oct 14 midday = **checkpoint** upload of the best tested package (L, or LR if its rule
  passes); iteration continues to ≈Oct 16 09:00 final freeze → H100 validation of the exact final bytes
  (RunPod balance $5.67 reserved) → upload by ≈11:00. Highest priority remains rank 1 by a margin; queued
  jobs keep lanes only by expected value. Round-3 research launched (`debate3/BRIEF.md`): SOTA literature
  agent (`sota.md`) and corpus data-mining agent (`datamine.md`) on the first-30-minute bottleneck.
- 21:20 Berlin (Oct 13): **Round-3 research (`debate3/sota.md`, `debate3/datamine.md`).** SOTA: rotated
  library entries lock as often as originals (0.280 vs 0.283 per admission; 40% of C2's locks from 28% of
  entries); 155 deep L originals never rotated → LC4 library (335 → 800 entries via exact C4 turns,
  `lab.structgen.symmetry`); merit-only 512 cap is ≈random (1-call AUC 0.49) → cap by donor prior.
  Datamine (144 retained runs, admission replay 144/144): a library slot holds the run best in 136/136
  runs at 60 min (natives lock 3/288); best@30 tracks best admitted merit (ρ 0.75) and prior; fastest
  10% had near-locked high-prior donors; **31/36 runs without a lock by 60 min had no locking donor in
  any replicate → library coverage is the limit**; handover −10 min ≈ −0.019 at 60 min. Built
  `malLC4-prior-rot` (P code + 800-entry rotated library with inherited priors + prior-ranked cap 203 +
  own-orbit exclusion) and `malLC16-prior-rot` (+ 16 library slots, no natives). Lanes: 22 panel-3 jobs
  (C2-P3 20, L-P3 2) started ≈20:30 before the priority fix and hold lanes to ≈00:30; asked the human
  to approve cancelling exactly those 22 IDs to speed the init screens.
- 21:25 Berlin (Oct 13): **human approved ("OK cancel the 22")**; each verified ours/RUNNING/panel-3 name
  then scancel: C2-P3a 2963363–2963371, C2-P3b 2963385–2963395, L-P3a 2963336, 2963337 (cancelled 22,
  skipped 0). P's P3-context half (no controls now) set to nice 10000.
- 21:45 Berlin (Oct 13): rotated library built in parallel (10 procs, 5 min; serial build ≈6 s/problem was
  too slow): **800 entries / 237 topologies** (L: 335 / 108). LC4 2281e2ba…, LC16 e27b1c11… (both VALID).
  Init screen **LC16** (truncated 9ed61d79…, initLC16-dcbf831e, 48 runs: P2 vs L-P2 4 h curves at 60 min, P3 vs
  truncated-L arm initLt-046b3703 e96850f0…). Go rule in the jobs authority (posterior ≤ −0.03, P ≥ 0.8, or
  lock-by-35 ≥ L + 4/24).
- 22:40 Berlin (Oct 13): **S (first 12 pairs, P1 contexts): audition 401–456 s (C2 ≈995 s); S − C2 −0.194
  @20 min (12/12), −0.064 @30, −0.019 @45, +0.004 @60 (P 0.48); lock-by-35 8/12 vs 5/12** — the time gain
  is cancelled by losing lockers (datamine prediction). **P (12 pairs, P2): +0.011 @60 vs C2 (P 0.35), +0.033
  vs L** — prior re-ranking alone does not help. **bench2 (A100-40GB): batch 4 0.50 s, 8 0.96 s, 12 OOM** →
  no batching lever on A100. Human approved cancelling the 24 running S cohort-half jobs (2964814–2964837,
  verified, cancelled); the freed lanes went to LR stage 2 (23) because LC16's workers were still being
  submitted. LC16 P2 half (24) runs on the remaining 13 lanes from ≈22:55; P3 half + L-trunc after LR (≈03:00).
- 23:00 Berlin (Oct 13): **S final (24 pairs, P1 + cohort subset): −0.260 @20 min (24/24), −0.024 @30, +0.008
  @45, +0.031 @60 (P 0.23) → fails. P final (24 pairs, P2): +0.020 @60 vs C2 (P 0.22) → fails.** Within a
  fixed library neither admission speed nor prior re-ranking moves the first hour; consistent with the
  datamine finding that coverage (no locking donor exists) is the limit. LC16 (coverage via rotations) is
  the decisive screen tonight.
- 23:20 Berlin (Oct 13): **Donor analysis (1,834 admissions, 131 runs, 56 targets; extraction
  `scratchpad/prior_runs.json`):** top 25 of 189 used entries give 57% of 342 locks; 63/139 entries with ≥5
  admissions never lock; entry 160 (rot 1) 19/22 on 8 targets; several best generalists are rotations;
  donor depth vs lock rate r −0.46 (AUC 0.69). Donor–target topology similarity carries no signal
  (boundary/interior matches, port-count differences AUC 0.49–0.53). **Laser ports:** lean donors (≤4 L
  ports) lock 0.15–0.33 on every target class; 5–6-L donors 0.03–0.16; targets with ≥6 L are easy, ≤5 L
  hard (12 never-lock targets average 5.0 L vs 5.6); donor L < target L 0.233 vs ≥ 0.135. Implication:
  grow the library with deep, lean designs (donor factory aimed at low-laser topologies); LC16's rotations
  multiply existing generalists. Observational (conditional on audition admission).
- 00:30 Berlin (Oct 14): SSH re-auth 00:18 (master lifetime ≈6.5 h). **LC16 screen, first 12 P2 pairs: vs L
  −0.264 @20, −0.086 @30 (9/12), −0.034 @60 (10/12, posterior −0.023, P 0.86); vs C2 −0.056 @60 (P 0.89);
  lock-by-35 10/12 vs L 8/12** — first init change whose lead persists to 60 min. Launched **LC16 4 h stage 1**
  (malLC16p2-2c579c89, P2 contexts, paired with L/C2; rule fixed 00:30) and **donor factory 1**
  (factory1-b69680a3: 24 fresh topologies with ≤5 laser ports from default_rng(20261017), LC16 package, 4 h;
  harvest endpoints < −0.25 + rotations for the final library). LC16 P3 screen half + L-trunc lowered to
  nice 1500; W stays 2500.
- 00:48 Berlin (Oct 14): both gates COMPLETED 0:0; LC16 4 h stage 1 (24, nice 0; 1 already running) and
  factory1 (24, nice 100) staged at the top of the queue; LR pending 3000, LC16 P3 screen + L-trunc 3500,
  W 4000, panel-3 leftovers 10000. All overnight work is now in Slurm (no local dependency).
- 01:03 Berlin (Oct 14): **LC16 1 h screen, P2 half complete: LC16 − L −0.311 @20, −0.131 @30 (18/22), −0.075 @45,
  −0.087 @60 (19/22; posterior −0.064, P 0.999); vs C2 −0.079 @60 (19/24, P 0.92); lock-by-35 17/22 vs L 14/22
  → go rule met** (largest first-hour gain so far; coverage via rotations + 16 library slots + prior-ranked cap).
  4 h stage 1 (malLC16p2) running; expected 4 h effect ≈−0.03…−0.05 if the L-like 0.45× carry-over holds.
- 01:30 Berlin (Oct 14): **debate4 big-picture reviews** (`debate4/rules-searchspace.md`, `evolution.md`). Rules:
  upstream 9ebce9b (Oct 13) moved the evaluator to Ubuntu 24.04.3 / Python 3.12.3 / driver 580.159.04,
  "separate Python environment", must run without network; dfbench/differometor/jax pins ignored; no
  lifecycle/scoring change; final = 10 private size-3 topologies, last upload counts, deadline 16 Oct 14:00
  Berlin; issue #5 allows problem_spec-dependent warm-start building before start_logging (we still build
  after the clock); no stated asset size limit (15 GB account quota); AI assistants allowed (#12). **Risk:
  attribution** — package derives from Imbernoulli/Learn2Design-2026 submission/parallel_adam_submission.py
  (MIT, fork of upstream, © 2026 Artificial Scientist Lab; header only says "public rank-4 recipe").
  Remedy: explicit attribution header + THIRD_PARTY_NOTICES (MIT) in every package from now on + report
  citation; comment/notice-only diff vs executed bytes needs the human's OK for the checkpoint upload.
  Evolution: every large gain fed the optimizer more/better deep designs (public donors −1.08, MAL library
  −0.20, library-majority −0.13, LC16 rotations −0.087 @1 h); ≈25 optimizer changes all < 0.05; inherited
  untested settings: 16 chains / 2 demes, 2-per-donor cap, library only as a by-product.
- 01:45 Berlin (Oct 14): **Human: clean-room rewrite.** Agreed as a parallel track with a two-team setup: spec writer
  (reads the current package, writes a behavioral spec without code: `cleanroom/SPEC.md`) → separate implementer (spec +
  dfbench docs + our lab modules only; never opens the old submission.py or the fork). Rewrite must re-earn evidence
  (1 h equivalence screens vs LC16 on identical contexts, then 4 h); becomes the final base only if equivalent by Oct 15
  midday. Checkpoint upload stays the tested package with an honest attribution header + THIRD_PARTY_NOTICES (MIT).
  Report keeps a citation of the fork as the origin of the transplant multi-start idea. Provenance audit running
  (`debate4/provenance-audit.md`).
- 01:40 Berlin (Oct 14): **first-principles review (`debate4/first-principles.md`):** runs locked by 30 min still end at
  −0.368 (168 four-hour runs) → perfect coverage recovers ≤0.06 of the 0.23 gap; post-lock slide ≈−0.05 per time
  doubling (rank 1 −0.14 vs ours −0.09 over 60→120 min). **fork3's L-BFGS "loss" was an implementation artifact:**
  optax zoom line search evaluated the value function un-jitted (5–6 iterations/520 s) yet captured 57% of the gain
  of ≈580 Adam steps. Generalist donors = compact sealed circuits (more R>0.99 walls, pinned resonances, light masses;
  depth ρ +0.49); a feature prior ranks donors at ρ 0.58 / top-quartile AUC 0.77. Built **fork6** (fork3 states;
  arms: jitted L-BFGS on the best chain incl. line search, logged every 2 iterations via value_and_grad_aux; Adam
  LR×0.2; Adam scheduled; Adam cyclic 0.2–1× period 120 s; 660 s each, compile excluded). Go: L-BFGS ≤ lrcut −0.03
  on ≥8/12 and late-third gain ≥ control's.
- 02:00 Berlin (Oct 14): **provenance audit (`debate4/provenance-audit.md`):** 1,480 of 1,505 fork lines kept verbatim;
  active code ≈71% inherited / 26% ours (the gain-carrying parts — library, rotations, priors, audition, library-majority
  admission — are ours); 33% of the file never executes; the inherited native pipeline costs ≈2–5 min per run and admitted
  0 natives in 24/24 LC16 runs; "Auto-generated by build_submission.py" docstring is false; no current zip carries a
  licence notice. **Attributed builds** (`attribution/make_attributed.py`: docstring header + accurate comment +
  THIRD_PARTY_NOTICES.txt; AST identical modulo docstrings): C2-attr 4c42744f…, L-attr 78a7baf8…, LR-attr 307d2598…,
  LC16-attr a06dbb4e… — all upstream-validator VALID, 0 warnings. Clean-room implementer running from `cleanroom/SPEC.md`.
- 03:00 Berlin (Oct 14): **clean-room package built** (`run_data/day-review-20261011/cleanroom/`, from SPEC.md only;
  19/19 CPU tests incl. 12 spec acceptance tests; CPU end-to-end smoke OK; validator VALID; 4b709278…; NOTES.md lists
  ambiguity decisions). `make audit` initially failed because my research-process paragraph pushed the technical report
  to 5 pages (committed sources are exactly 4); paragraph + Anthropic citation moved to
  `.journal/day-review-20261011/report/pending-*` for the post-freeze rewrite; `make audit` now passes. Host load
  350–800 comes from the human's other projects (robotics training, Codex), not this campaign. Deployed clean-room
  equivalence screens on the P2 contexts (initCR-5c37f397 CRt df29e9c9…, initCRnn-16bda340 no-natives bb19da6e…; nice 60;
  rules in jobs authority) and fork6 (jitted L-BFGS, nice 50).
- 03:10 Berlin (Oct 14): LR stage 2 finished (23/24; 1 still pending); its lanes went to factory1 (12 running). Queue
  re-ordered by value: gates (fork6, initCR, initCRnn) ≈16k → fork6/CR workers → factory1 remaining 12 (nice 3000,
  ≈14.1k) → LC16 P3 screen + L-trunc (6000) → W (9000) → leftovers (L/C2-P3, P's P3 half, fork5, LR's last job;
  nice 60000). Next lanes free ≈04:55 (first LC16 4 h runs).
- 03:15 Berlin (Oct 14): **LR stage 2 (P2, 23/24): LR − L −0.004 (SE 0.017, 10/21, P 0.59); LR − C2 −0.029 (P 0.90);
  pooled R effect (R − C2 P1 + LR − L P2, 45 pairs) posterior −0.0099, P(<0) 0.758 → rule NOT met (needs ≤ −0.010 and
  ≥ 0.80). Checkpoint package = L (attributed build L-attr 78a7baf8…, VALID; code AST-identical to the tested L).**
- 06:00 Berlin (Oct 14): **fork6 (12/12): jitted L-BFGS runs 247–429 iterations / 660 s (vs 5–6 un-jitted), but ends
  −0.215 vs Adam LR×0.2 −0.244, cyclic −0.217, scheduled −0.177; lbfgs − lrcut +0.029 (SE 0.012, 0/12) → L-BFGS closed for
  good; late-window gain rates equal across arms (−0.009…−0.013) → the post-lock slide is landscape-limited, not
  optimizer-limited.** **LC16 4 h stage 1, 13/24 pairs (P2): LC16 − L −0.042 (SE 0.018, 10/13, posterior −0.035, P 0.98);
  vs C2 −0.051** — lead −0.077 @lock+10 → −0.042 @4 h (≈half carries over, as predicted). Stage 2 launched on fresh
  panel P4 (default_rng(20261018), seed 2026101801) with the ATTRIBUTED bytes (LC16-attr a06dbb4e…, L-attr 78a7baf8…) so
  executed = shipped from now on; rule fixed 06:05 (pooled P2+P4 posterior ≤ −0.010, P ≥ 0.80, P4-only ≤ +0.02).
- 07:39 Berlin (Oct 14): **human uploaded the L checkpoint as Codabench submission 540** (learn2design-submission-L.zip,
  78a7baf8…; status "Submitting" = ≈30 min validity check). `submissions/current/manifest.json` → 540; 509 → history.
- 07:50 Berlin (Oct 14): **LC16 4 h stage 1 complete (P2, 22 pairs): LC16 − L −0.051 (SE 0.025, 15/22), posterior −0.037,
  P 0.96; LC16 mean −0.372 vs L −0.321** → stage-1 rule met; stage 2 on P4 (attributed bytes) queued. **Clean-room screens
  FAILED (harness):** the lab worker reads `algorithm.phase_log` after optimize(); the clean-room class logged to stdout only →
  AttributeError after each 1 h run, results lost (official evaluator does not need it). Fixed (module `_PHASE_LOG`, reset per
  optimize, exposed as `phase_log`; 19/19 tests; package 6c9d9886…, CRt2 62da760c…, CRnn-t2 17cf42a1…, all VALID). Asked the
  human to approve cancelling the 34 running CR/CRnn jobs (2965769–2965802). **Factory1 first 12: 11 locked, 7 below −0.3,
  two at −0.61 on ≤5-laser topologies** (mean −0.322).
- 07:55 Berlin (Oct 14): human approved ("Yes cancel them"); 34 CR/CRnn jobs 2965769–2965802 verified (ours, CR/CRnn names)
  and cancelled. Re-launched fixed clean-room screens: initCR2-1b202fcb (CRt2 62da760c…), initCRnn2-8d1a69e4 (CRnn-t2
  17cf42a1…), same P2 contexts and rules.
- 07:55 Berlin (Oct 14): **thread handoff** — `docs/research/2026-10-14-handoff.md` (state, beliefs with evidence, rules,
  clean-room status, decision rules, plan, operations) and `docs/research/2026-10-14-next-thread-prompt.md`. Scratch scripts and
  the admission dataset persisted under `tools/scratch-carryover/`. Pending at handoff: CR2/CRnn2 gates (staging script must be
  re-run by the new thread), LC16 stage 2 on P4 (48 queued), factory1 (12 running), leftovers at nice 60000.
- 09:10 Berlin (Oct 14, new thread): **debate5 round 1+2** (`debate5/BOARD.md`, `r1-*`, `r2-*`, `sota.md`): capture/coverage nearly
  exhausted (perfect capture ≤ −0.034 on LC16; library coverage ceiling ≈0.77); gap = uniform shallowness (0.222 of 0.232);
  donors buy earlier locks, not depth (split-half 0.06); rank 1's "1 h floor" is a logging artefact; **rank 2 drops a median −0.27
  at 120–180 min on 10/10 R3 cases** (drop size ∝ 120-min shallowness, ρ −0.76) = stable-LR phase then cooldown. Moderator CPU
  checks: deep endpoints sit within 1.5% of power thresholds, powers exactly linear in laser power, but loss is non-monotone in
  power (push-to-boundary +0.00…+0.08 worse) → closed. Factory 2 wave A deployed (factory2a-5fa50afa 24 × 4 h, factory2b-d06aadbe
  12 × 2.5 h truncation, both 60-min no-lock stop; ML-stratified queue `init/factory2_queue.json`, 50% ≤3 E–H cells). L-P4 pending
  reniced 200 → 1000 so the clean-room screens run first.
- 09:15 Berlin (Oct 14): **Human: W is the depth-leap bet.** W = C2 + decay_onset 0.5 (stable LR 2 h, then linear cooldown;
  malW-c2-hold 03686187…, `malWp1-3f46f406`, 24 P1 contexts, all 24 with 4 h C2 controls in malC2p1/p1a/p1b). **Rule fixed now,
  before any W data:** no early read before 3 h; at 4 h, topology-level posterior of W − C2 (prior N(0, 0.04²)) mean ≤ −0.03 with
  P(<0) ≥ 0.80, zero non-infrastructure failures, and the gain not concentrated in shallow runs (OLS slope of the per-pair gain on
  C2's 120-min best > −0.5). Go → port decay_onset 0.5 into LC16 (one constructor value) and run a 4 h stage of 24 on P4 paired with
  the LC16-attr P4 arm; that stage ships only under the final-pick rule. Fail → schedules closed; lanes to the factory.
- 10:40 Berlin (Oct 14): **debate5 synthesis** (`debate5/SYNTHESIS.md`, appended to BOARD.md): H-edge refuted (tuning reparam
  −0.410/−0.242 vs Adam −0.409/−0.258 at 240/120-min states; eps 1e-14 no effect); bs tunings periodic at 254.558° (180/cos 45°),
  mirrors at 180°. W first in queue (nice 3000), then CR2/CRnn2, factory-2 gates, L-P4 (1000). **LIB1 built**
  (`tools/build_libx.py`, `tools/feature_prior.py`, `tools/make_lib_screen.sh`): LC16 800 + 204 new originals (every 4 h
  endpoint ≤ −0.15 not in the library, ≤4 originals per topology, CPU re-evaluated within 1e-3 — 10 rows first dropped at 1e-6
  were CPU/A100 float differences and re-added) + C4 turns = 1,616 entries; feature prior (blend LOTO AUC 0.762, LODTO 0.732;
  unseen median 0.345, seen 0.180; top-203 overlap with LC16 84). Package malLC16-lib1 a9fd53f5…, 1 h truncation initLIB1
  c1fae9f7… (both VALID). Screen initLIB1-1a2ef28a on the 24 P2 contexts; harm rule fixed in its authority before data
  (posterior @60 vs mean of the two LC16 1 h replicates ≤ +0.01 and P(Δ > +0.03) < 0.2, prior N(−0.005, 0.025²)).
- 11:55 Berlin (Oct 14): **factory1 complete (24/24 success, `tools/factory1.jsonl`): mean −0.342, median −0.395; 17 < −0.25, 12 < −0.40,
  4 < −0.50 (−0.617, −0.611, −0.539, −0.503); 2 never locked (both > +0.2 at 60 min → the factory-2 no-lock stop would have
  freed ≈3 h each); ≤3 E–H targets (4) −0.270 vs −0.357.** 9 endpoints already in LIB1; the other 15 ≤ −0.15 go to the LIB2 cut.
  Human: no longer factory runs (donor depth does not transfer; 8 h-source donors lock 9/43 = 0.21 vs 0.28 for 4 h mid-depth);
  factory stays on coverage. Queue order kept: W → CR2/CRnn2 → gates (factory2a/b, initLIB1) → L-P4 → leftovers.
- 14:25 Berlin (Oct 14): fair-share 0.156 (usage ≈1.0 of share 0.067) → we hold 16–19 of 36 lanes (partition full). **Human approved
  ("yes cancel") cancelling 73 pending low-value leftovers; each verified ours/PENDING/name before scancel, 73 cancelled, 0 skipped:**
  iP 2964863–2964886 (24), iLt 2965340–2965362 (23), malLp3a 2963338–2963345, 2963347 (9), malLp3b 2963372–2963377, 2963379–2963384
  (12), malC2p3b 2963396, fk5 2963357–2963359, malLRp2 2965272. LC16-attr P4 arm complete: mean −0.375 (23, excl. zero-laser topology
  2081382258 `GEFFABABF-SSSSDSSSSSSS`, constant loss 18.594 for any parameters), median −0.355, lock-by-35 0.75 (P2: −0.373).
- 19:10 Berlin (Oct 14): SSH master died 16:22 (≈4 h after the 12:26 re-auth); human re-authenticated ≈19:00; keepalive restarted.
  Lanes collapsed to 6 running (fair-share 0.195; other users at priority 38–60k vs ours ≈26k; nodes drained/reserved).
  **W (19/24 pairs, all success): W − C2 +0.041 @60, +0.099 @120, +0.059 @150, +0.047 @180, +0.005 @240 (SE 0.031, 10/19);
  posterior +0.003, P(<0) 0.45 → fails the rule (needs ≤ −0.03, P ≥ 0.8; the last 5 pairs would need ≈ −0.15 each).** The cooldown
  is real (W gains −0.19 from 120→240 vs C2 −0.10, rank-2 shape) but the 2 h hold costs what the cooldown recovers: both end at the
  same floor (−0.281 vs −0.286) → schedule shape moves time, not the endpoint. LR schedules closed; no LC16+W stage.
  Human: clean-room equivalence reduced to one behavioural comparison run (the clean-room package is not the final version);
  keep the queue order; assume load drops overnight.
- 19:45 Berlin (Oct 14): **Human directive: all future runs and submissions use the clean-room design directly — no legacy, copied or
  dead code.** Clean-room implementer building CR-lean (`run_data/day-review-20261011/crlean/`: clean-room package with the native/
  dataset pipeline, TRUNCATE_S hook and all unused code removed; screen/factory stops via an external patch tool
  `init/crlean_patch.py`). Human approved ("yes cancel 107") cancelling all pending legacy-code jobs; each verified ours/PENDING/name,
  107 cancelled, 0 skipped: CR2 2965974, 2965976–2965997 (23); CRnn2 2965998–2966021 (24); f2a 2966710–2966733 (24); f2b
  2966734–2966735, 2966737–2966746 (12); iLIB1 2966747–2966770 (24). Kept: L-P4 2965912–2965935 (reference of the uploaded L on P4),
  the running CR2 comparison run (context 1714622808) and the 5 running W runs. Upstream validator unchanged (sha fdc0ae8d…, Sep 20).
  LIB1 already holds 108 ≤3-E–H originals on 36 topologies (LC16: 48 on 15).
- 20:05 Berlin (Oct 14): **debate6 sprint** (human: aim for a mean better than −0.6; rank 1 only as existence proof, not a template).
  `debate6/BRIEF.md`, `explored-map.md` (every in-run curvature/coordinate method ran in sigmoid z; untested: bounded-space
  projected quasi-Newton along the trajectory, physics coordinates for power/mass/(1−R), finesse continuation, penalty shape,
  many-cheap-local-tries), `rules-and-sota.md` (bounded objective and per-coordinate maps legal; raw power arrays differentiable
  via value_function_aux → exact constraint handling possible; no per-frequency residuals → no LM/GN). R1a valley extrapolation
  on retained histories is invalid by construction (logged params are not the run-best chain: θ(t) evaluates +8…+11 infeasible,
  |Δθ| ≈ 300 between samples) → moved into the GPU engine harness as a per-chain arm. Engine harness (fresh code) being built;
  physicist CPU arms running.
- 21:05 Berlin (Oct 14): **Ferranti (human: "lets try").** Read-only preflight: cluster ferranti, account gehler, QOS normal (40 jobs/user,
  3 d), partition h100-ferranti 15 × 8 H100 80 GB (driver 595.71), fair-share 0.212 (0 usage), 55 running / 191 pending, nearly all
  GPUs allocated; storage /weka/gehler/gfh527 (0700). Pinned venv on Weka mirrors Galvani (py3.11, jax 0.9.0.1 cuda13, dfbench 0.3.3,
  differometor 0.0.5, optax 0.2.8, numpy 2.4.6, cuBLAS 13.8.0.4, cuDNN 9.26.0.51). Versioned chain `ferranti/{submit.sh,job.sbatch,
  runner.py}` (lock, nonce, ledger, hash-checked stdin bytes; runner measures like the lab worker). Test 476072 (clean-room CRt2
  62da760c…, context 1714622808/2026101501) started within ≈1 min by backfill; engine1 476079 (1026914109) started ≈3 min after
  submission, 476080 (1818015127) pending. Human: Ferranti up to 6 concurrent if these work; Galvani back to 36 as demand allows.
- 21:05 Berlin (Oct 14): **CR-lean done** (`run_data/day-review-20261011/crlean/`, 40f04707…, 628 lines, assets 6.7 MB, VALID; full
  simulated 4 h identical to clean-room no-natives: 18,025 batches/197 phase lines per seed). Note: the 16-uniform-start screen still
  runs with natives off (≈17% of audition compute, never admitted) — removing it is a method change, deferred. Variants via
  `init/crlean_patch.py`: crl-lib1-t1h 23fc4b29…, crl-lc16-t1h e4066413…, crl-lib1-f4h 0ff6257e…, crl-lib1-f2h5 27628426… (all VALID).
  Deployed (gates launched): iCL1-a56ba7a7 (LIB1 screen, 24 P2), hCL1-9ff369f2 + hCL0-00e237bb (hole screen, 24 ≤3-E–H targets,
  LIB1 vs LC16 library), f3a-7e06e4dd (24 × 4 h) + f3b-9b59f42c (12 × 2.5 h) factory 2 on CR-lean + LIB1; rules in each authority.
  L-P4 pending reniced 1000 → 8000 (last). engine1 (debate6/engine, 667b10bd…; 6 arms from 8 verified lock states, go rule in README).
- 22:40 Berlin (Oct 14): Mac restart killed local processes (SSH masters, keepalives, monitors); human re-authenticated both clusters
  22:38; keepalives restarted (Galvani script + Ferranti ping loop). **W final (24/24 pairs): W − C2 +0.035 (SE 0.030, 10/24),
  posterior +0.022, P(<0) 0.18 → fails; schedules closed.** Ferranti test 476072 (clean-room, H100) vs A100 on the same context:
  audition 596 s vs 990 s (value chunk 32 fits on H100), best@20 −0.145 vs −0.034, @60 −0.232 vs −0.198 (LC16 A100 −0.220/−0.271).
  engine1 state 1026914109 (476079, 25 min H100): arm A (Adam z, single chain, lr 0.02→0.002) −0.236 at 2,000 evals (≈4 min),
  matching the run's own 60-min depth (−0.227); B −0.113, D −0.136 (projected L-BFGS stall), E −0.208, G = A; arm C never left
  the start (−0.0716) → bug, fix in engine1c. Galvani demand eased: 24 running (12 iCL1 LIB1 screen, 12 L-P4).
  Human: post-deadline, test the method's generality on other design families (memory note).
- 01:05 Berlin (Oct 15): **engine test complete (8 verified lock states; engine1 Galvani+Ferranti, engine1c fixed physics coords,
  engine1r raw-ReLU): NO-GO.** Mean best at 2,000 single-chain evals: A Adam z −0.213 (reaches the run's own 60-min depth 7/8, 120-min
  2/8), G secant −0.219, C physics coords (fixed scaling) −0.208, E small lr ≈ −0.20, D projected L-BFGS physics ≈ −0.12, B projected
  L-BFGS bounded −0.113 (stalls), A with ReLU penalty −0.213. No arm beats A by ≥ 0.05 → coordinates, curvature and penalty shape are
  not the depth limit; together with W, depth per step is landscape-set. **LIB1 screen (CR-lean + LIB1 vs LC16, 12 P2 pairs): −0.097 @20
  (8/11) but +0.078 @60 (3/11), posterior +0.025, P(>+0.03) 0.40 → harm filter FAILS**; confounded with the code change → iCL0
  (CR-lean + LC16 library, same contexts) deployed to split code vs library effect (rule in its authority); CR-lean audit running.
  Session/Mac restarts at ≈22:30 and ≈00:50 tore down SSH masters; re-auth 22:38 and 01:00.
- 02:15 Berlin (Oct 15): **iCL0 complete (12): code effect CR-lean+LC16lib − mean(LC16 1 h replicates) @60 +0.046 ± 0.026 (4/11 wins,
  median +0.022, posterior +0.022 = at the +0.02 boundary) but LC16 replicate − replicate on the same contexts is +0.046 (SD 0.158) →
  1 h screens cannot separate the code from LC16; audit (`debate6/crlean-audit.md`) finds no spec deviation in the main loop; code
  parity decided by CRLp4 (4 h, 12 P4 pairs) + Ferranti H100 CR-lean 4 h ×6. Library effect LIB1 − LC16lib @60 +0.011 posterior
  (median −0.004): neutral. Hole screen (hCL1 vs hCL0, 12 ≤3-E–H targets): @60 −0.037 ± 0.052 (9/12), lock-by-35 7 vs 5, lock-by-60
  7 vs 7, posterior −0.011 P(<0) 0.69 → rule NOT met (harm guard passes); LIB1 does not ship.** debate7 board (r1-critic, r1-optimizer,
  r1-datasci, r1-cartographer in; physicist + search pending). T1/T1b (commit test: batch-1/2 continuation of 8 lock states to run
  minute 240 vs the run's own ref240; rule in debate7/t1/README.md) deployed on Galvani (t1-446ef6e5, t1b-e60e461d).
- 08:05 Berlin (Oct 15): **CRLp4 (CR-lean 4 h, 12 P4 pairs vs LC16-attr): −0.405 vs −0.385, Δ −0.020 ± 0.018 (7/12), posterior −0.013,
  P(>+0.02) 0.011 → CR-lean passes 4 h parity; final base = CR-lean.** Ferranti H100 CR-lean ×6: Δ +0.003 (3/6), all success.
  **T1 (8 lock states, single chain batch 1 to run minute 240 vs the run's own ref240): valid 7 (1938639109 degraded, 11k evals vs
  median 60k, dropped by the predeclared rule): mean Δ −0.065, 5/7 better, median −0.012; one stalled run (ref240 −0.242) rescued to
  −0.585 (Δ −0.343). Rule: GO needs mean ≤ −0.05 AND ≥ 6/8 (75%) better → not GO; |mean| > 0.03 → not NULL → inconclusive → T2
  decides; T2 launched per its launch condition.** T1b first 2: +0.046/+0.057 (trajectory variance large). S2 (crlean-s2 9d792b42…,
  18/18 tests, VALID); T2 = CRLs2-64e5c5e7, 20 P4 contexts (zero-laser 2081382258 replaced by 1340899384 before data); ship rule in
  run_data/day-review-20261011/crlean-s2/README.md. debate7 round 2 converged: COMMIT only measured bet; lasers, discovery slots,
  staged LF objective (private simulator calls not allowed: submission.md:166-169, 222-223) killed; P(mean < −0.6) ≤ 2%.
- 08:45 Berlin (Oct 15): Human: use extra lanes for new approaches, not more pairs of existing ones. T2b (CRLs2b-fd201df8, 12) parked at
  nice 60000; Ferranti replicate jobs 476258–476261 held (not cancelled). **New approaches (built from S2 by asserted edits,
  `debate7/build_s2_variants.py`; tests `lab/tests/test_crlean_s2_variants.py` 4/4 + S2 5/5; VALID): S2f = commit restarts the top-2
  lineages from their best points with fresh Adam moments (df57d7f0…); S4 = commit restarts the leader from its best point as 4 clones
  (1e-3 z jitter), fresh moments, to the end (c1024a4f…).** Deployed CRLs2f-450b07fd (P2 contexts 13–24) and CRLs4-995cd298 (P2 1–12),
  paired with malLC16p2; Ferranti H100 476262–476265 (S2f/S4 on 2 P4 contexts with H100 CR-lean controls). Rule fixed before data:
  candidate iff mean Δ240 ≤ −0.03, P(Δ<0) ≥ 0.9, ≥ 60% better, ≤ 1 pair worse by > 0.10; winner must lead runner-up by ≥ 0.02; else
  CR-lean (40f04707…) ships. Motivation: T1's one rescue came from a fresh-moment single chain started at the best point.
- 08:55 Berlin (Oct 15): Human: pair new methods only against EXISTING runs on the same topologies (no new control runs on new
  topologies) and use variance-reduction tricks. Current tests comply (T2: CRLp4/malLC16p4; S2f/S4: malLC16p2; Ferranti: existing
  H100 CR-lean). **Rule amendment, fixed before any T2/S2f/S4 data: primary estimate = CUPED-adjusted Δ240 − θ·Δc, Δc = paired
  difference at the variant's commit time (pre-treatment covariate: code identical until commit), θ = OLS slope of Δ240 on Δc pooled over
  all commit-variant pairs; thresholds unchanged (mean ≤ −0.03, P ≥ 0.9, ≥ 60% better, ≤ 1 pair worse by > 0.10, winner margin 0.02).
  Sequential futility at ≈2.5 h: stop a variant's pending pairs if the adjusted Δ since commit has posterior mean > +0.02 with P > 0.9.**
- 10:05 Berlin (Oct 15): **Galvani incident ≈09:02: the Slurm controller lost its state (job IDs restarted ≈2968000), every running job's
  login-node srun client was killed (client_exit 137; terminal records 09:02) and every pending job vanished from squeue (sacct still
  shows them RUNNING/PENDING; ≈75 orphaned srun/python processes remain on galvani-login, load ≈27,750).** Lost: all 20 T2 (CRLs2)
  runs (7–58 min in), the last 5 f3a runs (≈4 h 20 in), all pending CRLs2b/CRLs2f/CRLs4/iCL1/hCL0/hCL1/L-P4 jobs. Two L-P4 still run.
  **Switched Galvani to sbatch (no login-node dependency): `galvani-sb/{job.sbatch,submit.sh,runner.py}` (the Ferranti chain; venv
  exp123; root /mnt/lustre/work/gehler/gfh527/learn2design/sb). Relaunched T2 (s2, 20), S2f (12), S4 (12) on the same contexts and
  seeds: jobs 2968035–2968078, packages 9d792b42…/df57d7f0…/c1024a4f… verified.** Orphaned srun processes left untouched pending the
  human's OK.
- 16:35 Berlin (Oct 15): **T2 (S2 commit, 20 pairs vs existing controls, sbatch relaunch): raw mean Δ240 −0.0394 (SE 0.0224), CUPED
  (θ +0.584 pooled, r 0.47) SE 0.0153, P(<0) 0.995, 65% better, 1 pair worse by > 0.10, median −0.034 → RULE PASS.** Ferranti H100
  S2 vs H100 CR-lean (6): −0.249, −0.022, −0.070, −0.030, +0.067, +0.003 (mean −0.050, 4/6). S2f (7/12 Galvani): −0.031, P 0.73 (not
  yet); H100 S2f −0.115, −0.153; S4 H100 +0.059, −0.116; S4 Galvani pending. S2 = default final candidate (9d792b42…, staged in
  submissions/candidate-CRlean-S2-20261015); a variant replaces it only by leading its mean by ≥ 0.02 on full data. Read script:
  tools/commit_read.py. SSH masters lasted only ≈2 h today (network changes); human re-authenticated 16:30.
- 16:55 Berlin (Oct 15): Human: next round with combinations, fill idle lanes. **S2e = S2 with COMMIT_CHECKS from 0.25 (0ed14026…);
  S2fe = S2f with COMMIT_CHECKS from 0.25 (bb7a2660…)** (two-line diffs, VALID, simulator commit check OK). Galvani sbatch: s2e on the
  first 12 T2 P4 contexts (controls CRLp4 + S2 runs), s2fe on the 12 S2f P2 contexts (controls malLC16p2 + S2f runs); Ferranti H100:
  s2e/s2fe on 1491006541 and 1878248270 (H100 CR-lean, S2, S2f, S4 exist). Same predeclared rule; a variant replaces S2 only by leading
  S2's mean by ≥ 0.02 on comparable pairs.
- 17:05 Berlin (Oct 15): **S2f complete (12 P2 pairs vs malLC16p2): mean −0.054 (SE 0.033), P 0.947, 75% better → passes; S2 (20 P4)
  −0.039 (SE 0.014), P 0.997.** Cross-panel lead 0.015 < 0.02 margin. Human: fill idle lanes with more S2f. **Rule fixed before the new
  data: S2f replaces S2 iff on direct pairs (identical contexts + seeds) mean(S2f − S2) ≤ 0 with P(S2f better) ≥ 0.8 on ≥ 16 pairs, and
  S2f passes its own control rule (already true).** Launch: S2f on the 20 T2/S2 P4 contexts (Galvani sbatch, task s2fd-*) and on the 2
  remaining H100 S2 contexts (Ferranti).
- 17:20 Berlin (Oct 15): Standing: S2 −0.406 (20 P4), S2f −0.438 (12 P2) vs rank 2 −0.444 / rank 1 −0.540; rank 1 reaches ≤ −0.54 on
  7/10 cases, we on ≈1/10 (our peaks −0.65/−0.70 are deeper than rank 1's best) → the gap is consistency of the typical topology.
  **New: S2fr = S2f + fresh-moment restarts from the best points at progress 0.5 and 0.75 (127a8ad7…, VALID, simulator: commit 0.33,
  restart 0.5, solo + restart 0.75).** Deployed on the 12 S2f P2 contexts (Galvani sbatch s2fr-*, controls malLC16p2 + S2f/S2fe runs)
  and Ferranti H100 (1491006541, 1878248270). Same control rule; vs S2f judged on direct pairs (mean ≤ 0, P ≥ 0.8).
- 19:40 Berlin (Oct 15): **S4 (12): −0.013 (SE 0.026), P 0.69 → fails; H100 S4 +0.059/+0.022/−0.116/−0.001.** Single-leader commit loses
  the backup lineage. **H100 direct (identical contexts): S2f − S2 = −0.093, −0.023, −0.123, −0.013 (4/4, mean −0.063).** S2f is the
  leading candidate; staged submissions/candidate-CRlean-S2f-20261015 (df57d7f0…, VALID). Pending: S2e, S2fe, S2fr, 20 direct s2fd pairs.
- 20:50 Berlin (Oct 15): Galvani gives 11 lanes (45 pending). Reprioritised: s2fd (direct S2f vs S2, 20) → nice 5000 so S2fe/S2fr (on S2f's
  contexts: control test + direct comparison with the leading S2f) run first. Ferranti H100: s2e/s2fe/s2fr/s2f running (8).
- 22:35 Berlin (Oct 15): **H100 full sets (identical contexts): S2f best on 1491006541 (−0.499) and 1878248270 (−0.640); earlier commit
  hurts (S2fe −0.455/−0.525 vs S2f; S2e ≈ S2). 6 H100 contexts: S2f − S2 = −0.094, −0.023, −0.123, −0.013, −0.034, +0.011 (5/6,
  mean −0.046); S2f − CR-lean mean −0.096 (5/6).** Ferranti idle slots filled with S2fr on the 4 other H100 contexts.
- 23:10 Berlin (Oct 15): S2fr H100 (2): −0.410/−0.588 vs S2f −0.499/−0.640 → worse. Human: ship S2f-first ordering, fill lanes, handoff.
  Galvani: s2fd (S2f on the 20 S2 contexts) nice 0 first; s2fe/s2fr nice 2000. Ferranti (13): S2fr ×4, released 476258–476261, S2f on
  1509180026/1576441527 (477503–477504), triple on 65359113 (477505–477507). **Handoff written: docs/research/2026-10-15-handoff.md +
  2026-10-15-next-thread-prompt.md; STATUS.md updated.**
- 23:30 Berlin (Oct 15): **New thread (Claude). Human: push solely for rank 1 tonight.** Pulled all 93 finished runs (Galvani sb
  + Ferranti). Read: H100 ≈ 2× steps of A100 but equal finals (S2 −0.427 vs −0.442, same 6 contexts) → step count is not the
  lever; final ≈ lead at commit − 0.17; the second committed lineage wins at solo in 14/49 runs (11/31 when the commit gap
  < 0.05) → lineage/basin choice is. **Two new bets (S2f + one change each; rules fixed now, before any data):**
  **S2fL** = S2f with COMMIT_CHECKS (0.42, 0.48, 0.53, 0.58) (bffba746…; `debate7/build_s2fl.py`; tests 10/10) — later commit is
  the untested direction (earlier commit hurt S2f 2/2 on H100). **S2fH** (being built) = S2f + structured basin hops after the
  commit. **Rule (each variant vs S2f on direct pairs, identical context + optimizer seed): replaces S2f iff ≥ 12 pairs,
  mean(V − S2f) ≤ −0.02, P(V better) ≥ 0.8 (normal on the paired mean), ≤ 1 pair worse by > 0.10, no failures; if both pass,
  the lower mean wins unless within 0.02 (then S2fL, the smaller change). Otherwise the handoff §2 rules stand (S2f default).**
  Galvani order: S2fL (12 P2 S2f contexts) → S2fH → remaining s2fd → s2fe/s2fr (renice only, nothing cancelled).
  Post-deadline note (human, 23:25): LLM-to-Flow Distillation (arXiv 2610.17246) — structure-respecting generators as a
  basin-hop proposal source; for the generalisation report.
- 23:55 Berlin (Oct 15): **S2fH built** (`debate7/build_s2fh.py`, b1eb1b8c…; VALID 0 warnings; tests 12/12 incl. identical-
  until-commit, batch 4→3→1, hop proposals touch only 1–2 components): after the commit 2 hop rows restart from the leader's
  best point with one or two components re-opened (z/3), jolted (+1.5 z noise) or copied from the other lineage / a library
  donor (best of 16 value-screened), fresh-moment Adam for 400 steps, adopted into the parent lineage once 0.01 better; hops
  end at 0.85. **Deployed (rule of 23:30):** Galvani S2fL 2970560–2970571, S2fH 2970586–2970597 (12 P2 S2f contexts, seed
  2026101501); reniced pending s2fd → 6000, s2fe/s2fr → 8000 (order s2fl > s2fh > s2fd > s2fe > s2fr; nothing cancelled).
  Ferranti S2fH 477556–477564 then S2fL 477565–477573 on the 9 H100 S2f contexts (seed 2026101801; task names carry a
  harmless double s: `crleanss2fh-*`, `crleanss2fl-*`). Galvani keepalive restarted (`keepalive-2320.log`).
- 07:28 Berlin (Oct 16): **Morning read (night_read.py; Galvani gave ≈33 lanes overnight; Ferranti re-authenticated 07:27).**
  Rule B (fixed 23:30): **S2fL − S2f +0.010 (SE 0.017, 21 pairs = 12 A100 + 9 H100, 48% better, 3 worse > 0.10) → not met;
  S2fH − S2f +0.027 (SE 0.015, 21 pairs, 38% better) → not met.** A100 S2fL −0.023 (8/12) but H100 S2fL −0.397 vs S2f −0.449
  (9). S2fH hops: 50–136 tries per run, 0–4 adopted (≈1%, gains 0.01–0.03), batch-4 throughput cost dominates → closed.
  Rule A (S2f vs S2): 10 direct pairs (9 H100 + 1 s2fd) mean −0.046, SE 0.018, P 0.995, 80% better; s2fd 19 running, all
  done by ≈09:15 → rule A then readable (≥ 16). **Pick by rules: S2f (df57d7f0…) unless s2fd contradicts it.** No failures.
  Missed: the 03:53 check-in did not fire (app idle-state); Ferranti SSH master closed after its ping loop ended ≈06:20.
- 07:42 Berlin (Oct 16): Human: fit one more 4 h cycle before the deadline (13:59:59 Berlin). **Capacity check (read-only):
  `sbatch --test-only` for a 1-GPU 4h30 job → Galvani start estimate Oct 20 09:41, Ferranti Oct 17 20:43; Galvani has ≈52
  higher-priority eligible 1-GPU jobs ahead of ours (our priority ≈22k vs top 61k), Ferranti all usable H100s allocated with
  higher-priority multi-GPU jobs pending.** Our 33 held Galvani lanes cannot be reused (time limits end before a new 4 h run
  could finish). → A new cycle cannot start in time; S2f stays the pick. A 5-lens review workflow of the overnight raw data
  (wf_e3a76ffb-2ab) runs for the report and to check S2f for any decision-relevant flaw.
- 08:15 Berlin (Oct 16): **Review workflow wf_e3a76ffb-2ab (5 analysts → 3 designers → 3 judges) done.** Findings: post-commit
  step count buys ≈0–0.01 per doubling (S2 H100 vs A100 9 direct pairs +0.003 ± 0.030); the late slide tracks the LR decrease
  (final LR 0.02 sets the floor; still −0.0085 per 5 min at 4 h); lineage choice has ≤0.002–0.008 left; hops/restarts/clones
  neutral or worse; tails already best under S2f; time trimming worth ≤0.003–0.008. **The 9 H100 S2f reference runs were lucky
  pre-commit draws** (identical-code arms behind them by +0.04 at prog 0.20) → S2f's H100 −0.449 overstates. Best bet: S2fT
  (annealing clone of the solo leader from 0.75, within-run readout), expected ≈ −0.006…−0.010; judges: run only if real GPU
  time exists, else ship S2f unchanged. No cluster capacity (07:42) → only RunPod (balance ≈$5.67; needs the human).
  **Rule A interim: 16 pairs (9 H100 + 7 A100) mean −0.020, P 0.859 → passes; but A100 s2fd − s2 = +0.017 on 7 (median
  −0.005; one +0.174 where S2's A100 run was a −0.607 outlier).** The full read (≈28 pairs) at ≈09:15 decides S2f vs S2.
- 08:20 Berlin (Oct 16): Human: queue S2fT and variants anyway and see whether lanes come in time; cancel jobs that cannot
  help. **Cancelled (human OK, names verified): s2fe 2969352–2969359, s2fr 2969636–2969647.** Kept s2fd (rule A).
  **Built (`debate7/build_s2ft.py`; tests 13/13; VALID 0 warnings): S2fT (2cf29dd9…) = S2f + at the solo point (0.75) an exact
  clone of the leader (same z, m, v) whose LR anneals linearly main_lr(0.75) → 0.002 at progress 1, leader on the S2f
  schedule (batch 2); S2fT3 (b79bce5d…) = leader + clone (→0.002) + clone at 0.5 × schedule (batch 3).** Identical to S2f
  before 0.75. **Ship rule, fixed now before any data (judges' consensus): read at ≈13:10 on whatever runs completed. Per run
  Δ = best clone row − leader row (done line). A tail variant replaces S2f iff ≥ 6 completed runs, mean Δ ≤ −0.005, clone ≤
  leader in ≥ 70% of runs, no failures or crashes, and its mean paired tail gain (best at 0.85 → final) is not worse than
  S2f's on the contexts where S2f exists. S2fT3 uses its better clone; if both pass, S2fT unless S2fT3's mean Δ is lower by
  ≥ 0.005. Tail variants only replace S2f (if rule A picks S2, S2 ships). Otherwise the rule-A pick ships.**
- 08:20 Berlin (Oct 16): **Queued (nice 0):** Ferranti S2fT 478107–478115 then S2fT3 478116–478124 (9 H100 S2f contexts, seed
  2026101801); Galvani S2fT 2971115–2971126 then S2fT3 2971127–2971138 (12 P2 S2f contexts, seed 2026101501). After the
  cancellations 26 eligible higher-priority jobs are ahead on Galvani (was 52) and 16 on Ferranti; only runs starting by ≈08:55
  finish before the 13:10 read. Check-ins: 08:57 (starts), 09:17 (rule A full read + upload ask), 13:08 (tail-variant read).
- 09:15 Berlin (Oct 16): **Rule A full read (all 20 s2fd + 9 H100 = 29 direct pairs): S2f − S2 +0.0059 (SE 0.027), P(better)
  0.415, 62% better, median −0.014, 3 worse > 0.10 → NOT met → by the predeclared rule S2 stays the final.** A100 alone +0.031
  (11/20). CUPED on Δ at commit (θ 1.02): +0.006 ± 0.017; post-commit gain difference −0.001 ± 0.017 → S2 ≡ S2f; the spread is
  pre-commit chaos in identical code (s2fd-65359113 never locked, final +0.223 vs S2 −0.382; 1340899384 +0.284). Consequence
  under the 08:20 rule: tail variants (S2fT/S2fT3) only replace S2f → they cannot change the pick now. **S2-final built**
  (docstring-only, AST-identical to tested 9d792b42; VALID; sim identical): 84664486…, staged in run_data/final-upload-20261016/.
  Codabench 598 (= S2f df57d7f0, uploaded 09:00 by a Codex session with the human's authorization) is the live checkpoint.
  Attribution moved to technical_report/sections/attribution.tex (human directive); S2f-final 09ef136b also built.
- 09:15 Berlin (Oct 16): Cancelled (human: cancel what cannot help) all pending tail-variant jobs, which could not finish
  before the final read: Galvani 2971125–2971126 (S2fT), 2971127–2971138 (S2fT3); Ferranti 478111–478115 (S2fT),
  478116–478124 (S2fT3). Running: 14 S2fT (Galvani 10, started 08:18–09:05; Ferranti 4: 1252637451, 1878248270, 1491006541,
  73133296), all done by ≈13:20. S2fT-final prebuilt (docstring-only, 9e811bf0…).
- 09:16 Berlin (Oct 16): **Rule amendment (human, explicit; recorded before any S2fT result exists — no s2ft/crleans2ft rows in
  the pulled data): S2fT replaces S2 (the rule-A pick) iff its within-run rule passes at the 13:20 read: ≥ 6 completed runs,
  mean(best clone row − leader row) ≤ −0.005, clone better in ≥ 70% of runs, no failures.** Rationale: S2f ≡ S2 post-commit
  (CUPED −0.001 ± 0.017), so the clone's within-run gain carries over. Read moved 13:10 → 13:20 so all 14 runs count.
  Otherwise S2-final (84664486…) is the final upload.
- 09:37 Berlin (Oct 16): **Final-submission audit (wf_7ff8a991-939: 5 checkers + red team + per-issue verification): no FAIL,
  no blocker.** Verified PASS: archive layout/safety, byte identity to the 28 executed runs, validator VALID, requirements
  (numpy 2.4.6 / optax 0.2.8 fit jax 0.9.0.1, Py 3.12; same pins as evaluated Round-3 submission 366), one direct subclass,
  documented Objective API only, organizer Round-3 requests met; Python 3.11 vs 3.12 risk refuted. Real but not to change now:
  post-run fail-closed raise if the library fails to load (unreachable with shipped bytes; post-deadline: log instead of
  raise). Operational: the docs say the LAST RECEIVED submission counts (not last valid) → upload the final file from a
  single-file folder, verify SHA before clicking, by ≈13:25, and confirm the portal status; do not re-upload df57d7f0.
- 10:05 Berlin (Oct 16): No 4 h run can finish before the deadline (cluster full; a run started now ends ≈14:15). **GPU smoke
  of the exact final zips through the official harness** (`validate_submission.py --run-local --max-time-seconds 1800`, which
  passes commit and the 0.75 fork): Galvani A100 2971423 (S2-final 84664486…), 2971424 (S2fT-final 9e811bf0…) started
  immediately by backfill; Ferranti H100 478231/478232 pending. Outputs in <cluster root>/smoke/l2d-smoke-*-<job>.out.
- 11:11 Berlin (Oct 16): **Smoke (official harness, --run-local 1800 s) on Galvani A100: both final zips LOCAL RUN COMPLETED,
  no traceback** — S2-final best feasible −0.224 (locked after the last commit check → 16-chain path), S2fT-final −0.026 (no
  lock by 0.58 → no-commit path). Ferranti H100 smokes running: S2-final committed and solo (step 8,200, prog 0.91, −0.2325);
  S2fT-final not locked yet. The fork path is exercised by the 14 running 4 h S2fT runs (first forks ≈11:25). S2fT runs all
  alive: Galvani 2:06–2:53 elapsed, Ferranti 2:09–2:31.
- 12:24 Berlin (Oct 16): Galvani SSH master died 11:57 (keepalive exit 2); human re-authenticated 12:22; keepalive restarted
  (`keepalive-1223.log`). **Health: 13/14 S2fT runs forked ('+ annealing clone' at prog 0.75), 0 tracebacks; s2ft-899431751
  has not committed (hard topology; no fork → contributes no Δ, not a failure).** Ferranti H100 smokes: both final zips LOCAL
  RUN COMPLETED (S2-final −0.237; S2fT-final +0.401, no lock in 30 min on that fresh topology). First S2fT results ≈12:30.
- 13:15 Berlin (Oct 16): **Final tail read (amended rule of 09:16): 14/14 S2fT runs success, 13 with a clone (899431751 never
  committed); clone − leader mean −0.0068, clone better 12/13 (92%) → RULE PASS → S2fT replaces S2 as the final.** Per run Δ:
  −0.017 −0.016 −0.011 −0.004 −0.012 +0.027 −0.016 −0.001 −0.001 (A100), −0.014 −0.007 −0.004 −0.011 (H100). S2fT finals mean
  −0.434 (14; between-run comparison with S2f −0.457 on the same topologies is trajectory noise, the within-run Δ is the clean
  measure); 3/14 at or below −0.54. **Upload file: run_data/final-upload-20261016/UPLOAD-THIS/
  learn2design-submission-CRlean-S2fT-final.zip (9e811bf0…, VALID 0 warnings; docstring-only vs tested 2cf29dd9…).**
- 13:22 Berlin (Oct 16): **Human uploaded the final: Codabench 629 = learn2design-submission-CRlean-S2fT-final.zip (9e811bf0…)
  at 13:20; portal status Submitting at 13:22 (daily 2/5, total 6/100; phase ends 13:59 MESZ).** 598 moved to
  submissions/history/submission-598.json; submissions/current/manifest.json = 629.
- 13:40 Berlin (Oct 16): **Post-deadline research (human: push past rank 1 for the report).** Launched workflows
  wf_d8418025-b8a (rank-1 mechanism: forensics, per-try engine, record-process economics, rules/precision → designs → judges)
  and wf_15ae5b5e-0a3 (search-space geometry: z vs physics coordinates, preconditioning/second order). Re-read of the official
  R3 data: rank 1 logs ≈2,000 evaluations/run (batches of 8 on improvement; ≈98% compute unlogged via value_function +
  log_evaluation, documented and allowed after start_logging). Decisive measurement queued on Ferranti H100: raw fused-JIT
  value_and_grad / Adam-scan throughput vs Objective calls, float64 and float32 (`rank1/bench_raw.py`; jobs 478610 x64,
  478611 x32; outputs /weka/.../bench/).
- 14:00 Berlin (Oct 16): SSH masters died ≈13:44; human re-authenticated both 13:57; keepalives restarted (keepalive-1400.log,
  keepalive-ferranti-1400.log). **Benchmark H100 float64 (topology 1491006541, `bench/bench-x64-1.json`): Objective
  vmap_value_and_grad_aux b1 0.127 s, b2 0.150, b8 0.510, b16 0.922; raw jit(vmap(value_and_grad(value_function))) b1 0.119,
  b2 0.147, b8 0.508, b16 0.919 (b32/b64 OOM: 93/187 GiB); fused lax.scan Adam per step b8 0.507, b16 0.919.** → Objective/
  Python/logging overhead ≈ 0 (≤ 6% at b1); x64 throughput is compute-saturated at ≈17 chain-steps/s; a fused raw loop is
  not a throughput lever in float64. Galvani A100 copies OOM at the b16 warmup (40 GB; expected). float32 run (478611)
  pending.
- 17:30 Berlin (Oct 16): **Research read.** (1) float32 bench (BENCH_X64=0) gave identical timings and losses to 5 decimals →
  the env switch had no effect (dfbench/the simulator runs x64 regardless); no precision lever. (2) wf_d8418025-b8a: per-try
  engine is not the route (x64 fused loop ≈1.02×; depth clocked in serial steps); record-process economics: our repeated
  tries spread too little (Gumbel β≈0.04 vs ≥0.1 needed) → more/shorter tries cannot reach −0.55; the gap is basin access on
  laser-rich R3 cases 4/8/1/3 (≈2/3 of the projected gap; rank 1's 30-min value on case 4 beats all 38 of our case-4 runs).
  Judges: FRP-S2fT front end first but P(≤ −0.55) ≈ 0.05; red team: ≈0.06 combined. No S2fT run exists on R3 topologies.
  (3) wf_15ae5b5e-0a3 (only the tested-map lens finished; other agents hit the session limit until 17:20): **new z defect —
  in z, precise mirror resonances form only at the ±360° box edges (68,020 edge-resonant vs 16 interior tunings over 1,616
  endpoints); crossing a resonance (detuning sign flip, a tiny physical move) needs a full-box z traversal → explains the
  'trapped bits'; 64% of beamsplitter tunings are pinned at the ±360 edge, which is not a bs period multiple.** Strongest
  untested variants: #1 adaptive any-multiple asinh tuning chart (identical to z at the edges) from the audition onward;
  #2 non-diagonal (HVP-Lanczos) preconditioning along the trajectory; #3 curvature-scaled perturbations. Earlier 'coordinates
  closed' claims rest on ≤ 6-min screens from shallow states (engine1c arm C matched z's metric by construction).
- 17:45 Berlin (Oct 16): Human approved: **S2fT (tested package 2cf29dd9…) on the 10 official Round 3 cases, official topology +
  optimizer seeds, Ferranti H100: jobs 478896–478905 (tasks r3s2ft-c<case>-<topo>)**, pending on priority. Purpose (report):
  direct per-case comparison of our final method with rank 1 on identical topologies. Next: profile the simulator
  (differometor 0.0.5: simulate.solve = dense jnp.linalg.solve).
- 17:55 Berlin (Oct 16): Human: profile the simulator (and a faster simulator as a report artifact) + test the tuning chart.
  Launched workflows wf_c3d850de-cce (simulator map/CPU profile/speedup design) and wf_ba7a3894-182 (tuning periodicity check,
  chart design, screen + 4 h rule); H100/A100 profile jobs `rank1/prof_sim.py` (XLA cost/memory analysis, HLO op histogram,
  profiler trace): Ferranti 478914, Galvani 2973273. differometor solves dense complex128 systems (simulate.solve =
  jnp.linalg.solve) for carrier, signal and noise; ≈3 GiB gradient memory per design.
- 18:25 Berlin (Oct 16): Mac restart (≈18:05) killed both SSH masters and the two research workflows before they saved results
  (wf_c3d850de-cce, wf_ba7a3894-182: empty journals). Human re-authenticated 18:15; keepalives restarted. R3 S2fT: c1–c3
  running (Ferranti), 7 pending. **Simulator profile, Galvani A100 (topology 1491006541; sb/bench/prof-a100): value_and_grad
  b8 0.84 s, 32 GFLOP, 274 GB accessed (0.12 FLOP/byte → memory-bound), temp 25.9 GB; value-only b8 0.82 s, 4.5 GFLOP, 94 GB,
  temp 15.7 GB — the forward alone costs as much as forward+backward. Only 7 LU factorizations (cusolver getrf) and 16/32
  triangular solves; the HLO is dominated by elementwise multiply/select/compare (1,886/1,013/866 in the forward).** Cause in
  differometor/simulate.py:109 and :278: `vmap(lambda i, x: lax.switch(i, FUNCTIONS, x))` — under vmap, lax.switch becomes a
  select over ALL component functions, so every component evaluates every function type. Levers: grouped per-type evaluation,
  one LU of the signal matrix shared by signal and noise solves, fewer materialised intermediates. H100 profile 478914 pending.
- 18:55 Berlin (Oct 16): **Tuning chart S2fTC built** (`debate7/build_s2ftc.py`; S2fT + mirror tunings in w with t = 1e-10·sinh(w),
  wrapped into [−90, 90] around the nearest 180° multiple; beamsplitter/angles/others in z; chart only where the box holds a
  full period window). **Checks: periodicity on the s2ft-856219336 design (−0.742) — mirrors exactly 180°-periodic (|ΔL| ≤
  4e-7), beamsplitter 'center' 254.558° (= 180/cos 45°), boundary angles insensitive; chart round trip on the real simulator
  loss −0.7423101 vs −0.7423098 direct (the near-0 representation is numerically finer than −360+δ); chain rule matches the
  bounded-space autodiff gradient (e.g. −1.26e-4/deg → −7.9e-10 in w); loss evaluation noise ≈3e-7.** Tests 4/4.
  **Rule fixed before data (report claim, not a submission): S2fTC is a real improvement iff on ≥ 12 direct pairs vs S2fT
  (same topology + optimizer seed + hardware): mean(S2fTC − S2fT) ≤ −0.02 and P(better) ≥ 0.8, no failures. Diagnostics: share
  of mirror tunings at resonance per sign, trapped-bit count at lock+10 and at the end.**
- 19:00 Berlin (Oct 16): **S2fTC (a3402c3a…, VALID) launched paired with S2fT:** Galvani 2973531–2973542 (12 P2 contexts, seed
  2026101501; S2fT partners exist on 10), Ferranti 479662–479665 (4 H100 S2fT contexts, seed 2026101801) → 14 direct pairs.
  Faster-simulator prototype delegated to a background agent (scratchpad/fastsim/).
- 19:55 Berlin (Oct 16): **Fast exact simulator prototype (copied to `.journal/day-review-20261011/fastsim/`).** Workload
  (topology 1491006541): signal systems N 765 / 696 / 696, carrier 296, 50 frequencies. The all-branch lax.switch is real
  (632,700 vs 24,823 needed component evaluations) but costs only ≈44 ms of ≈1 s per point on CPU; the real cost is four dense
  765/696 LUs ×50 frequencies, dense matrix rebuilds and dense backward terms. Fast path: grouped component evaluation, static
  + changing entries, exact unit-diagonal row elimination (LU 765→396, ≈13× fewer LU flops), one LU per system shared by signal,
  adjoint and covariance solves, shared LU between the identical amplitude/frequency blocks. **Equivalence (5 topologies × 8
  points): fast vs iteratively refined reference loss 9.7e-16, grad 1.6e-13; raw differometor itself is off by up to 7.4e-10
  (loss) / 2.4e-7 (grad) on the 765-wide system. CPU (M4 Max): 6.4–14× faster, 7.7–11.6× less temp memory.** GPU benchmark
  jobs: Ferranti 479679, Galvani 2973552.
- 19:50 Berlin (Oct 16): **fastsim v1 on GPU (Galvani A100, 2973552, partial): exact (loss 6e-12) and lean (value b8 10.1 vs
  94 GB accessed, temp 2.95 vs 15.7 GB) but 3–10× SLOWER: value b1 2.23 vs 0.231 s, value_and_grad b1 2.17 vs 0.183 s, value
  b8 2.76 vs 0.822 s; compile 43–121 s.** → GPU cost of v1 is latency/launch-bound (many small ops / scatters / sequential
  steps), not bytes. v2 agent re-targeted to GPU-shaped batched dense kernels. Running: R3 S2fT 9 on Ferranti (1 pending),
  S2fTC Galvani 2 running + 10 pending, Ferranti S2fTC 4 pending.
- 21:00 Berlin (Oct 16): **fastsim v2** (archived `.journal/day-review-20261011/fastsim/v2/`): v1's GPU slowness traced (static
  HLO census) to complex128 scatters, which XLA:GPU serialises (v1 172,516 serial trips/value call vs reference 9,061); v2
  routes complex gathers/scatters through f64 views (0 c128 scatters in value) and adds a static-pattern sparse LU of the Schur
  block (2–2.5% fill, 1,600–2,900× fewer LU multiply-adds, 48–62 levels). Exact: loss ≤1e-15, grad ≤4e-13 vs refined reference
  (5 topologies × 8). CPU (M4 Max) b4 value_and_grad: reference 12.6 s → v1 0.85 s → v2 0.12 s (≈100×), temp 17.4 GB → 0.6 GB.
  GPU benchmarks (reference, v1, v2d dense, v2 sparse, v2r) queued on A100 and H100.
- 22:25 Berlin (Oct 16): R3 S2fT first 3 (H100, official seeds): case 1 −0.407 (rank 1 −0.618), case 2 −0.603 (−0.544, ahead),
  case 3 −0.433 (−0.596). **fastsim v2 GPU scatter micro-benchmark refutes the serial-scatter hypothesis**: c128 scatter-add of
  1,000 indices 0.12 ms (A100) / 0.07 ms (H100), 0 while loops, same as the f64 view → v1's GPU slowness has another cause; the
  per-impl rows are still running (A100 2973736, H100 479694). S2fTC 16 runs all running (Galvani 12, Ferranti 4).
- 23:50 Berlin (Oct 16): **R3 S2fT 9/10 (H100, official seeds): −0.407 −0.603 −0.433 −0.449 −0.367 −0.425 −0.283 −0.391 −0.513,
  mean −0.430 vs rank 1 −0.556 on the same 9 cases (R3 leaderboard: rank 2 −0.444, rank 3 −0.238).** S2fTC 2 pairs vs S2fT:
  −0.005 (1969348101), −0.107 (2140138500). **fastsim v2 on H100, batch 1: value 0.1645 → 0.0057 s (29×, v2r 0.0055 s),
  value_and_grad 0.1176 → 0.0082 s (14×); temp memory 3.36 → 0.09 GB (37×); dense-LU v2d 4.6–8×.** Batch 8/32 rows pending.
- 01:15 Berlin (Oct 17): **R3 S2fT complete (10/10, H100, official seeds): −0.407 −0.603 −0.433 −0.449 −0.367 −0.425 −0.283 −0.391
  −0.513 −0.317, mean −0.419 (rank 1 −0.540, rank 2 −0.444, rank 3 −0.238 on the same cases); ahead of rank 1 on cases 2, 5.**
  S2fTC interim 9 pairs vs S2fT: −0.028 (SE 0.034), 5/9 better (rule needs ≥12; 5 more pairs running, ≈01:30). No failures.
  Noted 8 pending 'mast-gs' array jobs (2973839_*, submitted 00:26) under our Galvani user that this session did not submit (left untouched).
- 01:50 Berlin (Oct 17): **S2fTC final read (rule of Oct 16 18:55): 14 direct pairs vs S2fT, mean −0.0155 (SE 0.0245), P(better)
  0.74, 6/14 better, no failures → rule NOT met (needs ≤ −0.02 and P ≥ 0.8). Tuning chart: no detectable 4 h gain at this
  power (point estimate −0.016 ± 0.025); not closed — mechanism checks (resonance-side counts) still to analyse.**
  fastsim v2 GPU benches hit their 1.5 h limit (≈2 min compile per config); batch 1 complete (H100: value 29×, grad 14×;
  A100: value 19×, grad 5× for v2d). Relaunched b8/b32 on H100 (reference, v2, v2r), 3 h.
- 02:40 Berlin (Oct 17): **fastsim v2 H100 batch 8/32 (479782): value_and_grad b8 reference 0.507 s → v2r 0.0248 s (20×; 3.1 ms/
  design), b32 reference OOM (100.6 GB) vs v2r 0.0625 s (2.0 ms/design, 3.3 GB); value b32 1.668 → 0.043 s (39×). Best design
  throughput vs the reference's best (b8, 63 ms/design): ≈32×.** No runs of ours active; 'mast-gs' array (not ours) on Galvani.
- 02:55 Berlin (Oct 17): Human: use the fast simulator (once parity is verified) as the research engine and push toward the
  empirical upper bound / physical limits, rank 1 as orientation. Plan: (1) parity at scale — ≥50 random topologies + 209 real
  deep designs from 60 topologies (scratchpad/fastsim3/designs/designs.jsonl; deepest −0.742) on CPU and H100; (2) Objective
  swap (fastsim v2r core inside a genuine dfbench Objective so S2fT runs unchanged); (3) upper-bound runs on the 10 R3 cases with
  ≈30× throughput, larger populations and long horizons. Steps 1–2 delegated to a background agent.
- (Oct 17, morning) **fastsim3 parity (CPU, 75 topologies / 196 points incl. 31 real deep designs; archived
  `.journal/day-review-20261011/fastsim3/`): two defects found and fixed in the default engine — (1) the carrier solve
  (copied from differometor) loses dark-port amplitudes ~1e-18 of the largest at saturated points: differometor itself is
  off by up to 1.5e-3 in loss / 6.9e-2 in gradient at near-bound points (confirmed by a double-double truth check); fix = 3
  carrier refinement steps; (2) static-pivot growth 6.9e9 on topology 2140138500; fix = 2 refinement steps on every core
  solve (+ dense-LU fallback screen). Default engine vs refined reference: random 2e-16/2e-14, near-bound 5e-15/4.5e-11,
  designs 1.8e-10/1.2e-7 (below the float64 conditioning floor 2.3e-6/2.3e-3 at deep designs); feasibility never differed.
  Objective swap (make_fast_objective: genuine dfbench Objective with problem._eval_core replaced) verified; LC16Cleanroom
  runs unchanged (300 s CPU, 0 feasibility mismatches on replay).** GPU parity + benchmark pending (SSH re-auth needed).
- 08:50 Berlin (Oct 17): Human re-authenticated both clusters; keepalives restarted (keepalive-0850.log, keepalive-ferranti-0850.log).
  Launched fastsim3 GPU parity (6 shards, Galvani A100: 2973960–2973965; 55 topologies + 209 deep designs, gated on the default
  engine) and the corrected-engine benchmark on H100 (479903: differometor vs root:0:0 / root:3:0 / root:3:2 / dense:3:2 at b8/b32).
- 10:10 Berlin (Oct 17): **H100 benchmark of the corrected engine (479903, value_and_grad, designs/s): differometor b8 15.8 (b32
  OOM); root:0:0 (plain v2r) b8 323 / b32 511; root:3:0 (carrier refinement) 252 / 443; root:3:2 (default: carrier + core
  refinement) 204 / 334; dense:3:2 72 / 103.** → the exact default engine is ≈13× (b8) and ≈21× (b32 vs b8 reference) the
  reference throughput. GPU parity: 100/~320 checks done across 6 shards, 0 failures so far (2973960–65 running ≈1 h 15 m).
- 10:25 Berlin (Oct 17): **Fast-engine upper-bound campaign launched (human OK; stop if GPU parity fails).** S2fT unchanged on the
  fastsim3 default engine (fast_runner.py --fast --eval-equivalent) on the 10 R3 cases: Ferranti H100 official seeds 479915–479924
  (self-check 8 on cases 1–3; paired with the original-engine r3s2ft runs), Galvani seeds 2026101701/02 2974019–2974038. Wave 2:
  S2fT32 (`debate7/build_s2ft32.py`: N_CHAINS 32, DEME_SIZE 16, grad chunk 32; VALID) on the 10 R3 cases, seed 2026101701,
  Galvani (paired with fr3 seed 2026101701).
- 18:30 Berlin (Oct 17): **Fast-engine upper-bound campaign, Galvani A100 (30/30 success): S2fT on the fast engine reaches R3 means
  −0.486 (seed 2026101701) and −0.509 (2026101702) with median ≈600k evaluations per 4 h (original-engine S2fT on A100 ≈110k;
  original-engine H100 official seeds −0.419); S2fT32 (32 chains, seed 01) −0.501, ≈860k evals, −0.015 vs fr3 on paired seed.
  Best of the 3 fast runs per case: mean −0.546 (rank 1 −0.540) — best-of-3 is not a single-run score.** Caveat: the clean
  same-seed comparison is the Ferranti H100 official-seed fast runs vs r3s2ft (Ferranti SSH died; pending re-auth). GPU parity
  shards 0, 2–5 summarised (dense fallback vs refined ≤6e-9 loss); shard 1 without summary.
- 18:45 Berlin (Oct 17): **Clean same-seed comparison, Ferranti H100, R3 official seeds (10/10 success): S2fT on the fast engine
  −0.497 (≈820k–1.04M evals per 4 h) vs original engine −0.419 (≈180–200k evals) → Δ −0.079 (SE 0.022), better on 9/10;
  self-checks on cases 1–3 replayed 8 batches through differometor (loss_rel within the conditioning floor).** Across all 40
  fast-engine runs (3 seeds S2fT + 32-chain), R3 single-run means −0.486…−0.509; best of 4 runs per case: see below.
- 19:05 Berlin (Oct 17): **End-to-end rates, H100 fast run fr3-c1 (920k evals): audition 121 s (orig 639 s); pre-commit 33.5k steps
  ≈ 7.2 steps/s at 16 chains (2 calls of 8 → ≈69 ms/call vs 39 ms benchmark); commit→end batch 2 ≈ 19.4 steps/s (≈52 ms/call)
  for ≈67% of the run (orig: 67.9k main steps total).** → the realised gain (≈5× evals) is latency/overhead-bound, not throughput-
  bound; forwarded to the differometor-fast session. Launched (human: more runs per topology + long horizons): Galvani S2fT fast
  seeds 2026101703/04 on R3 (2974372–2974391, 4 h); Galvani 16 h fast runs, seed 2026101701 (2974392–2974401); Ferranti H100 8 h
  fast runs, official seeds (480384–480393).
- 19:30 Berlin (Oct 17): differometor-fast round 3 (branch round3-speed 5cdb310, 43 CPU tests): dfbench builds batched methods as
  vmap(jit(f)) → ≈13 ms/call of eager re-batching at batch 1–2 (fix: jit_objective_vmaps); GPU time tracks kernel count (v1 ≈4,000
  entry kernels; r3-root96/r3-scan/r3-inv ≈2,300–2,800). H100 benchmarks launched on Ferranti: latency + wrapper with/without CUDA-graph
  command buffers (480591) and speed/overhead at batch 8–128 (480592).
- 23:20 Berlin (Oct 17): **S2fTX built** (scratchpad/fused/: fused lax.scan K=32 Adam steps per dispatch after the commit, up to 4
  lineages + annealing clones from 0.75 (≤8 rows), jit_vmaps, one 16-chain call pre-commit, screen skipped with RNG draws kept;
  tests: K=1 step math = S2fT to 8.4e-14, logged entries feasible = fresh evaluation to 4e-16, end-to-end + self-check vs
  differometor 0 feasibility mismatches). **Rule fixed before data (research claim): S2fTX improves on S2fT-fast iff on ≥ 20 direct
  pairs (same R3 topology + optimizer seed + hardware) mean(S2fTX − fr3) ≤ −0.02 with P(better) ≥ 0.8 and no failures; also report
  evaluations_total per run.** Pairs: Ferranti H100 official seeds (10) + Galvani seeds 2026101701/02 (20).
- 23:30 Berlin (Oct 17): **S2fTX launched** (code archived `.journal/day-review-20261011/fused/`; differometor-fast 5cdb310):
  Ferranti H100 fused micro-benchmark 480619 and 10 official-seed runs 480620–480629 (self-check 8 on cases 1–2); Galvani seeds
  2026101701/02 2974831–2974850. Paired against fr3 (same topology + seed + hardware) under the rule of 23:20.
- 03:20 Berlin (Oct 18): **H100 fused micro-benchmark (480619): post-commit ms/step per-call b2/b4/b8 48.4/57.1/67.4; with jit_vmaps
  24.4/31.6/40.9; fused K=32 22.8/30.0/39.2 → the wrapper fix halves the post-commit step time, fusing adds ≈7%, extra rows cost
  ≈70% from b2 to b8.** Fast S2fT 4 h on R3 (Galvani): seed 03 mean −0.529 (seed 04: 7/10 in); single-run means −0.486/−0.509/
  −0.529 (A100), −0.497 (H100) → average ≈ −0.508. **Best 4 h fast run per case over 5–6 runs: mean −0.573 (rank 1 −0.540).**
  (Run dirs of the 19:00 wave are named l2d-fr3-*; pull script fixed.) Ferranti SSH died again ≈03:00.
- 03:40 Berlin (Oct 18): 8 h vs 4 h (H100, same seed, 4/10): −0.588 vs −0.568 (Δ −0.020; case 2 −0.762). **Night queue (human: use
  free lanes for new methods on the fast engine; nice 500, R3 cases), each paired with fast S2fT on the same topology + seed
  (screens, n = 10 per arm unless noted):** S2fTX-2 (fused loop + jit_vmaps, 2 lineages) Galvani seed 01 + Ferranti official
  seeds; S2fTC fast (tuning chart) seed 01; S2fTL fast (S2fT with commit from 0.42, `crlean-s2ftl`, VALID) seed 01; 2 h budget
  runs seeds 01/02 (best of two 2 h vs one 4 h at equal compute). Rule for each screen: Δ ≤ −0.02 with P(better) ≥ 0.8 →
  candidate for a ≥ 20-pair confirmation.
- 08:30 Berlin (Oct 18): **Overnight read (all R3 cases, fast engine, 0 failures).** Fast S2fT 4 h single-run means: A100 seeds
  01–04 −0.486/−0.509/−0.529/−0.530, H100 official −0.497. **S2fTX (fused loop + jit_vmaps + 4 lineages): A100 −0.529/−0.531,
  H100 official −0.551 (≈2.7M evals); vs fast S2fT on 30 direct pairs Δ −0.040 (SE 0.015), P 1.00, 20/30 better → rule of Oct 17
  23:20 PASSES.** 8 h H100 (9/10): −0.603, Δ −0.099 vs the 4 h run of the same seed (7/9 better). Best of two 2 h runs −0.491 vs
  one 4 h −0.503 (5 cases; splitting does not pay). 32 chains −0.015 (n.s.). Screens still running: S2fTX-2 (5 pairs, −0.013),
  S2fTC fast (3 pairs, −0.093), S2fTL fast (3 pairs, −0.106). **Best 4 h run per case across all arms: mean −0.608; best at any
  budget −0.638 (rank 1 −0.540).** 16 h runs still running.
- 08:45 Berlin (Oct 18): Human: push toward the empirical upper bound (deepest point per topology) on the fast engine. Queued S2fTX
  long horizons: H100 8 h official seeds 480790–480799; A100 16 h seed 2026101701 2975367–2975376. Delegated: S2fTX flags
  (--commit-start, --chart, --lr-final, --tail-lr-end) for stacking the screen winners, and a warm-start polish runner from the
  best known designs per topology (scratchpad/fused2/). mast-gs jobs: not ours, left queued (human).
- 08:55 Berlin (Oct 18): Filled queues (human: use all idle lanes): S2fTX 4 h on R3, Ferranti H100 seeds 2026101801/02 (20, nice 200),
  Galvani A100 seeds 2026101703/04 (20, nice 200; pairs with fast S2fT seeds 03/04). Galvani at 37 running (cap), Ferranti 8.
- 09:45 Berlin (Oct 18): SSH control sockets in ~/.ssh/cm were deleted at 09:15 while the masters still ran (cause not found; the
  cluster-run session denies it); orphan masters killed, human re-authenticated 09:25/09:33. **fused2 built** (archived
  `.journal/day-review-20261011/fused2/`; tests 13/13): S2fTX flags --commit-start/--chart/--chart-index/--lr-final/--tail-lr-end
  (defaults bitwise = S2fTX) and a polish runner (warm start from known designs, annealed fused Adam, perturbed/clone children
  adopted on improvement). **Finding: S2fTC's chart also wrapped the boundary bhbs tuning, which is NOT 180°-periodic (+180° moves
  the loss by +0.114 on one endpoint) → the S2fTC results are confounded; corrected set = `--chart-index mirrors`.** Also the
  1e-12 logit clip moves deep designs (−0.37415 → −0.37293 on one endpoint); polish imports without the clip. Launched: polish
  (chart, 4 h) on all 10 R3 cases from 146 known designs (deepest −0.815), Ferranti; stacked S2fTX (commit 0.42 + corrected chart)
  Ferranti official seeds + Galvani seeds 01/02 (20). Pairs vs S2fTX on the same seeds.
- 10:45 Berlin (Oct 18): **Donor experiments, predeclared before any data.** Finding: in all 10 H100 S2fTX runs every one of
  the 16 admitted chains is a library transplant (`admission: 16 from library, natives 0`), and the library (800 entries,
  237 topologies) is old-simulator depth (median −0.36, best −0.655) while fast runs reach −0.57…−0.82 per case. Human approved
  cancelling the queued S2fTX seed replicates (Galvani 14 pending of seeds 03/04, Ferranti 20 of 2026101801/02; 6 already
  running kept) and queueing the chain below so it runs unattended. Tools: `fused2/build_library.py` (base + deep designs, best
  4 per topology with loss gap ≥ 0.01, loss ≤ 0, exact C4 turns via a copy of lab/structgen/symmetry.py, lock_prior 0.5),
  `fused_runner.py --library`. Library v2 = v1 + 40 R3 designs × 4 turns (160; sha 7c0ccfcd65918d97); turns verified exact on
  the −0.8151 design (all four within 2.3e-4, feasible). Own-orbit exclusion keeps each target's own designs out.
  * **A1 audition check** (Galvani, 600 s, official seeds, v1 vs v2 on all 10 cases): v2 gives better starts iff the admission
    best merit is lower on ≥ 7/10 cases.
  * **E1 R3 transfer** (S2fTX 4 h, `--library lib-v2`): Galvani A100 seeds 2026101701/02 paired with S2fTX on the same seeds;
    Ferranti H100 official seeds paired with s2ftx-c*-o. Pass iff mean Δ ≤ −0.02, ≥ 70 % pairs better, no failures.
  * **Factory round 1** (clean, never sees R3): S2fTX 2 h, library v1, seed 2026101811, on 48 non-R3 topologies (30 = top-3
    nearest v1 donors per R3 case by rank_donors, 18 fresh random seeds, rng 20261018). **v3 = v1 + factory-1 designs.**
  * **E3** (Galvani seeds 01/02, 4 h, lib-v3) paired with S2fTX same seeds; same pass rule as E1. This is the generalisation
    result: donors built only on other topologies.
  * **Factory round 2** (same 48 topologies, lib-v3, seed 2026101812) → v4 = v3 + round 2; **E4** (seeds 01/02, lib-v4) paired
    with E3. Loop rule: continue the donor rounds iff the round gain E4 − E3 ≤ −0.01; otherwise stop.
  Priority: A1 and factory 1 first, then E1; the queued stacked xs runs move behind (nice 100). Dependencies via Slurm
  (build after factory afterany; E3/factory 2 after build afterok).
- 11:00 Berlin (Oct 18): Donor chain queued (CPU smoke of `--library lib-v2`: 960 entries loaded, run success). Galvani:
  A1 20 (`l2d-a1-*`), factory 1 48 (`l2d-fac1-*`), v3 build 2975952 (afterany factory 1), E1 20 (`l2d-e1-*`, nice 50), E3 20 and
  factory 2 48 (afterok v3), v4 build 2976041 (afterany factory 2), E4 20 (afterok v4); queued xs jobs moved to nice 100.
  Ferranti: E1 official seeds 480871–480880 (nice 50). Read with `python fused2/donor_read.py` in each cluster root.
- 14:35 Berlin (Oct 18): Galvani ignores `nice` (oldest-first with backfill): 9 stacked xs jobs started 11:08–12:51 ahead of
  factory 1; A1 ran as backfill. The 11 still-pending xs jobs now depend on afterany(all factory-1 jobs) + after(E1 start), as
  planned at 10:45. Factory 1 not started yet. A1 partial (5/10 cases): v2 lower admission merit on 2/5 (c1 0.175 → −0.037,
  c2 −0.339 → +0.848, c3/c5 ≈ equal, c4 0.211 → 0.660). Not yet readable; a possible mechanism to check: lock_prior 0.5
  lets the 144 transplanted R3 donors fill most of the 203-entry audition cap and displace v1 donors.
- 14:50 Berlin (Oct 18): **Correction (human): the new donors' lock_prior 0.5 was arbitrary; the intent is a bigger donor set,
  not a priority change.** Neutral value = 0.1986, the base prior that 527/800 v1 entries carry (no lock evidence); entries with
  lock evidence keep their higher priors as in v1, and the audition cap then selects among equal priors by transplanted merit.
  `build_library.py` default → 0.1986 (the pending v3/v4 builds read it at run time). **lib-v2n** (sha 66ba8fdd01934122) replaces
  lib-v2 (prior 0.5, kept on disk; its 5 completed A1 cases are recorded as superseded). Cancelled the still-pending jobs that
  pointed at lib-v2 (Galvani A1-v2 c6–c10 + E1 20: 2975895–2975903 odd, 2975953–2975972; Ferranti E1 480871–480880) and
  resubmitted as A1 `a1-cN-v2n` (10) and E1 with lib-v2n (Galvani 20, Ferranti 481145–481154). A1 rule now reads v1 vs v2n.
  Order kept: xs and E3/factory 2 now also wait for E1 to start. Rules otherwise unchanged.
- 19:30 Berlin (Oct 18): **Evening read (0 failures).** Factory 1: 21/48 done, all feasible, median −0.459, best −0.722; on the
  21 near topologies the fast 2 h design is 0.171 deeper than v1's best donor for that topology (18/21 deeper). A1 v2n 3/10
  (v2n lower on 2/3, small: c1 0.175→0.153, c2 −0.339→−0.317, c3 0.138→0.085). **16 h S2fT A100 seed 01: −0.514 vs the same
  seed at 4 h −0.486 (Δ −0.028, 5/10 better); case 2 is worse at 16 h (−0.597 vs −0.649)** — S2fT's schedule is
  budget-relative, so a 16 h run is a different trajectory, not a continuation; returns beyond 8 h look variance-dominated.
  8 h H100 S2fT complete: −0.586 (10/10). 8 h S2fTX H100 3/10: c1 −0.599, c2 −0.744, c3 −0.703 (4 h S2fTX −0.687/−0.596/−0.586).
  Stacked xs (commit 0.42 + mirrors chart) seed 01, 9 pairs vs S2fTX seed 01: Δ −0.040, 6/9 better (mean −0.573). Screens
  vs fast S2fT seed 01 (n = 10): ftc −0.045 (6/10; bhbs-confounded), ftl −0.021 (6/10), h2 +0.016/+0.013 (worse), x2 (2
  lineages) vs S2fTX −0.021 worse. Fast S2fT 4 h seed spread on A100: −0.486 … −0.530.
- 19:50 Berlin (Oct 18): **Continuation test, predeclared (human).** Question: does extra time pay more as a continuation of
  a finished 4 h run than as a stretched schedule? Continuation = `polish_runner.py` warm-started from that run's single best
  design only (1 lineage, defaults: LR 0.02 → 0.0005 geometric, noise/reopen/clone children, no chart; fresh Adam moments), same
  optimizer seed and hardware. Arms (10 R3 cases each): Galvani A100 seed 2026101701, +12 h on fast S2fT 4 h (vs 16 h stretched
  fr3L16) and on S2fTX 4 h (vs 16 h xL16); Ferranti H100 official seeds, +4 h on fast S2fT 4 h (vs fr3L8) and on S2fTX 4 h (vs
  xL8). Rule per arm: continuation beats stretched iff mean Δ ≤ −0.02 and ≥ 7/10 better; also reported vs its 4 h start.
  Start files `fused2/cont-{fr3,s2ftx}-{01,o}.jsonl` (10 designs each).
- 20:40 Berlin (Oct 18): **Dataset-track experiments, predeclared (human: queue runs toward a cross-band deep-design dataset
  and paper).** `fused2/verify_designs.py`: value_and_grad of each design under plain differometor, the refined reference
  (3 refinement steps) and the fast default engine (CPU smoke on two deep R3 designs: plain loss rel 3e-8 / grad 2e-5, fast
  1e-11 / 1e-9).
  * **Run-length pilot** (Ferranti H100): S2fTX defaults (library v1) on 40 fresh random topologies (`pilot_topos.txt`, rng
    20261019, none in v1/R3/factory) × budgets 15/30/60/120 min, seed 2026101901. Production run length = the budget with the
    most designs below −0.399 (the competition corpus's best) per GPU-hour; ties → longer. With factory 1's 18 fresh
    topologies this is the unbiased depth estimate vs the official corpus (median +0.702, best −0.399).
  * **Verification** (CPU jobs): R3 designs (146) now; factory 1 after it finishes; pilot after it finishes. A design is
    releasable iff feasibility agrees across all three cores and the fast loss is within 1e-8 relative of the refined
    reference. Report the plain-differometor loss/gradient error distribution on deep designs (the "1.5e-3 at saturation"
    question).
  * **Accuracy screen** (Galvani A100, seed 2026101701, 10 R3 cases): S2fTX on the unrefined fast engine (carrier/core
    refinement 0) vs S2fTX seed 01, same time budget, evaluations reported (unrefined is faster per kernel). If unrefined is
    worse by ≥ 0.02 on ≥ 7/10 → solve accuracy limits optimization depth; otherwise it is a reporting-precision matter only.
  Queued 20:50: Galvani verify-r3 2976778 (cpu), verify-fac1 2976779 (afterany factory 1), accuracy screen 2976780–2976789;
  Ferranti pilot 160 jobs (`l2d-pil{900,1800,3600,7200}-<topology>`), verify-pilot 481715 (cpu, afterany pilot).
- 07:45 Berlin (Oct 19): **Overnight read.** Factory 1 48/48 feasible: fresh random topologies (18) median −0.494, best
  −0.621, 15/18 below −0.399 (official corpus best); donor-near (30) median −0.487, best −0.722. **A1 v2n 4/10 (not shown);
  E1 (lib-v2n, 20 pairs vs S2fTX seeds 01/02) Δ +0.011, 55 % better → no pass** (pairs ±0.1: donors change the basin, not the
  mean depth). 16 h S2fTX A100 −0.589 vs 4 h −0.529 (Δ −0.060, 9/10); 8 h S2fTX H100 −0.556 vs 4 h −0.551 (Δ −0.005).
  **Accuracy screen: unrefined engine −0.548 vs −0.529 (Δ −0.018, 8/10 better, 1.52× evaluations) → by the 20:40 rule solve
  accuracy does not limit depth; the saturation error is a reporting-precision matter.** Polish (6/10): every case below the
  best known start (c1 −0.714, c2 −0.828, c3 −0.628, c4 −0.601, c5 −0.615, c6 −0.625; mean gain ≈ −0.025). Stacked xs seed 01
  complete: −0.559 vs −0.529 (Δ −0.029, 6/10). **Failure: the v3 build job (2975952) timed out at 45 min (no output; the
  build takes 28 min on the Mac CPU, slower on a 2-CPU node), so E3/factory 2 never became eligible and Galvani ran 25/36
  lanes overnight.** Fix: v3 built locally (sha aec4b72c6a1d26ab, 800 + 192 entries), uploaded to both clusters, E3/factory-2
  dependencies cleared (68 jobs; 9 E3 started at once); v4 build resubmitted with 4 h (2977822, afterany factory 2) and E4
  re-pointed. Galvani verify jobs never got a CPU node: cancelled, verification runs on the Mac (R3 + factory 1). Ferranti ran
  none of our jobs overnight (kept queued, human).
- 09:30 Berlin (Oct 19): **Verification (Mac CPU, 194 designs: R3 146 + factory 48), three cores.** Feasibility agrees on all
  194; all 194 releasable (fast vs refined loss ≤ 4.4e-10 rel). Plain differometor vs refined: loss median 1.1e-7, p95 4.1e-6,
  max 4.1e-5 rel; gradient median 9e-6, p95 3.3e-3, max 0.26 (topology 829151096). So on deep designs the plain loss is
  accurate to ~5 digits, while plain gradients can be badly off at a few points. **GraviTune re-score (session eb1bbb24,
  interim):** best full-grid 3×3 design −0.4068 on the competition loss; the deepest designs are pruned graphs (best −1.135,
  direct differometor evaluation). **Loss-removal test** (`fused2/prune_test.py`, 10 R3 designs): zeroing the fixed 5 ppm loss
  on transparent mirrors (R ≤ 1e-6, ~15/design) gains ≤ 0.02 and breaks feasibility on some; zeroing all losses → circulating
  power explodes (infeasible). Optical loss is not the pruning lever; the next hypothesis is power constraints of transparent
  template mirrors (soft side 2 kW) — pruning study proposed as its own session.
- 14:50 Berlin (Oct 19): **Continuation test (Galvani, A100 seed 01).** S2fT arm (9 pairs): 4 h + 12 h continuation −0.557 vs
  16 h stretched −0.511 (Δ −0.046, 7/9 better) → **continuation beats stretched (rule PASS)**; gain over the 4 h start −0.061.
  S2fTX arm (10 pairs): continuation −0.571 vs 16 h stretched S2fTX −0.589 (Δ +0.018, 3/10) → no pass; gain over 4 h −0.042.
  So the stretched schedule wastes time for S2fT but not for S2fTX. **E3 (17/20 pairs): lib-v3 (factory-only donors) vs S2fTX
  Δ −0.012, 53 % better → no pass so far.** Factory 2 (21/48, lib-v3, same topologies as factory 1, new seed): median −0.559;
  paired vs factory 1 Δ −0.036, 15/21 deeper (donor round helps on the factory topologies; seed differs). Ferranti refuses
  logins server-side ("no authentication methods enabled") since ~14:30; probing stopped.
  **Sensitivity smoke (2 R3 designs, fast engine):** perturbing all parameters by 1e-9 of their box width moves the loss by
  0.04–0.65 and drops feasibility to 38 % on one design; tunings only by 1e-9 (≈ 7e-7°) moves it ≤ 3e-3; at 1e-6 of the box
  both collapse (loss +2.5…+8). Box-relative noise is unphysical for saturated reflectivities (1 − R ≈ 1e-12), so the check is
  being redone in physical units (reflectivity in logit, tunings in degrees, others relative).
- 15:20 Berlin (Oct 19): **Sensitivity in physical units (`fused2/sensitivity_designs.py`, 2 R3 designs, K = 16).** Static
  (reflectivity in logit, mass/length/power/db relative): 1e-4 → |Δloss| ≤ 4e-4, all feasible; 1e-3 → ≤ 0.018, feasible
  56–75 %; 1e-2 (typical coating tolerance) → up to +1.27, feasible 12–38 %. Phase (tuning/angle, degrees): 1e-6° (~3 fm)
  → ≤ 0.005 but feasible only 63–94 %; 1e-4° (~0.3 pm) → +1.3…+1.4, feasible 0–75 %. Reading: the deep designs sit on
  their power limits, so tiny changes flip feasibility; loss itself is stable to ~1e-4 relative static error. Predeclared
  per-design tolerance for the dataset: the largest size at which ≥ 90 % of perturbations stay feasible and |Δloss| ≤ 0.01,
  per family. Running all 194 designs on the Mac.
- 15:45 Berlin (Oct 19): **Robust track, predeclared (human: implement per-design tolerance and a robust track).**
  `fused2/tolerance_report.py` turns sensitivity rows into per-design tolerances (15:20 rule). `fused_runner.py
  --power-margin M` scales the hard/soft/detector power limits by M for the whole run (base_problem module thresholds,
  read at trace time by both engines), so every logged design is feasible at M × the limits and therefore at the limits.
  Experiment R1 (Galvani A100, S2fTX 4 h, seed 2026101701, 10 R3 cases): M = 0.5 and M = 0.9, paired with S2fTX seed 01;
  endpoints then go through sensitivity_designs.py. Rule: the robust track is the dataset default iff its median tolerance
  improves ≥ 10× in at least one family while the mean true loss is ≤ 0.05 worse; report the depth–tolerance trade-off
  either way.
  Queued 16:20: R1 robust track 2979950–2979969 (`l2d-rob{0.5,0.9}-cN-2026101701`). CPU smoke (300 s, M = 0.5): limits halved
  in result.json, endpoint feasible at the true limits. Sensitivity of R1 endpoints and of the paired S2fTX seed-01 endpoints
  runs on the Mac when R1 finishes.
- 19:20 Berlin (Oct 19): **Factory 2 complete (48/48 feasible): paired vs factory 1 Δ +0.0007, 25/48 deeper (median −0.488 vs
  −0.489)** → the 15:00 partial (−0.036 on 21) was an early-finisher artefact; a second donor round does not deepen factory
  designs. Library v4 built on a 4 h job in 1 h 16 min (the original 45 min limit would have failed again). E3 c1/01, c2/02,
  c10/02 FAILED with SIGBUS (exit 7:0), all on galvani-cn201 → node fault; resubmitted 2980774–2980776 excluding cn201, and
  E4 (20 pending) now excludes cn201. Robust track R1 (20) running; sensitivity GPU job 2979970 at 78/194 rows. Ferranti
  login node down (human). **Mac freeze wiped the session scratchpad** (local working copies, raw verification rows): data
  restored from Galvani into `.journal/day-review-20261011/fused2/data/`, verification re-run on Galvani (2980778), and the
  post-competition evidence is now tracked in git (a074579) and pushed to the private remote.
- 19:35 Berlin (Oct 19): **Pruning study interim (session f3a35bf9): GraviTune's deep simplified designs (−1.135 … −0.77) are a
  differometor artefact.** differometor 0.0.5 build.py injects vacuum noise at unused mirror/beamsplitter ports but not at
  unused directional-beamsplitter (circulator) ports; GraviTune's simplification deletes neighbours of circulators and leaves
  open, noiseless circulator ports. With vacuum added there (`fused2/vacfix.py`) the top designs re-score −1.135 → +0.610,
  −1.096 → +0.547 (all worse than the reference); embedding a child in its parent template with deleted optics as absorbers
  reproduces the vacuum-correct value exactly. The competition template has no open circulator ports, so our scores and the
  corpus are unaffected; the defensible GraviTune best is the full-grid −0.407 (session reports −0.503 as the physically
  valid best after the full re-score; to confirm). Note copied to `fused2/prune/interim-20261019.md`.
- 21:40 Berlin (Oct 19): **Robust track R1 (10 R3 cases, S2fTX 4 h, seed 01): margin 0.9 → −0.512 vs −0.529 (Δ +0.018);
  margin 0.5 → −0.140 (Δ +0.389).** Halving the power limits costs most of the depth (consistent with the pruning study:
  depth is set by the 3.5 MW hard-side limit). Tolerances of the R1 endpoints vs the paired S2fTX endpoints: sensitivity job
  2981102. **Sensitivity 164/194 (partial):** static tolerance 1e-4 on 113, 1e-3 on 1, < 1e-4 on 50; phase tolerance 1e-6°
  on 57, < 1e-6° on 107; at 0.1 % static error the median design stays feasible in 50 % of draws. Exported results 372 rows.
  Pruning study committed (e3e7860): legitimate pruning +0.006–0.015 (loss removal); GraviTune physical pruned best −0.503.
- 00:40 Berlin (Oct 20): **Transfer test T1, predeclared (human: schedule the first runs that validate whether the approach
  transfers).** Target: other GraviTune frequency bands with the same 3×3 template (differometor-fast 6025ae7, band registry;
  deployed to Galvani as `differometor-fast-bands/`, the running chain keeps its version). Bands (all verified for the
  default engine): 29_166 (29–166 Hz), supernova (200–1000 Hz), post_merger (800–3000 Hz). Topologies: the 10 R3 cases.
  Arms: **A** S2fTX defaults with library v1 (broadband-derived donors, transplanted across bands); **B** S2fTX with an empty
  library (natives only). Seed 2026102001, budget 2 h, Galvani A100; 3 bands × 2 arms × 10 = 60 runs (`l2d-t1{A,B}-<band>-cN`).
  `fused_runner.py --band` (result.json records band). Questions and rules: (Q1) does the pipeline reach deep designs on
  other bands? report per band the median loss, the share below 0 (better than the band's Voyager reference) and, once
  re-scored, GraviTune's best for that band; (Q2) do broadband donors transfer across bands? A beats B on a band iff mean
  Δ ≤ −0.02 and ≥ 7/10 pairs better; report per band and pooled (30 pairs).
  Queued 00:50 (Oct 20): T1 60 runs (`l2d-t1{A,B}-<band>-cN`, PYTHONPATH differometor-fast-bands) gated afterok on a 600 s
  GPU smoke 2981641 (post_merger, empty library) checked by `fused2/check_result.py` (status success, finite best,
  band recorded). The first smoke (2981580) had broken quoting in its inline check and was cancelled before it ran.
- 00:55 Berlin (Oct 20): **Sensitivity complete (194 designs):** static tolerance 1e-4 on 133, 1e-3 on 3, < 1e-4 on 58; phase
  1e-6° on 65, < 1e-6° on 129 (`fused2/data/tolerances194.jsonl`). **Repo fix:** the global `data/` and `results/` ignore
  rules had silently excluded `fused2/data/` from a074579 (designs, libraries, run results); now negated and committed
  (b7cfb0d, 13 files verified with git ls-files). T1 smoke 2981641 running.
- 08:30 Berlin (Oct 20): **Overnight read (Galvani; Ferranti login node still down).**
  * **T1 transfer (60 runs, 0 failures; smoke gate PASS).** Broadband donors transfer across bands strongly. A (S2fTX + library
    v1) vs B (S2fTX, empty library), 2 h, 10 R3 topologies: 29_166 A median −0.766 (best −0.848, 10/10 below 0) vs B −0.027
    (6/10), Δ −0.725, 10/10; supernova A −0.945 (best −0.989) vs B −0.070, Δ −0.843, 10/10; post_merger A −0.954 (best −0.991)
    vs B −0.362, Δ −0.638, 10/10. Pooled Δ −0.736, 30/30 → **Q2 rule PASS on every band.** Caveat: B is S2fTX without its
    design-defining library (natives path), a weak baseline; a stronger no-donor baseline and three-core verification on the
    band grids are still needed, and GraviTune's per-band best for Q1 is not yet re-scored.
  * **E3 complete (20 pairs): Δ −0.003, 50 % → no pass. E4 vs E3: Δ +0.005, 45 % → donor loop stops** (rule 10:45 Oct 18).
  * **Robust track R1 tolerances (sensitivity on the 30 endpoints):** by the predeclared rule (median tolerance ≥ 10× at
    ≤ 0.05 depth cost) neither margin passes — M = 0.5 reaches median static tolerance 1e-3 but costs 0.389; M = 0.9 keeps
    median static tolerance 1e-4. Observed (not predeclared): feasibility under perturbation is fixed by M = 0.9 — share of
    perturbed designs still feasible at 1 % static error 1.00 vs 0.28 for S2fTX, at 1e-6° phase 1.00 vs 0.88, at 1e-4° 0.76 vs
    0.59 — at a depth cost of 0.018. The remaining tolerance limit is the loss change itself, not feasibility.
  * **Verification re-run (194 designs):** 0 feasibility disagreements, fast vs refined ≤ 5.6e-10, plain ≤ 6.4e-5 (reproduces
    the lost Oct 19 rows). Exported 456 Galvani results (`data/results/galvani-20261020.jsonl`).
- 09:10 Berlin (Oct 20): **T1 follow-ups, predeclared (human: queue the stronger no-donor baseline, band verification and
  the remaining bands).** Cross-field testbeds (O2/O3/F1 in docs/research/2026-10-19-transfer-testbeds.md) have NOT run;
  T1 is that plan's O1(a), inside the competition simulator.
  * **V-bands:** three-core verification of all 60 T1 designs on their band grids (`verify_designs.py` now groups by
    (topology, band); smoke: supernova −0.90408 plain vs refined 8e-9, fast 6e-12). Release rule as for broadband.
  * **Controls on the 3 T1 bands × 10 topologies, seed 2026102001:** **B8** = empty library, 8 h (4× A's compute); **C** =
    shuffled-donor library (`fused2/shuffle_library.py`: v1 with each donor's values permuted among its keys of the same
    property; sha 1e37eafa122bec30), 2 h. Readings: donors beat compute iff A (2 h) beats B8 by mean Δ ≤ −0.02 with ≥ 7/10
    per band; donor *structure* matters iff A beats C by the same rule (if C ≈ A, the gain is value marginals, not designs).
  * **Band sweep (dataset coverage, Q1):** arm A on the 15 other default-engine bands (narrow_post_merger, continuous_2..10,
    166_954, 954_5500, 1379_2753, 2753_4126, 4126_5500) × 10 topologies, 2 h (150 runs). The 7 dense-only bands follow once
    the queue drains (Galvani 300-job submit cap).
  Queued 09:20: verify-bands 2982141; C 30 (l2d-t1C-*), B8 30 (l2d-t1B8-*), band sweep 150 (l2d-t2A-*).
- 10:30 Berlin (Oct 20): **Cross-field testbeds (human: queue the tests on other fields).** Nothing was installed for them, so
  three sessions build adapters with predeclared protocols and CPU smoke tests: O2 photonics inverse design (local_4dd87a9a),
  O3 PyTheus quantum-optics graphs (local_21e350cb), F2 synthetic market with planted optimum (local_fc7ddaeb). F1 (Heston on
  real surfaces) waits for a data decision. **F2 ready and queued:** lab/transfer/f2_market (protocol
  docs/research/2026-10-20-f2-market-protocol.md; arms cold / restarts / donor / shuffled at equal compute), deployed to
  Galvani `sb/transfer/f2_market`, 66 CPU jobs on cpu-galvani via `lab/transfer/submit_stages.sh` (stages A archive → B merge
  → C 32×4×3 primary runs; D → E → F jitter-8 secondary), ~48 CPU job-hours.
- 11:00 Berlin (Oct 20): **O3 ready and queued:** lab/transfer/o3_pytheus (JAX perfect-matching objective validated against
  PyTheus; arms cold / restarts / library / shuffled; protocol docs/research/2026-10-20-o3-pytheus-protocol.md). Deployed to
  Galvani `sb/transfer/repo` (module layout kept), 29 CPU jobs on cpu-galvani (A 4 archive shards of 48 n=8 d=3 instances →
  B merge → C 24 test instances × 4 arms × 5 seeds), job file `jobs-galvani.txt` = jobs.txt with the venv python swapped
  for the cluster venv (jax + numpy only). `submit_stages.sh` takes an optional job file.
- 11:30 Berlin (Oct 20): **O2 ready and queued:** lab/transfer/o2_photonics (ceviche/invrs-gym inverse design; protocol
  docs/research/2026-10-20-o2-photonics-protocol.md; fidelity checks incl. 20/10 nm re-simulation). Galvani venv
  `sb/transfer/repo/.venv-o2` (python 3.11, requirements.txt pinned: jax 0.10.2, invrs-gym 1.6.2, ceviche 0.1.3); 20 CPU jobs
  on cpu-galvani (A 3 archive shards → B fidelity gate → C 16 test jobs × 5 seeds), 10 CPUs / 24 GB / 4 h each, ~42 job-hours.
  All three cross-field chains (F2 66, O3 29, O2 20 jobs) now wait for the two cpu-galvani nodes; the first F2 job started.
- 10:35 Berlin (Oct 20): **Shuffled-donor control C (19/30 in):** donor *structure* carries the transfer. 29_166: A −0.766 vs
  C −0.051 (B −0.027), A − C −0.675, 10/10; supernova: A −0.947 vs C −0.363 (B −0.079), A − C −0.483, 9/9 → structure rule
  PASS on both bands so far (post_merger pending). Shuffled values help a little on supernova (C − B −0.35) but recover
  under half the gain. **Band verification 52/60:** 0 feasibility disagreements, fast vs refined ≤ 6.7e-11, plain ≤ 1.4e-5,
  stored loss = refined to 2.4e-10 → the band depths are numerically real. Cross-field chains: first F2 archive job running;
  O2/O3 waiting for the 2 cpu-galvani nodes. (Clock note: entries 09:10–11:30 today were stamped ahead of the actual time.)
- 10:55 Berlin (Oct 20): **Claim "deeper across all bands" (human).** Needs (a) GraviTune's best per band re-scored on our
  band objective — proposed as its own session (card task_8a8af3b2: all bands, full-grid and vacuum-corrected pruned designs
  separately), and (b) our designs on every band: 3 (T1) + 15 (t2A sweep, queued) + 7 dense-only bands via
  `fused2/dense_sweep.sh` (70 runs, kind=dense), submitted by a one-line job after the 8 h controls once the queue is below
  Galvani's 300-job submit cap (a local wait loop submits that job when room appears).
- 11:10 Berlin (Oct 20): **Queue trim (human-approved), amendment logged before any B8 result exists.** B8 rule changes from
  per band (≥ 7/10) to pooled over all completed pairs: donors beat compute iff A (2 h) beats B8 (8 h) by mean Δ ≤ −0.02 with
  ≥ 70 % of pooled pairs better (23 pairs: 29_166 and supernova 10 each, post_merger c1–c3). Cancelled the 7 pending B8
  post_merger jobs (c4–c10), the 74 pending band-sweep jobs for topologies c6–c10 (sweep is now 5 topologies per band: c1–c5,
  plus narrow_post_merger c6 already running), and deferred F2's secondary stage (D/E/F, 25 jobs; jobs.txt keeps it). The
  dense-band sweep runs at 5 topologies (35 runs). GraviTune all-bands re-score session started (local_018c115d).
  Actual cancellations 11:15: 6 B8 post_merger (c4 had started), 73 sweep (one c6–c10 job had started), 25 F2 secondary = 104; queue now 202 jobs.
  Dense-sweep starter 2982774 (afterany all B8 jobs) runs dense_sweep.sh (5 topologies) when it starts.
- 12:30 Berlin (Oct 20): **Cross-field chains moved to idle GPU nodes (human: only if available and idle).** cpu-galvani has
  64 cores and 87 other pending jobs (test-only start estimate Nov 8); 2080 nodes are mostly allocated/drained (estimate
  Oct 29); **v100-galvani was idle (122 free CPUs, start now)** and its partition QoS (gpunormal) counts separately from
  our A100 lanes. Pending O2 (20) and O3 (29) chains cancelled and resubmitted on `v100-galvani,2080-galvani` with 1 GPU each
  for CPU work (`submit_stages.sh` GRES option); F2's running archive shards 1–2 kept on cpu-galvani, its 5 pending shards,
  merge and 32 evaluation jobs resubmitted there (merge waits on the 2 running + 5 new shards). Within minutes: 3 O2 and 1
  O3 archive jobs running on cn057/cn060.
- 14:40 Berlin (Oct 20): **Testbed chain failures, fixed.** O3 archive jobs (4) FAILED at once: the deploy excluded the
  output folder `campaign/` and factory.py does not create it. O2 archive jobs (3) ended OUT_OF_MEMORY after ~9 min (MaxRSS
  26.4 GB vs 24 GB requested; 8 ceviche workers). Both chains were blocked (DependencyNeverSatisfied); created the output
  folders on Galvani and resubmitted O2 (MEM 64 GB) and O3 on v100/2080. F2 archive shards 3–7 running on V100.
- 19:40 Berlin (Oct 20): **O3 complete (480 runs): transfer NOT supported** by its predeclared rule (docs/research/
  2026-10-20-o3-pytheus-result.md): lock rates cold 0.842 / library 0.900 / shuffled 0.917 / restarts 0.800; library vs
  cold 44/67 paired (p 0.036, wrong direction); library ≈ shuffled; library ≫ restarts (91/21). Near-single-basin family at
  n = 8, d = 3. **F2:** 5 archive shards TIMEOUT at 3 h on V100 CPUs (slower than the laptop estimate) after saving 54 of
  64 archive instances; deviation: proceed with the 54-instance archive (merged), 32 evaluation jobs resubmitted with 8 h
  limits. **O2:** OUT_OF_MEMORY again at 64 GB (MaxRSS 70.5 GB, growing with time → leak); sent to the O2 session to fix.
- 20:00 Berlin (Oct 20): **GraviTune all-bands re-score complete** (session local_018c115d; docs/research/
  2026-10-20-gravitune-bands-rescore.md, summary docs/research/data/2026-10-20-gravitune-bands-rescore.json): all 5,901
  files cached (tools/gravitune_cache, gitignored, 6.6 GB), 57,163 3×3 runs indexed, 26 bands re-scored on our band
  objective (full-grid top 50 per band; pruned designs vacuum-corrected). Ours vs GraviTune best (physical):
  broadband −0.830 vs −0.413; 29_166 −0.848 vs −0.183; supernova −0.989 vs −0.884; post_merger −0.991 vs −0.902;
  sweep so far (not yet band-verified): narrow_post_merger −1.072 (median −1.061, n 7) vs −0.933; continuous_2 −0.952
  (median −0.918, n 5) vs −0.151; continuous_3 −1.075 (median −0.963, n 5) vs −0.307. GraviTune is deepest on the
  low-frequency bands 4_8 (−1.341) and 5_10 (−1.164); our dense-band sweep for those is still to run. Also committed:
  the 3×3 → 4×4 transfer study outputs (docs/research/2026-10-20-size4-transfer.md, lab/transfer/size4).
- 20:20 Berlin (Oct 20): **vacfix.py bug (found by the all-bands re-score session):** the patched build module kept its own
  copy of differometor's LINKING_FUNCTIONS registry, so vacuum-corrected values could depend on evaluation order. Fixed with
  one line (share `_b.LINKING_FUNCTIONS`); the re-score's independent `tools/gravitune_vacuum.py` (regression-tested)
  reproduces the pruning study's headline (GraviTune broadband pruned physical best −0.503), so its conclusions stand.
  Also fixed in the re-score tools: topology lookup (`_tables()`, 400/400 vs dataset.h5) and `inter_cell_equal` runs
  (direct evaluation, ≤ 3e-6 vs stored). O2: the memory leak reproduces (~18 MB per evaluation); the fix is being confirmed.
- (Oct 20, evening) **T3 fresh-topology band replication, predeclared (human: make findings sound).** T1 used the 10 R3
  topologies; T3 repeats it on 10 fresh random topologies (first 10 of `pilot_topos.txt`: never in library v1, R3 or the
  factory) on the same 3 bands (29_166, supernova, post_merger): arm A (library v1) vs arm B (empty library), 2 h, seed
  2026102003, Galvani A100, 60 runs (`l2d-t3{A,B}-<band>-pN`). Rule as T1 Q2: A beats B on a band iff mean Δ ≤ −0.02 and
  ≥ 7/10 better; pooled over 30 pairs reported too. Also started: Finesse 3 cross-check session (local_b56f4c6c) and
  mechanism-analysis session (local_86265467).
- 23:20 Berlin (Oct 20): **B8 control complete: broadband donors at 2 h beat no donors at 8 h (4× compute) on all 24 pooled
  pairs, mean Δ −0.632** (29_166 −0.601 10/10; supernova −0.575 10/10; post_merger −0.849 4/4) → pooled rule PASS: the
  transfer gain is not a compute effect. **Finesse 3 cross-check complete** (docs/research/2026-10-20-finesse-crosscheck.md,
  lab/finesse_check): all 19 designs reproduce (competition loss ≤ 6.3e-5, carrier powers ≤ 1e-10, all power limits
  hold); the only modelling difference is vacuum at open circulator ports (none in our designs; Finesse scores GraviTune's
  pruned designs +0.61/+0.66/+0.71 = our vacfix values to 2e-9). Deep designs are ill-conditioned: Finesse's default KLU
  ordering returns wrong values on 2/19 (always worse) → quote refined or ordering-checked losses. **Band sweep so far
  (unverified until versweep):** continuous_2..9 best −0.95…−1.09 (GraviTune best −0.15…−0.51), narrow_post_merger −1.072.
  **O2 redeployed** with the leak fix (steady ~0.55 GB per worker; 20 jobs, 10 CPUs / 32 GB / 10 h on V100 nodes).
- 00:20 Berlin (Oct 21): **Mechanism analysis complete** (docs/research/2026-10-20-mechanism-analysis.md, 138 designs,
  lab/mechanism): depth is beyond-passive optomechanical gain (mainly signal amplification), all deep designs fill the same
  3.5 MW / 2 kW caps; one recurring skeleton (series-circulator arm pair + detuned 10 g mirror cavity) re-tuned per band;
  band endpoints keep 84 % of their donor's discrete wall/open pattern — the discrete skeleton is what transfers.
  **differometor-fast perf-footprint branch** (local commits 96f424d, 70fe20e, 9f1ee5f; docs/performance.md): bitwise-
  identical defaults (trace sharing 13.5 → 5.8 s trace; canonical noise plan) and opt-in startup caches; CPU startup per
  topology 42.8 → 32.8 s by default, 12.5 s with a warm cache; GPU parity of joint_entries pending.
- 07:20 Berlin (Oct 21): **F2 complete (384 runs): transfer SUPPORTED** by all three predeclared criteria
  (docs/research/2026-10-21-f2-market-result.md): lock rate cold 0.021 / donor 0.312 / restarts 0.073 / shuffled 0.021;
  donor − cold +0.292 [0.146, 0.448]; donor − restarts +0.240 CI > 0; donor − shuffled +0.292 CI > 0; equal out-of-sample
  gaps. Deviation: 54/64 archive instances. With O3 (cold 0.84, no transfer) this fits "transfer gain tracks cold-start
  ruggedness". **Band sweep: all 15 default-engine bands done** (best −0.96…−1.12, medians −0.87…−1.09; GraviTune bests
  −0.15…−0.93); 35 dense-band runs still queued; versweep waits for them. **T3 fresh topologies (12 of 30 pairs):** A beats
  B on 12/12, pooled Δ −0.720 (29_166 −0.731, supernova −0.508, post_merger −0.921). O2: archive + fidelity gate passed,
  16 test jobs running/queued. Ferranti: re-auth requested.
- 07:50 Berlin (Oct 21): **Depth push on bands, predeclared (human: can the bands go deeper?).** Bands 29_166, supernova,
  continuous_5; designs `fused2/data/depth/<band>.jsonl` (best per topology from t1A/t2A/t3A). Seeds 2026102101–04.
  * **D1 saturation:** S2fTX 8 h (library v1) on each band's 3 best topologies (9 runs) vs those topologies' 2 h best.
  * **D2 polish:** `polish_runner.py --band` 4 h warm start from the best design of each band's 5 best topologies (15 runs).
  * **D3 more topologies:** arm A 2 h on 20 more fresh topologies per band (pilot_topos 11–30; 60 runs).
  * **D4 band-native donors:** 5 fresh topologies (pilot_topos 31–35) × {library v1 + that band's designs with turns
    (`lib-band-<band>.json`), library v1} 2 h (30 runs).
  Readings: a lever "still pays" iff it improves the band's best or the paired mean by ≥ 0.05 (D1 vs same-topology 2 h,
  D2 vs its start, D3 best-of-25 vs best-of-5); otherwise the band is near saturation for that lever. D4: band-native beats
  v1 iff pooled mean Δ ≤ −0.02 with ≥ 70 % of 15 pairs better.
  Queued 08:00: D1 9, D2 15, D3 60 (l2d-d{1,2,3}-<band>-<topology>); D4 follows once lib-band-<band>.json are built.
  Queued: D4 30 (l2d-d4{band,v1}-<band>-<topology>); libraries lib-band-29_166 (+60 entries, sha 0ef8292e), lib-band-supernova (+56, efe5668b), lib-band-continuous_5 (+20, 94800772).
- (Oct 21, morning) **Power-scaling test P1, predeclared (human: confirm power limits are the ceiling).** `fused_runner.py
  --power-margin k` now accepts k up to 100 (all three limits — hard 3.5 MW, soft 2 kW, detector 10 mW — scaled by k; for
  k > 1 the designs exceed the real limits). Loss = mean log10(S/S_ref), so a purely shot-noise-limited design gains
  Δ = −0.5·log10(k): −0.151 per doubling. Arms: (a) supernova, S2fTX 2 h, library v1, seed 2026102001 (pairs with T1 arm A
  at k = 1), the 5 best T1 topologies (c6, c2, c8, c3, c9), k ∈ {0.25, 0.5, 2, 4} (20 runs); (b) broadband, S2fTX 4 h,
  seed 2026101701, R3 c1–c5, k ∈ {2, 4} (10 runs; pairs with S2fTX seed 01 at k = 1 and R1 at k = 0.5, 0.9).
  Reading: depth is power-limited iff the paired mean loss falls with k at a slope of at least −0.10 per doubling between
  k = 1 and 4 (≥ 2/3 of the shot-noise scaling); a flatter slope means another limit binds. Also report how designs
  change (which limit is active, power map) via the mechanism tools.
- (Oct 21) **differometor-fast perf-footprint GPU benchmarks queued** (branch archive deployed to Galvani
  `sb/differometor-fast-perf`, design file = 146 R3 + 48 factory designs with task tags, ≤ 3 per topology for parity):
  G1 startup/cache on GPU 2985454; G2 GPU parity of fastb/jointb/noshare vs ref/refin/dense, 6 shards 2985455–60;
  G3 latency at batch 1–8, default vs cmdbuf XLA, v1/noshare/joint/r3-root96(+joint) 2985461; G4 throughput 2985462.
  Decision gates (from docs/performance.md): G2 must pass the parity protocol for joint_entries to become default; G3
  decides whether joint evaluation cuts optimizer step latency (predicted ~25 % at batch 1–2 if launch-bound).
- 12:10 Berlin (Oct 21): **T3 complete (30 pairs on 10 fresh topologies): broadband donors beat no donors on 30/30, pooled
  Δ −0.724** (29_166 −0.685, supernova −0.660, post_merger −0.826; A medians −0.74/−0.90/−0.91 vs B +0.00/−0.18/+0.01)
  → band transfer replicates off the R3 set. **Dense-only bands (5 topologies, 6/7 bands in, unverified):** ours vs
  GraviTune best: cosmology −0.937 vs −0.887; continuous_1 −0.807 vs +0.178; 4_8 −1.362 vs −1.341; 5_10 −1.258 vs −1.164;
  5_29 −1.038 vs −0.834; 5_1379 −0.596 vs +1.045; 6_1000 pending. versweep started before the dense runs existed, so a
  second job (2986498, afterany remaining t2A) verifies the dense bands; verify_designs.py now falls back to kind=dense on
  bands the registry verifies for the dense solver only. Perf G1 TIMEOUT at 2 h (GPU cold startup ~230–390 s per point);
  resubmitted with 6 h (2986499).
- 17:20 Berlin (Oct 21): **Perf G3 (GPU latency, A100, partial before its 2.5 h timeout):** joint entries cut per-call time only
  3–6 % (batch 1: 17.8 → 16.8 ms; batch 2: 33.1 → 32.0; batch 8: 63.3 → 63.1) — GPU entry-kernel census 1,799 → 1,786 (the CPU
  4,009 → 3,309 reduction does not carry over), so the predicted ~25 % does not materialise; cmdbuf XLA changes nothing; trace
  sharing (noshare vs default) is latency-neutral. **Compile time on GPU drops strongly with joint entries: 136 → 83 s at
  batch 1 (−39 %), 109 → 95 s at batch 8.** G3 resubmitted (8 h, 2987946) for the wrapper stage. Failures: versweep hit the
  dense-only bands before the kind=dense fallback was deployed → replaced (with verdense) by one job over all t2A + t3A
  designs (2987944); d1-29_166-1211049875 died with BrokenPipeError (transport endpoint shutdown on cn241, transient) →
  resubmitted 2987945 excluding cn241. **6_1000 (last dense band): ours −0.587 vs GraviTune −0.200 → our best is deeper on
  26/26 bands (unverified for the sweep bands until verall).** Depth push so far: D2 polish 29_166 gains −0.039 (5/5, best
  −0.878); D3 29_166 15/60 in (best −0.840 vs prior −0.848).
- (Oct 21, evening) **Non-blocking checks, predeclared (human: do and queue them).** Sessions started: stability analysis
  (local_04f564b4), GraviTune optimizer baseline on our fast simulator (local_cab0205e; method vs compute), realistic noise
  budget (local_f67179a1). Queued: **SB** sensitivity/tolerances of all band designs (t1A, t2A, t3A; `sensitivity_designs.py`
  now groups by (topology, band) with the dense fallback), same 15:20 Oct 19 tolerance rule; **R2** robust track on bands:
  S2fTX 2 h with `--power-margin 0.9` on 29_166 / supernova / post_merger × R3 c1–c5, seed 2026102001 (pairs with T1 arm A),
  then their sensitivity (rule as R1: robust is the dataset default iff median tolerance ≥ 10× better at ≤ 0.05 depth cost;
  also report the feasibility-under-perturbation rates).
  **Size-4 stages queued** (plan and rules: docs/research/2026-10-20-size4-transfer.md §4; human request). Stage 0: one A100
  smoke (arm E, D1 = AAABGEDEBCFFHCFE-SLSSSSLSSDSLSLLS, broadband, 600 s) gated by check_result.py. Stage 1 (afterok stage 0):
  arms E (v1 embedded, endpoint_library-s4) / B (empty) / C (shuffled, lib-v1-shuffled-s4) × 8 topologies (D1 + seeds
  1828801757, 1868046628, 239153619, 287726902, 981756399, 1847760273, 1561637697 = default_rng(20261020).integers(1, 2**31−1, 7))
  × {broadband, supernova} × 4 h, seed 2026102001 = 48 runs. Readings as predeclared there (E vs B, E vs C pooled over grids).
- 20:22 Berlin (Oct 21): **O4 ready and queued (human: "Yes: commit O4 to main, fix the submission path for .venv-o4,
  then queue the 69 jobs on Galvani").** lab/transfer/o4_esqueranto (076791e): heralded non-Gaussian state preparation on
  esQueranto 0.1.0 (Krenn lab, arXiv 2610.00750); fixed 3-mode template (laser + squeezer per mode, 3-splitter mesh,
  output phase, PNR herald), 19 keys; mixed cat / GKP / ON targets; cutoff 24 with a cutoff-leak penalty (cutoff-16 GKP
  designs at F 0.95 collapsed to 0.49–0.75 at cutoff 24 and in an independent dense reference). **Landscape gate passed:**
  single-chain cold-start p ≤ 0.3 on 12/12 archive-range instances (cat 0.05–0.23, GKP 0.03–0.12, ON 0.05–0.23).
  Head start (9 neighbour pairs): transplant 0.89, cross-kind 0.46, shuffled 0.35, random 0.10. **Predeclared rule**
  (docs/research/2026-10-21-o4-esqueranto-protocol.md): lock = best loss ≤ 1.1·L* + 1e-4 (L* = min over the test-instance
  cold reference and all faithful designs) within 24k evaluations; transfer supported iff (1) library − cold lock ≥ 0.15
  with instance-bootstrap CI > 0 (or median evaluations ≤ 0.5× cold at no lower lock), (2) sign test library vs cold
  p < 0.05, (3) shuffled gain ≤ half the library's and library beats shuffled (p < 0.05), (4) library beats restarts;
  else "value statistics help" / "audition helps" / not supported; cold ≥ 0.9 → single-basin. 24 test × 4 arms × 5 seeds
  = 480 runs, archive 48. Galvani `sb/transfer/repo/.venv-o4` (uv cpython 3.12.15; esQueranto 0.1.0, jax/jaxlib 0.7.2,
  numpy 2.5.4, scipy 1.18.1 = laptop). submit_stages.sh now takes PY/QOS/EXCLUDE (bash-3.2-safe deps); a duplicate
  `# STAGE A` header in jobs.txt would have let the merge skip the archive shards (fixed before submission). First submit
  rejected (bare cnNNN names; nothing submitted); resubmitted with galvani-cn names. **69 jobs on a100-galvani, gehler,
  QOS normal, 4 CPUs / 8 GB / 1 GPU (CPU JAX) / 4 h, excluding galvani-cn[201,207,213,232,241]:** A 2988433–2988452
  (8 archive + 12 reference shards) → B 2988453 (merge) → C 2988454–2988501 (48 test shards). All pending behind the
  36-running cap (154 other jobs pending). IDs: sb/transfer/repo/lab/transfer/o4_esqueranto/campaign/submitted.txt.
- 22:30 Berlin (Oct 21): **Predeclared: evaluation-capped fast-solver control (ecap), requested by the report review (does the
  −0.079 fast-solver gain come from more evaluations or from the corrected numerics?).** The final method, unchanged
  (crlean-s2ft.zip, fast_runner.py --fast --eval-equivalent), on the 10 R3 topologies with the official optimizer seeds, with
  --max-evals equal to each case's original-engine H100 eval_count (r3_s2ft_reference.json, 180,836–201,110). The schedule follows
  budget_progress_fraction = max(time, evals), so commit and annealing land at the same evaluation fractions. Galvani A100 (the
  cap removes the wall-clock difference from the reference H100). Rule: paired Δ = ecap − reference; if mean Δ > −0.02, the gain
  is attributed to evaluation count ("faster"). If mean Δ ≤ −0.05 with ≥ 7/10 better, the corrected numerics contribute
  ("faster and more accurate"). Otherwise inconclusive. Report says "faster solver" until then.
  Submitted ecap-c1…c10 as Galvani 2988560–2988569 (4:50, behind ~200 pending jobs).
- 22:30 Berlin (Oct 21): **Predeclared: GraviTune optimizer baseline on differometor-fast (method vs compute; human: "queue these runs").**
  GraviTune's own optimizer recovered from the 5,901 dataset configs (docs/research/2026-10-21-gravitune-optimizer-baseline.md):
  plain Adam lr 0.1, clip 1.0, pool 1,000 × U(−10, 10) raw, patience 10k (threshold 0), max 100k iterations, restart until
  budget; `fused2/gt_runner.py` (same result.json schema as fused_runner). CPU check: truncated single runs land at the 61st–84th
  percentile of GraviTune's own per-run losses on the same topologies. Arms: the 10 R3 topologies, broadband 4 h seed 2026101701
  (pairs with S2fTX seed 01), supernova and 29_166 2 h seed 2026102001 (pairs with T1 arms A and B). Rule, per grid, paired
  Δ = S2fTX − GT: method dominates compute iff mean Δ ≤ −0.10 with ≥ 8/10 pairs favouring S2fTX; compute explains the gap iff GT
  comes within 0.05 of S2fTX on average; compute alone helps GT iff GT's median beats the dataset per-run median (broadband 0.53,
  supernova 0.47) by ≥ 0.2. Submitted via `fused2/gt_submit.sh` (a100-galvani, 2 CPUs/32G/1 GPU, budget + 50 min, excluding
  cn201/207/213/232/241, PYTHONPATH differometor-fast-bands): gt-bb-c1…c10 2988570–2988579 (4:50), gt-supernova-c1…c10
  2988580–2988589 and gt-29_166-c1…c10 2988590–2988599 (2:50); outputs runs/gt-*. Pending behind the 36-running cap.
- 22:40 Berlin (Oct 21): Report-critical jobs first. Set nice 10000 on 132 pending depth/power/size-4/perf/R2 jobs (d1, d4band, d4v1, p1, perf, r2, s4); verall 2987944 is now first in our queue, followed by ecap, gt, o4 and the sens jobs. Reversible with nice=0.
- 23:40 Berlin (Oct 21): **O2 photonics complete (160/160): transfer supported under the predeclared rule.**
  - Lock rate: library 1.00, cold 0.825, restarts 0.85, shuffled 0.05.
  - Paired tests: library vs cold 31/40 (p 6.8e-4); vs restarts 32/40 (p 7e-5); vs shuffled 40/40.
  - The cold-start rate (0.825) is similar to O3's (0.84), so the "rare cold-start basin" hypothesis is weakened.
  - The 10 nm survival check is running locally.
  - Note: docs/research/2026-10-21-o2-photonics-result.md.
  - Report v6: landscape schematic replaces the pipeline boxes in Fig. 1; the transfer paragraph is updated with O2.
- 00:00 Berlin (Oct 22): **O2 10 nm survival: 0.0 in every arm** (109 locked designs; spot check 40 nm +0.056 → 20 nm −10.2, 10 nm −10.9). The locks are grid locks. Transfer is supported on the 40 nm benchmark as defined, not for physical devices. Note and report updated.
- 00:20 Berlin (Oct 22): **Predeclared O2 20 nm rerun** (human: "Rerun but don't overload the cpu"). Rule and changes
  are in docs/research/2026-10-20-o2-photonics-protocol.md § "20 nm rerun". runner.py gains `--grid-nm` and a donor-grid
  guard (tests 6/6 pass). Local smoke: 20 nm cold, 24 evaluations, 2.7 s/eval. The cluster runs on v100/2080 with QoS
  gpunormal, so the A100 queue and the Mac are untouched.
  Submitted on Galvani v100/2080 (partition QoS gpunormal; job QoS normal is the only one allowed): A (20 nm archive) 2988658–2988660, C (tests, afterok A) 2988661–2988676; 10 CPUs, 64G, 40 h each. Expected: archive ≈25 h after start, tests ≈25 h later.
- 07:15 Berlin (Oct 22): **Overnight results.**
  * **ecap (10/10)**, the final method on the fast solver, capped at the reference eval count (A100):
    - mean −0.464, against reference −0.419 and uncapped fast −0.497;
    - ecap − reference Δ −0.046 (SE 0.022, 9/10 better); fast − ecap Δ −0.033 (SE 0.023, 7/10).
    - By the 22:30 rule (> −0.02 eval count; ≤ −0.05 with ≥ 7/10 numerics) the result is **inconclusive**, just short
      of −0.05. About 60 % of the fast-solver gain appears at matched evaluations, so the corrected numerics (or the
      A100/H100 difference) contribute, and the extra evaluations give the rest.
    - Raw: fused2/data/results/overnight-20261022/ecap.
  * **GraviTune optimizer on the fast solver (30/30)**, paired Δ = S2fTX − GT:
    - 29_166: GT median +0.132 vs ours −0.766, Δ −0.859, 10/10;
    - supernova: GT −0.032 vs −0.945, Δ −0.923, 10/10;
    - broadband: GT median +0.31 (range −0.06…+0.40) vs S2fTX official-seed fast runs (−0.551 mean), 10/10.
    - Verdict: **method dominates compute** on every grid. Compute alone also helps GT: its medians beat the dataset
      per-run medians (broadband 0.53, supernova 0.47) by ≥ 0.2.
    - Raw: overnight-20261022/gt.
  * Also completed: O4 stage A (20/20); B and C queued behind the cap. O2 20 nm archive (3 jobs) running; verall, sensbands
    and P1 supernova running; D1–D4 partly complete.
  * Local stability 113/140: all unstable, including 46 no-donor controls and 5 GraviTune designs.
- 14:35 Berlin (Oct 22): **P1 power scaling complete (29/30; supernova k=0.25 c3 failed).** Paired against k = 1:
  * supernova: k 0.25 +0.33 (SE 0.02, n 4); k 0.5 +0.45 (one outlier, c3 at +0.54; median −0.75 vs −0.96); k 2 −0.076
    (SE 0.022); k 4 −0.182 (SE 0.020), i.e. −0.09 per doubling vs the shot-noise −0.15.
  * broadband: k 2 −0.150 (SE 0.048, the full shot-noise step); k 4 −0.147 (SE 0.046), no further gain within 4 h.
  * Reading: the power caps bind (lowering them costs most of the depth, raising them buys depth), but the gain per
    doubling is below shot-noise scaling, and on broadband it stops past k = 2, so a second limit (search within budget
    or optics) also binds.
  * Raw: fused2/data/results/p1-20261022.
- Also: verall TIMEOUT at 12 h with 92 t2 rows (152 verified band designs in total, 0 feasibility disagreements, relative
  loss ≤ 9.1e-5). Fig. 4 is regenerated from the verify files and the report caption updated to 152. O4-C 27/48 done;
  perf G1, G2 done. Size-4, R2, sensr2, D1 (29_166) and G3 are still queued; the ni26 jobs belong to another project
  (neural-interfaces-2026) and share the cap.
- 14:55 Berlin (Oct 22): **O4 esQueranto interim (stage C 27/48 jobs, 68 of 120 pairs per arm; not final).**
  * Lock rates: library 1.00, shuffled 0.85, restarts 0.75, cold 0.52.
  * RMST of evaluations to lock: 478 / 4745 / 7798 / 13594.
  * By kind: GKP library 1.00, shuffled 0.57, restarts 0.26, cold 0.17; cat and ON 1.0 in all donor/restart arms.
  * Library vs cold: lock +0.49 [0.31, 0.67], 64/4. Vs restarts: +0.27, 68/0. Vs shuffled: +0.14 [0, 0.36], 67/1.
  * Shuffled vs cold: +0.35, 49/10.
  * The protocol rule reads "donor value statistics help (shuffled comparable): not transfer". Measured: shuffled donors
    recover about 70 % of the lock gain and 68 % of the speed-up; the intact donors add the rest, most on GKP states.
  * Raw: lab/transfer/o4_esqueranto/campaign/runs, interim-20261022.json.
- **Perf G1/G2 (differometor-fast, A100):**
  * G2 GPU parity: 6/6 shards PASS for fast/fastb/jointb/noshare/dense against the refined reference (fast vs refined
    loss ≤ 1.9e-10).
  * G1 startup: the persistent compile cache cuts warm startup from ~170–200 s to ~29 s (value_and_grad). The joint
    option cuts cold startup ~25 % (193 → 140 s at batch 1) and latency ~4–6 % at batch 1–2, none at batch 8.
- 15:40 Berlin (Oct 22): **Predeclared and queued: depth-transfer campaign** (human: "queue runs to test this… an
  interesting claim").
  * Question: do the method's depth stages (commit at 0.33 to two chains with fresh moments; leader + annealing copy
    at 0.75) transfer beyond UIFO, with and without donor starts?
  * Protocol: docs/research/2026-10-22-depth-transfer-protocol.md. Effect sizes with CIs, no gates.
  * Code: `--depth` in F2 (`optim.refine_depth`) and O4 (`arms.refine_depth`). Starts, audition, budget and random
    stream are unchanged, so each run is identical to its plain twin until the commit (tests).
  * Smoke runs found and fixed one bug: at small budgets the audition can pass the commit point, which made the
    selection blind (all-inf chain bests). Chains are now ranked by one evaluation each, and the budget is never
    exceeded.
  * Galvani v100/2080 (partition QoS gpunormal, GPU idle), separate deploy dir `sb/transfer/depth-20261022` (the O4
    stage-C code stays untouched while 21 of its jobs are pending):
    - F2: 32 jobs `l2d-f2D-A` 2990896–2990927, cold/restarts/donor × 32 instances × seeds 1–3, budget 40k, 288 runs;
    - O4: 48 jobs `l2d-o4D-A` 2990928–2990975, cold/restarts/library × 24 instances × seeds 0–4, budget 24k, 360 runs.
- 20:15 Berlin (Oct 22): **Ferranti back (login node 2); all queued jobs had run during the outage. Pulled 220 results**
  (`fused2/data/results/ferranti-20261022.jsonl`, `data/verify/ferranti/pilot.jsonl`).
  * **Run-length pilot, 40 fresh topologies** (none in library/R3/factory), S2fTX v1, H100, seed 2026101901.
    - 122/160 succeeded; 38 TIMEOUT (hung jobs spread over topologies; every topology has ≥ 1 result).
    - Medians: 15 min −0.430 (n 27), 30 min −0.458 (30), 60 min −0.465 (33), 120 min −0.508 (32).
    - Share below the public corpus best (−0.399): 56 / 70 / 70 / 84 %. Every finished run is < 0. Best −0.737 (2 h).
    - Designs below −0.399 per GPU-hour: 1.28 / 1.00 / 0.58 / 0.38, i.e. 15 min maximises yield per GPU-hour and 2 h
      maximises depth.
    - Verification: 122 designs, 0 feasibility disagreements, plain rel ≤ 2.0e-5, fast ≤ 5.5e-9.
  * **Continuation, H100 official seeds:**
    - fast S2fT + 4 h polish continuation −0.555 vs its 4 h start −0.497 (Δ −0.058, SE 0.012, 10/10), but vs the 8 h
      stretched run −0.586: Δ +0.031 (SE 0.035, 5/10).
    - S2fTX + 4 h: −0.592 vs start −0.551 (Δ −0.041, SE 0.009, 10/10); vs 8 h stretched −0.556: Δ −0.036 (SE 0.028, 7/10).
    - Reading: extra time helps (−0.04 … −0.09); how it is spent (continuation vs stretched schedule) is not
      distinguishable at n = 10.
  * **E1, library v2 (960 entries) vs v1:** S2fTX official seeds −0.511 vs −0.551 (Δ +0.040, SE 0.021, 2/8 better; 2 jobs
    timed out). The larger library is not better, consistent with E3/E4.
  * **Polish, 4 h from the best known design per R3 case:** −0.670 vs start −0.638 (Δ −0.032, SE 0.006, 10/10). New deepest
    R3 design −0.828 (c2).
  * **Stacked xs (commit 0.42 + corrected chart) vs S2fTX:** −0.536 vs −0.551 (Δ +0.015, SE 0.029, 4/10).
  * **x2 (split 2 × 2 h) vs S2fTX:** −0.522 vs −0.551 (Δ +0.029, SE 0.028, 4/10).
- 20:50 Berlin (Oct 22): **Predeclared Ferranti follow-ups** (human: "queue follow ups for the timeout runs … other exp
  that make our contribution more sound, significant").
  * **Pilot completion.** All 38 pilot TIMEOUTs ran on mlcbm003 (23) and mlcbm004 (15), and every pilot job on those two
    nodes timed out (e.g. a 900 s run reached progress 0.47 after 60 min). Diagnosis: slow nodes, not hard topologies.
    The 38 jobs are resubmitted unchanged with `--exclude=mlcbm003,mlcbm004`. The reported pilot numbers then cover all
    40 topologies per budget.
  * **Independent test of the submitted method vs the inherited incumbent** (addresses the review point that −0.419 is a
    development-set number and that Fig. 2b has only 8 topologies):
    - Arms: the exact submitted zip of 629 (sha256 9e811bf0…, uploaded as packages/s2ft-629-submitted.zip) vs the 449
      incumbent package (= Round-3 entry 366 unchanged; run_data/final-clean-20261007/package.zip, sha256 083b0acb…).
    - Setting: reference simulator (ferranti/runner.py, the competition objective), 4 h, H100, optimizer seed
      2026102201, on the first 20 pilot topologies (fresh: none in the library, R3 or factory). Both arms use the same
      topology and seed.
    - Reported, with no pass/fail cutoff: per-arm mean and median loss, the paired Δ (629 − 449) with a 95 % bootstrap CI
      over topologies and wins/losses, and the share of topologies below the public corpus best (−0.399).
    - This gives an unbiased estimate of the submitted method's performance on unseen topologies under the official
      objective, and a paired final-vs-Round-3 comparison.
  Submitted: pilot reruns 482701–482738 (exclude mlcbm003/004, time 2·budget+60 min); fresh-topology test l2d-fresh629-<topo> / l2d-fresh449-<topo> 482742–482781 (both packages' sha256 checked on the cluster; logs/, runs/fresh{629,449}-<topo>).
  **All 78 jobs FAILED within seconds (`TaskProlog failed status=127`) on mlcbm001/002/005/006/014.** A trivial probe job (hostname, 1 GPU, 2 min) fails the same way (482785, mlcbm014). Ferranti compute nodes are not running jobs yet after the outage; this is not our code. Resubmit the same 78 commands once a probe succeeds.
- 21:10 Berlin (Oct 22): **629 vs 449 fresh-topology test moved to Galvani A100** (human), because Ferranti nodes fail in
  the prolog.
  * Same predeclared design as 20:50: exact packages, with sha256 re-checked on Galvani (9e811bf0…, 083b0acb…); 20
    fresh pilot topologies; optimizer seed 2026102201; 4 h; reference simulator via ferranti/runner.py.
  * Jobs `l2d-fresh{629,449}-<topo>` 2991368–2991407, in sb/runs/fresh*.
  * Hardware note: A100 instead of H100. The reference simulator makes ~87–95 % of the official H100 evaluation count
    on our A100s (strategic review, Oct 6), so absolute losses are slightly conservative. The paired 629 − 449 contrast
    is unaffected, because both arms run on the same hardware.
  * Queue: only ~10 of our A100 jobs run at a time (cluster busy); these wait behind the 10 remaining o4-C jobs.
  * The pilot reruns stay pending until Ferranti runs jobs again.
- 07:55 Berlin (Oct 23): **Depth-transfer campaign complete** (F2 288/288, O4 360/360). Result note:
  docs/research/2026-10-23-depth-transfer-result.md.
  * F2: depth lowers train loss in 93–96/96 pairs (−0.001), but out-of-sample skill falls (−0.006…−0.015); lock is
    unchanged (donor 0.31 → 0.28).
  * O4: depth helps cold (−0.41 log10, CI [−0.97, −0.03]); nothing after restarts or donors; lock unchanged.
  * Reading: the transfer comes from breadth, not depth.
  * **O4 stage C final** (120 pairs): library 1.00 / shuffled 0.825 / restarts 0.725 / cold 0.533; library − shuffled
    +0.175 [0.04, 0.33], 119/1.
  * Ferranti runs jobs again (nodes "mixed"; the probe 483196 waits on priority). The 38 pilot reruns are resubmitted as
    483197–483234 (exclude mlcbm003/004).
  * Galvani 629/449 fresh test: 2 running. The first finished, fresh629-734878586, reached +0.405 (single topology;
    no reading until the pairs are in).
- 14:25 Berlin (Oct 23): **629 vs 449 fresh-topology interim (8/20 pairs, Galvani A100):** 449 mean +0.317, 629 mean −0.350, paired Δ −0.667 (SE 0.118), 629 better on 7/8; 629 below −0.399 on 5/8. Not final.
- 17:30 Berlin (Oct 23): **Predeclared and queued: zero-shot (no-donor) pilot** (human: "Build and queue all three
  no-donor arms… yes pls add" Z4/Z5).
  * Protocol: docs/research/2026-10-23-zero-shot-protocol.md. Code: commit 0515e6cc (zero_shot.py, zs_samplers.py,
    zs_audition.py, zs_deflate.py, zs_cli.py, homotopy_runner.py; defaults bit-identical to S2fTX, tests 11/11).
  * Arms:
    - B: empty library;
    - A: library v1;
    - Z1: structure prior;
    - Z2: power homotopy, 30 % of the budget at 4× limits, then a self-library at official limits;
    - Z3: wide physics-sampled audition;
    - Z4: Z3 + MLSL dedup;
    - Z5: deflation / basin flooding.
  * Grid: 20 fresh pilot topologies (pilot_topos 1–20, none in library v1's orbits), broadband, 2 h, seed 2026102301,
    140 runs.
  * Readouts: per arm paired Δ vs B, share of the A−B gap closed (ratio of sums, 10k topology bootstrap, 95 % CI),
    wins/losses, motif rates, basin and dedup counts. No cutoffs.
  * Ferranti H100 (busy since the outage; Galvani A100s are saturated), separate deploy dir `fused2-zs` (code sha256 of
    fused_runner.py a712e53e…), exclude mlcbm003/004, 2:50 h.
  * Smoke caveat: no CPU smoke locked, so the commit path after a Z5 archive or Z2 self-library admission is untested on
    real budgets. Check the first finished jobs of every arm before reading anything.
  Submitted: Ferranti 483766–483905 (l2d-zs-<arm>-<topo>, outputs fused2-zs/runs/).
- 22:30 Berlin (Oct 23): 629 vs 449 fresh-topology interim, 14/20 pairs: 449 mean +0.266, 629 mean −0.395, paired Δ −0.661 (SE 0.086), 629 better on 13/14, 629 below −0.399 on 9/14; 11 runs still running.
- 09:30 Berlin (Oct 24): **629 vs 449 on 20 fresh topologies complete** (Galvani A100, seed 2026102201, 4 h,
  reference simulator, exact packages).
  * Means: 449 +0.250, 629 −0.394. Paired Δ −0.644 (SE 0.066, bootstrap 95 % CI [−0.77, −0.51]); 629 better on 19/20.
  * 629 below −0.399 on 12/20; 449 on 0/20.
  * Every 629 run hit an OOM at the value warm-up chunk 32 on the 40 GB A100 and fell back to chunk 8. One run
    (734878586) had its audition hit the 1,800 s cap before any rung ("natives kept", no transplants) and ended at
    +0.405.
  * The fresh-topology mean (−0.394) is close to the evaluation-set mean (−0.419), so the development-set number was not
    inflated.
  * Report: Fig. 2 rebuilt from these runs; Sec. 1 states the independent test.
  * Raw: fused2/data/results/fresh-629-449.
- 17:50 Berlin (Oct 24): **Zero-shot pilot split across clusters** (human: "yes move them").
  * Why: Ferranti ran 1 of our jobs at a time (109 pending on priority).
  * Cancelled our 105 pending Ferranti jobs: the 15 topologies with all 7 arms unstarted. Resubmitted them unchanged on
    Galvani A100 as 3001284–3001388.
  * Galvani setup:
    - fused2-zs is copied from Ferranti (fused_runner.py a712e53e…);
    - differometor-fast-zs/src is a byte-identical copy of Ferranti's solver (per-file sha256 checked; Galvani's own
      sb/differometor-fast differs and is not used);
    - jax/jaxlib 0.9.0.1 and numpy 2.4.6 on both.
  * Pairing stays within a topology: all 7 arms of a topology run on the same hardware. 5 topologies run on H100
    (Ferranti), 15 on A100 (Galvani). The hardware is recorded per run, and the analysis reports both subsets.
- Photonics 20 nm interim (130/160): every arm locks at 20 nm (cold 1.00, restarts 1.00, library 1.00, shuffled
  0.87). Library median evaluations to lock 1,882 vs cold 2,114 (23/35 faster, p 0.09). The 10 nm survival check is
  running. analyze.py fix: the --fine upsampling factor now follows the design grid (2× from 20 nm, 4× from 40 nm).
- 18:20 Berlin (Oct 24): **O2 20 nm interim with the 10 nm check (130/160 runs).**
  * Lock rate at 20 nm: cold, restarts and library 1.00; shuffled 0.87.
  * Survival at 10 nm: cold 0/35, restarts 2/30, library 0/35, shuffled 6/26.
  * Median 10 nm metric: library −1.67, restarts −1.56, cold −1.26, shuffled −0.93 (lock threshold 0; the 40 nm
    campaign gave −20…−46).
  * Reading so far: optimising at 20 nm brings designs much closer to physical, but most still fail at 10 nm, and
    donors give no physical-transfer advantage. Their only gain is ~11 % fewer evaluations to the 20 nm lock (p 0.09).
  * The report keeps "transfer on the benchmark's coarse grid only". Final numbers follow when the last job finishes.
- 03:00 Berlin (Oct 25): **H100 benchmark of the new differometor-fast core** (main f6c48a2; Ferranti job 484939; the
  Oct 17 protocol, which it reproduces within 1 %; raw at bench/h100-20261025 and differometor-fast a8c1229).
  * value_and_grad designs/s at b1/b2/b8/b32: reference 8.4/13.6/15.8/OOM; Oct 17 core 77.1/88.0/202.4/332.7; new
    127.0/165.3/315.1/404.5.
  * New vs the reference's best: 20× (b8) and 26× (b32). New vs the Oct 17 core: 1.65/1.88/1.56/1.22×.
  * Memory per evaluation unchanged (~0.1 GB). Cold start 107–135 s vs 152–193 s.
  * Report: one clause added ("a later version, not used for the results here, reaches 20–26× the reference and
    1.6–1.9× faster still at small batches"); all reported results stay on the Oct 17 core.
- 08:30 Berlin (Oct 25): **Zero-shot pilot complete (139/140):** no no-donor arm closes any of the A−B gap.
  * Donors −0.66 vs B (20/20).
  * Z2 homotopy +0.00 [−0.14, +0.14] and Z4 dedup +0.09 [−0.04, +0.20]: level with B.
  * Z1 structure +0.18, Z3 wide +0.18, Z5 deflation +0.15: worse than B.
  * Note: docs/research/2026-10-25-zero-shot-result.md.
  * **O2 20 nm:** 14/16 jobs done (140 runs). Jobs 2988669/70 (instance 1300x1280) failed with exit 7 on galvani-cn060
    after 11–13 h, with no runs written. Resubmitted as 3002597/3002598 with cn060 excluded (about 25 h).
- 09:30 Berlin (Oct 25): **Predeclared: rerun of the solver-dependent report results on the new core** (human: the
  report should describe only the newest solver; "yes ps").
  * Core: differometor-fast main f6c48a2 at bench/dff-f6c48a2/src on Ferranti (the H100 benchmark copy).
  * Ferranti H100, the 10 evaluation-set topologies with official optimizer seeds, 4 h, excluding mlcbm003/004. Every
    other argument is identical to the Oct 17 runs; only the solver changes.
    1. **fr3-dff:** the final method (packages/crlean-s2ft.zip, the same package as fr3) via bench/fastsim3-dff/
       fast_runner.py `--fast --core dff --eval-equivalent --self-check 8`. The new `--core dff` option builds the
       objective with differometor_fast.make_fast_objective(jit_vmaps=True); the default is unchanged.
    2. **s2ftx-dff:** the fused loop via fused-dff/fused_runner.py (a copy of `fused/`) with the new core on PYTHONPATH.
    3. **ecap-dff:** like 1 with `--max-evals` = the reference run's eval_count.
  * Reported, with no cutoffs: paired Δ vs the reference runs (r3s2ft) and vs the Oct 17 fast runs, SE, wins; the
    evaluation-count ratio; the split of the gain into numerics vs evaluations (ecap-dff − reference vs fast-dff −
    ecap-dff).
  * Report plan: Fig. 3 and Sec. 4 switch to these runs, and the solver numbers to the new core only.
  Submitted: Ferranti 485223–485252 (fr3dff/s2ftxdff/ecapdff c1–c10), pending on priority.

## Oct 25 — O6 QAOA campaign queued on Galvani (user: "Yes queue")
- 209 jobs via `lab/transfer/submit_stages.sh`, prefix `l2d-o6`, from `sb/transfer/o6-20261025`, PY `.venv-o4`;
  v100-galvani,2080-galvani, gpu:1 (idle, CPU JAX), 4 CPU, 16G, 16 h, excl. cn[060,201,207,213,232,241].
- Stage A (72 archive/ref jobs) 3002651–3002722 → B (merge, 1 job) → C (136 test jobs, last 3002859), afterok chain.
- 09:55 Berlin (Oct 25): **O6 QAOA MaxCut transfer campaign queued** (human: "Yes queue", relayed by the main session;
  "Yes" here).
  * Code a297065a + 351680c2. Protocol: docs/research/2026-10-25-o6-qaoa-protocol.md. Gate passed at p 6/8/10
    (p_lock 0.04–0.12 on 12/12 graph-depths).
  * Deploy dir: Galvani `sb/transfer/o6-20261025` (mode 700). PY = `sb/transfer/repo/.venv-o4/bin/python`, used
    read-only (jax 0.7.2). O6 tests 14/14 pass there.
  * Slurm: v100-galvani,2080-galvani, partition QoS gpunormal, gres gpu:1 (idle, CPU JAX), 4 CPUs, 16 GB, 16 h.
    Excludes galvani-cn[060,201,207,213,232,241].
  * **209 jobs:**
    - A: 3002651–3002722 (36 archive shards + 36 reference shards);
    - B: 3002723 (merge);
    - C: 3002724–3002859 (136 test shards; 24 graphs × 6 arms × 5 seeds × 3 depths = 2,160 runs).
    - IDs: sb/transfer/o6-20261025/submitted.txt. 10 A jobs were running at 09:52.
  * **Incident:** a second submit_stages call (09:50) added 89 duplicate jobs before hitting the gpunormal
    MaxSubmitPU 300 cap. They are 72 A, 1 B (3002933) and 16 C. All are held (JobHeldUser); none ran. List:
    sb/transfer/o6-20261025/duplicates-20261025T0950.txt. Cancelled on explicit approval (all 89
    CANCELLED in sacct, all held and pending before the cancel). The 209 campaign jobs are intact.
  * Estimate: 240 job-h A + 479 job-h C (2× margin), max ~6 h per job. Expected finish Oct 26 evening to Oct 27,
    depending on concurrency (10 running now; cap 36).
- 23:00 Berlin (Oct 26): **New-core reruns complete (30/30, Ferranti H100, 4 h, 10 R3 topologies, official seeds).**
  Raw: `fused2/data/results/dff-20261026/` (summary.jsonl, result json.gz, logs.tar.gz). Paired, bootstrap 95 % CI:
  * Final method (fr3-dff) mean −0.581 vs reference −0.419: Δ −0.162 [−0.211, −0.109], 10/10. vs the Oct 17 core −0.497:
    Δ −0.084 [−0.125, −0.043], 8/10. About 13× the reference's evaluations.
  * Eval-capped (same eval count as the reference) −0.484: Δ −0.065 [−0.099, −0.033], 8/10, so numerics give ~40 % of
    the gain and extra evaluations ~60 % (fr3-dff − ecap −0.097 [−0.156, −0.037], 9/10).
  * Fused S2fT (s2ftx-dff) −0.534: vs fr3-dff +0.047 [+0.003, +0.095] (4/10), vs its Oct 17 run +0.017. Final method
    stays the report's arm.
  * Self-check against the reference core: max relative loss difference 1.4e-4, 0 feasibility mismatches.
  * Context: R3 rank 1 −0.540 (official reference simulator); fr3-dff below it on the mean, on 5/10 topologies.
- O2 20 nm: last two jobs (3002597/98, 1300x1280) completed after 32 h; all 160 runs now local, final 10 nm check running.
- 23:40 Berlin (Oct 26): **O2 20 nm final (160/160).** Lock at 20 nm 40/40 for cold, restarts and library; shuffled 33/40.
  Library 1,938 median evals vs cold 2,140 (28/40 pairs, p 0.017). 10 nm survival: library 0/40, cold 0/40,
  restarts 2/40, shuffled 6/33. No physical donor advantage. Note updated: docs/research/2026-10-21-o2-photonics-result.md.
- 14:39 Berlin (Oct 27): **O6 QAOA complete (209/209 jobs COMPLETED, 2,160/2,160 runs).** Raw pulled to
  lab/transfer/o6_qaoa/campaign/; summaries summary-p{6,8,10}.json. INTERP wins: it sets the reference best on 67/72
  graph-depths. Library beats cold/restarts/median in ratio, but lags interp by ~0.002 ratio at p 8/10 (CI excludes 0) and
  almost never locks there. Shuffled ≥ library on locks. Pipeline adds nothing beyond INTERP. Note:
  docs/research/2026-10-27-o6-qaoa-result.md. Galvani and Ferranti queues are now empty for us.
- 10:05 Berlin (Oct 28): **Predeclared: library ablation of the final method on the new core** (human: "Prepare and
  queue the library ablation (empty + half library, fr3-dff, 10 R3 topologies, official seeds, 4 h) on Ferranti.").
  * Question (ICML break-even): does the endpoint library still matter when compute is ~13x cheaper? Prior: donor
    depth/rounds add nothing (E1/E3/E4), but the library itself has never been removed on the fast core.
  * Packages (fused2/lib_ablation.py, rule fixed now; fused2/data/lib-ablation-20261028/lib_ablation.json): source
    crlean-s2ft.zip 2cf29dd9 (= fr3-dff). submission.py and requirements byte-identical; only the library changes.
    **lib0** = no entries (b7b2b13f): audition and donor kicks switch off, the 16 native screen picks start the main loop.
    **lib50** = 37 of 75 C4 orbits, seed 20261028, whole orbits (352/800 entries; eace1ae0). The 203 audition cap still
    binds, so lib50 tests donor coverage, not pool size.
  * Runs: exactly the fr3-dff command of Oct 25 with only --package and job/out names changed (l2d-lib0dff-cN,
    l2d-lib50dff-cN), core dff f6c48a2, Ferranti H100, 4 h, 10 R3 topologies x official optimizer seeds, --self-check 8.
  * Readouts, no cutoffs: paired Δ (lib0 − fr3dff, lib50 − fr3dff, lib0 − lib50) with bootstrap 95 % CI over the 10
    topologies and wins; also vs the reference simulator (r3s2ft). Same-seed pairing; one seed per topology.
  * Reading: lib0 ≈ fr3dff → the library's value vanishes once compute is cheap (break-even moves); lib0 clearly worse →
    the library still pays on the fast core. lib50 places a point between them on the coverage axis.
  Submitted: Ferranti 489088–489107 (lib0dff/lib50dff c1–c10, alternating), list in
  bench/fastsim3-dff/runs/lib-ablation-20261028-submitted.txt; package sha256 verified on Ferranti. All 20 pending.
- 13:26 Berlin (Oct 28): **Official final round (Round 4) published** (upstream f071e0b2, Oct 27 12:00 UTC; copy in
  fused2/data/official-round4/). Submission 629: **−0.418, rank 13 of 110** (SEM 0.055; runs −0.638…−0.081; 0 failures,
  ~7.6 evals/s). Leaders −0.935 (seament, 137k evals), −0.915 (asuka, 794 evals), −0.904 (wzyfromhust); 24/110 below 0.
  R4 used ten new topologies (not our R3 evaluation set); our local R3 replica −0.419 matched on average. Report: Fig. 2 now
  the official checkpoints and per-topology scores; Sec. 1/abstract give the official result; Sec. 4 drops the R3 "−0.54"
  comparison (final-round leaders ≈ −0.9).
- 13:27 Berlin (Oct 28): **Predeclared: final method on the new core on the official Round 4 topologies** (human: "Yes, queue
  fr3-dff on the 10 Round 4 topologies with the official seeds on Ferranti (4 h, H100), same command as Oct 25.").
  * Exactly the Oct 25 fr3-dff command (package crlean-s2ft.zip 2cf29dd9, core dff f6c48a2, --fast --core dff
    --eval-equivalent --self-check 8, 4 h, H100), job/out names l2d-r4fr3dff-cN; cases = official seeds.csv
    (fused2/data/official-round4/r4cases.txt: run, topology seed, optimizer seed).
  * Readout, no cutoffs: paired Δ vs the official per-run scores of submission 629 (same topology and optimizer seed,
    official H100 on the reference simulator), bootstrap 95 % CI over the 10 runs, wins; mean vs the official leaderboard
    for context only (our simulator, not the official evaluator). Caveat: the official runs also carry the evaluator's own
    overhead; the Oct 25 R3 replica −0.419 matched our official −0.418 on average.
  Submitted: Ferranti 489246–489255 (r4fr3dff c1–c10), package sha verified; list bench/fastsim3-dff/runs/r4fr3dff-20261028-submitted.txt. Queue: 30 pending (20 ablation + 10 R4), all on priority.
- 13:48 Berlin (Oct 28): Reordered on request (human: move the solver runs before the ablation): ablation jobs 489088–489107 set to nice 1000; the 10 r4fr3dff jobs now lead our queue. Nothing cancelled.
- 2026-10-29 Berlin: r4fr3dff (489246–489255) all COMPLETED; results in fused2/data/r4-dff-20261029/ (result.json + .out).
  Paired vs official submission-629 runs (same topology/optimizer seeds): official −0.418 → fast solver −0.549,
  Δ −0.131 (bootstrap 95 % CI −0.24 to −0.01), 8/10 better (runs 4 and 6 worse by 0.15 and 0.21); self-check 0
  feasibility mismatches, loss rel. error ≤ 2.6e-5. Logged evaluation counts ~24× the official runs (official counts
  include evaluator overhead). Our simulator, not the official evaluator.
  Ablation: lib0 c1–c3 and lib50 c1–c2 done (pulled to lib-ablation-20261028/runs/), lib0-c4 running, 489093
  (lib50-c3) held after "user env retrieval failed"; 13 pending.
  * 489093 released on request (scontrol release); back in the queue, pending.
- 13:05 Berlin (Oct 30): **INIT1 predeclared: is donor selection the start-quality bottleneck?** (human: "improve and review how we
  select donors and starting points"; "feel free to on galvani run follow up exp verify this and pushing our performance").
  Context from official Round 4 raw (runs.csv/checkpoints.csv fetched at f071e0b2, sha256 = manifest): seament −0.935 with
  ~137k evaluations (our regime) is at −0.78 by 60 min, asuka/wzyfromhust −0.87/−0.86 at 15 min with ≤5k; we are +0.33 at
  15 min, −0.18 at 60. Our transplanted starts after the 90-step audition sit at merit +0.04…+1.3 (r4fr3dff-c10 phase log).
  * Stage A (`fused2/init_sweep.py`, lib-v4, fast core f6c48a2, A100): on the 10 R4 and 10 R3 topologies every donor outside
    the target orbit is transplanted as S2fT does and run 300 audition-style Adam steps; the best 64 continue to 1500. S2fT's
    own cap/audition/admission is replayed on the same target. Readouts: oracle best vs S2fT-admitted best at 300/1500 steps;
    overlap of the admitted 16 with the oracle 16; rank correlation of merit@1500 with donor loss, prior, Hamming, raw merit
    and S2fT audition merit.
  * Stage B (S2fTX, 4 h, A100, `--library` = the 16 lowest merit@1500 donors, per-topology cap 2): R4 official seeds vs a new
    lib-v4 control with S2fT's own selection (ctl-r4); R3 seeds 2026101701/02 vs the existing e4 (lib-v4) and s2ftx (v1) runs.
    Oracle selection spends sweep evaluations outside the budget: an upper bound on what better selection from this library
    can buy, not a submittable method.
  * Readout, no cutoffs: paired Δ (oracle − control) per topology, bootstrap 95 % CI, wins; best at 15/30/60/120 min.
    Reading: large Δ → selection is a lever, build a cheap predictor from stage A and test it on the reference simulator;
    Δ ≈ 0 with much deeper oracle starts → the main loop, not the start, limits 4 h depth; Δ ≈ 0 and oracle starts no deeper
    → library content limits starts (new donor sources needed).
  Launcher `fused2/init_chain.sh` (60 jobs: 20 sweeps 2.5 h, 40 runs 4.9 h; ≈ 215 A100-h), outputs `$R/fused2/runs-init1/`.
  Submitted 13:20 Berlin (Oct 30), Galvani a100-galvani/normal: jobs 3025769–3025828 (sweeps l2d-isw-*, oracle l2d-orc-*,
  control l2d-ctl-r4-*); list in fused2/data/init1-20261030/submitted.txt. Sources sha256: init_sweep.py e9204bff…,
  init_chain.sh ddabed8c…; s2ft_base/s2ftx/fused_kernel/chart/lib-v4 identical to local; core differometor-fast f6c48a2.
- 13:45 Berlin (Oct 30): **Human: the challenge is over; aim for a new approach that reaches the leaders' depth, fast solver
  allowed (research for an updated report / follow-up paper).** Observation: our deepest design (R4 c10, −0.82) sits on
  bounds in almost every coordinate (R 0/1 except couplers, masses 0.01/200 kg, lengths 0.1/4000 m, lasers 0/200 W,
  squeezers ≈0 of 10 dB), where the sigmoid chart has no gradient: Adam cannot change the skeleton, only kicks and
  transplants can. **DM1 predeclared** (`fused2/skeleton_moves.py`, `dm1_chain.sh`): from the 10 R4 fast-core best designs
  and the best stored design of each R3 topology, 6 greedy rounds of (moves) every single discrete flip (mirror
  wall/open/coupler 0.99, mass, length, laser power, squeezer 0/10 dB) + 300 Adam steps, vs (control) the same number of
  rows of equal-cost polish (z noise 1e-5) + 300 Adam steps. Readout: final merit per arm, paired Δ (moves − control)
  over 20 designs with bootstrap CI, which flip types are accepted. Reading: moves ≫ control → skeleton search is the new
  approach to build (population search over skeletons with fast re-solve); moves ≈ control → single flips are not enough
  (co-adapted), try paired/block moves or skeleton transplants. ≈ 20 jobs × ≤ 3 h on Galvani A100.
  Submitted 13:55 Berlin: Galvani 3026318–3026337 (l2d-dm1-*), list fused2/data/dm1-20261030/submitted.txt; skeleton_moves.py 9f4f0ac6…, dm1_chain.sh d231ed3c….
- 18:00 Berlin (Oct 30): **DM1 read out** (human via the parent session: "Read out DM1"; all 20 jobs COMPLETED 0:0, raw in
  fused2/data/dm1-20261030/raw/, SHA256SUMS). moves − control −0.015 (bootstrap 95 % CI −0.038 to +0.001, 7/20 better,
  median 0.000); R4 −0.029 (2/10), R3 −0.0002 (5/10). Designs starting ≤ −0.5 (14) moved ≤ 0.004 against polish; the
  mean is two unfinished R4 designs (c4 −0.486 → −0.669 vs −0.486; c6 −0.427 → −0.542 vs −0.427; coupler/open flips and one
  4 km length). 51/64 accepted flips gain < 0.001 (mass flips on dark elements); no squeezer flip accepted; deepest final
  −0.817. Reading (as predeclared): single flips are not enough for co-adapted deep designs; next probes are block moves
  or skeleton transplants. Readout docs/research/2026-10-30-dm1-result.md. INIT1 untouched.
- 18:30 Berlin (Oct 30): **DM2 and TS1 predeclared** (human via the parent session, verbatim: "then proceed and queue some
  of the follow ups to get us that last breakthrough"; Galvani only, ≤ ~200 A100-h, INIT1 untouched). Shared helpers
  `fused2/cells.py` (grid units: interior cell XY = ml/mr/mt/mb/center XY + sus masses; port PQ = mPQ, mPQsus,
  boundaryPQ; spaces touch two units); donors `fused2/data/deep20.json` (`make_deep20.py`: our 20 deepest designs).
  * **DM2** (`block_moves.py`): decision — do joint block rebuilds deepen deep designs where single flips (DM1) did not?
    From the same 20 deep designs, 4 greedy rounds, 168 rows per arm per round, 600 Adam steps per row; arms: random (one
    cell or port re-drawn uniformly on every key touching it), transplant (one unit takes the own values of a same-type
    unit of another deep design; half nearest position, half random), control (equal-cost polish, z noise 1e-5). Readout:
    final merit per arm; paired Δ (random − control, transplant − control) with bootstrap 95 % CI and wins; per-round
    acceptance and which units move. ≈ 2 h × 20 jobs ≈ 40 A100-h.
  * **TS1** (`ts_sweep.py`): decision — is S2fT's positional transplant (values copied by grid key into components of
    another type) wasting donor depth? On the 10 R4 and 10 R3 topologies, the 200 deepest lib-v4 donors plus deep20
    (orbit excluded) each give a positional start and a typed start (every type-mismatched unit replaced by the nearest
    same-type donor unit); 300 audition-style Adam steps, the best 32 per arm to 1500. Readout: per target best and
    8th-best merit@1500 per arm, paired donor-wise Δ at 300 steps, both with bootstrap CI over targets. Equal cost per
    arm. ≈ 20 min × 20 jobs ≈ 7 A100-h.
  * Reading: typed ≫ positional → change S2fT's transplant and run 4 h confirmation from typed starts after INIT1;
    block moves ≫ polish → build a block-move operator into a population search; both ≈ 0 → the class itself
    (start class beyond our library) is the limit.
  Smoke-tested on CPU (DM2 1 round × 8 rows; TS1 6 donors). Nice 1000 so INIT1 keeps priority.
  Submitted 18:45 Berlin: DM2 Galvani 3027144–3027163 (l2d-dm2-*, 3.5 h limit), TS1 3027164–3027183 (l2d-ts1-*, 1.5 h limit), nice 1000; lists fused2/data/{dm2,ts1}-20261030/submitted.txt. Sources: cells.py 4092cff0…, block_moves.py 21766bd7…, ts_sweep.py 0b66c2a1…, dm2_ts1_chain.sh 388eaee1…, deep20.json d9a4c4b9… (all equal on Galvani). Expected: TS1 as slots free (≈ 21:00–01:00), DM2 ≈ 01:00–03:00.
- 09:30 Berlin (Oct 31): **DM2 and TS1 read out** (human via the parent session: "Only DM2 and TS1"). All 40 jobs COMPLETED
  0:0; raw in fused2/data/{dm2,ts1}-20261030/raw (hashes = Galvani), readout `fused2/dm2_ts1_readout.py` →
  data/dm2-ts1-readout-20261031.txt. DM2: random − control −0.014 (CI −0.031 to −0.001), transplant − control −0.008
  (−0.018 to −0.000), 0/20 worse; vs DM1 flips −0.003 (−0.012 to +0.006); gains on start > −0.5 designs and R3 c8
  (−0.592 → −0.648, port transplants); deepest −0.817. TS1: typed − positional best@1500 +0.256 (+0.178 to +0.334),
  8th +0.451, median donor Δ@300 +0.368; typed better on 2/20. Predeclared reading: neither lever; positional transplant
  stays; the start class is the limit. INIT1 not read out: 20/40 four-hour runs TIMEOUT at 4:55 (paired by topology:
  R4 c2/c3/c4/c5/c7/c10, R3 c1/c3/c8/c9), no result.json; accounting in data/init1-20261030/sacct.txt; rerun is the
  human's call. [Readout](../../docs/research/2026-10-31-dm2-ts1-result.md).
- 10:50 Berlin (Oct 31): **INIT1 partial readout; INIT1b and NC1 predeclared, NOT submitted** (human via the parent
  session: "both init1 and new class"; plans with costs first, launch only on approval). Raw: fused2/data/init1-20261030
  (raw/ = runs-init1, e4-controls/, 151 files = Galvani). `init1_readout.py` (76a2d24a…) → readout-partial-20261031.txt.
  * Stage A (all 20): S2fT-admitted best − oracle best +0.150 @300 (CI +0.089 to +0.224), +0.190 @1500; overlap 1.6/16;
    Spearman merit@300 vs prior −0.01, donor loss −0.04, Hamming +0.12, S2fT audition +0.56.
  * Stage B PARTIAL (10 topologies that did not overrun): oracle − control −0.119 (CI −0.208 to −0.048, 9/10), already
    −0.129 at 15 min. R4 clean pairs 4/4 (−0.168; −0.072 without c9 whose control never reached the fused phase); R3
    controls are Oct 18 E4 runs on the older core (≈1.46× fewer evaluations). Non-random subset (fewer lasers).
  * Overruns: 14 silent (no main-loop output in 4.9 h: R4 c2/c3/c5/c7/c10, R3 c3/c9), 6 stalled after the 0.75
    annealing-clone fork (R4 c4, R3 c1/c8). Not throughput, not topology alone (same R3 topologies finished on Oct 18–19),
    not one node; all overrun topologies have ≥ 6 laser ports (finished mean 4.4). Cause open (stdout was buffered).
  * **INIT1b** (`init1b_nc1_chain.sh` 872587ab…, `diag_run.py` 5990dbc7…: unbuffered, SIGUSR1 stack dumps every 5 min,
    GPU sampling; CPU smoke: dumps and clean exit): D0 2 × 1 h S2fTX on R4 c2 and c4 (≤ 3 A100-h) → if a stall
    reproduces, fix before rerunning; rerun the 20 overrun runs with the existing oracle libs, 6 h limit (≈ 85 A100-h,
    ≤ 120); optional fresh lib-v4 R3 controls, 10 × 2 seeds (≈ 85 A100-h). Readout as Oct 30 13:05 over 20 topologies,
    plus R4/R3 and laser-count splits.
  * **NC1** (`nc_sweep.py` 1898c19f…): decision — do starts built by rules without our library reach deeper than library
    transplants at equal cost? Arms uniform / skeleton (random class values) / power (all lasers 200 W, squeezers off,
    4 km p 0.8, 200 kg p 0.9, mirrors wall/coupler/open 0.5/0.3/0.2), class values 2 % inside bounds; 1184 starts ×
    300 steps, best 64 to 1500 per arm. Control: INIT1 stage A library sweep (same starts, steps, merit; exists).
    Readout: per target best and 8th-best merit@1500 per arm − library, starts below 0; bootstrap CI over 20 targets,
    wins. Calibration from the 10 finished pairs: 4 h ≈ merit@1500 − 0.18 (SD 0.10, less for deeper starts), so a class
    with a path to −0.9 shows ≈ −0.75 at 1500 steps (library best mean −0.43); stage 2 (separate approval) = 4 h S2fTX
    from that arm's 16 best starts on the 10 R4 topologies vs the oracle runs (≈ 43 A100-h); only feasible 4 h results
    near −0.9, verified on the reference simulator, count. CPU smoke 8 starts × 10 steps per arm; 3 unit tests.
    20 jobs × ≈ 2.2 h ≈ 44 A100-h (3 h limit). [Plans](../../docs/research/2026-10-31-init1-partial-and-plans.md).
- 11:15 Berlin (Oct 31): **D0 and NC1 submitted** (human, verbatim: "D0 + NC1 first"; INIT1b rerun and ctl3 not
  submitted). Uploaded nc_sweep.py 1898c19f…, diag_run.py 5990dbc7…, init1b_nc1_chain.sh 872587ab…, test_nc_sweep.py
  (hashes equal on Galvani; dependencies init_sweep/skeleton_moves/s2ft_base/s2ftx/fused_runner/case lists equal to
  the INIT1 copies; NC1 unit tests pass with Galvani's Python). Galvani a100-galvani/normal, queue otherwise empty:
  D0 3029396 (r4 c2) and 3029397 (r4 c4), 1.5 h limit, `$R/fused2/runs-init1b/`; NC1 3029398–3029417 (r4 c1–c10,
  r3 c1–c10), 3 h limit, `$R/fused2/runs-nc1/`. Lists in fused2/data/{init1b,nc1}-20261031/submitted.txt.
  Expected: D0 ≈ 1.2 h after start; NC1 ≈ 2.2 h per job.
- 17:35 Berlin (Oct 31): **NC1 and D0 read out** (human: "Yes, read out NC1"). Raw rsynced to
  fused2/data/{nc1,init1b}-20261031/raw, 41 + 6 files equal to Galvani SHA-256; sacct.txt saved. NC1 per the
  predeclared readout (`nc1_readout.py`): best − library +1.10 / +1.13 / +1.23 (uniform / skeleton / power, CIs exclude
  0, 0/20 wins); 8th best +1.52 / +1.92 / +1.78; starts below 0 at 1500: library 45.1 of 64, arms 0. Far from the
  −0.75 bar; no stage 2. D0: c4 completed (−0.613 at 1 h, passed 0.75); c2 timed out with all 19 stack dumps at
  s2ftx.py:193 (first fused-kernel call in `_warmup`), GPU 0 % throughout. Read-only cluster access; nothing launched.
- 17:40 Berlin (Oct 31): **LP1 predeclared** (human: "Yes, run it offline"; no cluster, no API). Question: can a start
  prior learned on other targets pick deep starts on an unseen target, and does the start's structure carry signal
  beyond generic donor quality? Data: INIT1 stage A (20 targets × 1184 lib-v4 donors). `fused2/lp1_features.py`
  re-transplants every donor exactly as init_sweep.py (checked by recomputing raw merit on 8 donors per target) and
  counts topology-invariant structure (single class counts by group, joint length-plus-end-mirror classes, per-port
  laser/squeezer/mirror/space/mass tuples) plus donor metadata. `fused2/lp1_readout.py` (protocol in its docstring,
  committed before any fit): leave one target out; selectors of 16 = random, s2ft, donor_mean, learned (GBM on all
  features), structure (GBM on structure only), audit20, hybrid (learned top 128 → audit20), oracle. Primary: regret
  of best merit@300 vs oracle with bootstrap CI over 20 targets; paired learned − s2ft/random/donor_mean,
  structure − donor_mean, hybrid − audit20. Secondary: Spearman, oracle overlap, best merit@1500. Model
  hyperparameters fixed in the script, no tuning on held-out targets.
- 18:15 Berlin (Oct 31): **LP1 read out** as predeclared (readout 17:58–18:08, after a76d38b5). Regret vs oracle
  (best of 16 at 300 steps): random +0.48, donor_mean +0.45, structure +0.33, learned +0.23, s2ft +0.15, audit20
  +0.11, hybrid +0.10. learned − random −0.24 (20/20); learned − donor_mean −0.22 (CI −0.35 to −0.09); structure −
  donor_mean −0.12 (CI −0.27 to +0.02); learned − s2ft +0.08 (CI +0.03 to +0.14); hybrid − audit20 −0.01 (CI −0.06 to
  +0.04). Spearman: donor_mean +0.10, learned +0.30, structure +0.29, audit20 +0.39. Transplant reconstruction exact;
  local differometor-fast differs from Galvani's (raw merit gaps ≤ 0.17 on poor designs), features unaffected.
- 18:25 Berlin (Oct 31): **LP2 predeclared** (human: "Yes, test steering"; offline, no cluster or API). Question:
  does the LP1 structure prior, trained only on library starts, rank NC1's rule-built starts by depth, so it could
  steer a generator outside the library? `fused2/lp2_steer.py` (protocol in its docstring, committed before the
  build and any fit): NC1 starts regenerated from their stored seeds; structure features only, class thresholds
  widened to 5 % (NC1 sits 2 % inside bounds); LP1's fixed trees trained leave-one-target-out on library starts;
  per arm rho, gain16 vs random 16, enrich64 and calibration, bootstrap CI over 20 targets. `lp1_features.py` gains
  an `eps` argument with the LP1 default unchanged.
- 18:40 Berlin (Oct 31): **LP2 read out** as predeclared (after 9dfa8341). NC1 regeneration exact (8 starts per arm
  on R4 c7). Per arm (uniform / skeleton / power): rho +0.011 / +0.013 / +0.025 (CIs −0.003..+0.025, −0.009..+0.033,
  +0.005..+0.043); gain16 +0.015 / −0.031 / −0.123 (all CIs span 0); enrich64 0.048 / 0.066 / 0.063 (random 0.054);
  predicted percentile 0.49–0.52 vs realised 0.89–0.93; audit20 rho +0.08 to +0.11. No transfer; no steering.
- 19:10 Berlin (Oct 31): **GC1 predeclared, not submitted** (human: "Yes" to pre-registering the gray-start and
  power-flow ideas; Leonardo checked read-only: `AIFAC_P02_1675` live, 20261026–20270126, 40,000 local h, 0 used).
  Decision: can structure emerge from continuation schedules instead of library donors? `fused2/gc_sweep.py`, NC1
  budget per arm (1184 starts × 300 steps, best 64 to 1500 on the true objective): relax (NC1 uniform starts, same
  seeds; power limits ×10 → ×1 log-linearly by step 200), grayplain (class coordinates u = sigmoid(N(0, 0.5)), rest
  uniform), gray (+ hardening penalty λ·mean distance to the nearest class value, λ 0 → 2 over steps 100–300),
  grayrelax (both). Updates follow the scheduled objective; best-so-far uses the true merit from the same forward pass
  (equal evaluations). Tests (`test_gc_sweep.py`, CPU): gray starts, schedules, and the unscheduled evaluator equals
  `make_grad_eval` in merit and gradient on R4 c7. CPU smoke (16 starts, 30 + 20 steps, 4 arms) ran end to end.
  Readout `gc1_readout.py` (docstring): each arm − library; relax − NC1 uniform; grayplain − NC1 uniform; gray −
  grayplain; grayrelax − gray; best and 8th-best merit@1500, starts below 0; bootstrap CI over 20 targets. Stage-2
  bar as NC1 (≈ −0.75 at 1500). Launcher `gc1_chain.sh` (20 jobs, 4 h limit, ≈ 55 A100-h), awaiting approval of
  where to run it. The power-flow constructor (PF1) needs a design pass on the power computation first; not
  predeclared yet.
- 19:15 Berlin (Oct 31): **GC1 submitted on Galvani** (human, verbatim: "Okay, then please, yes, run on Galvani. And
  in the meantime, set up Leonardo and do the first test runs there"). Preflight: queue empty; dependencies
  (nc_sweep, init_sweep, skeleton_moves, s2ft_base, test_nc_sweep, case lists) hash-equal to local; uploaded
  gc_sweep.py d3b5e4e9…, test_gc_sweep.py e29db312…, gc1_chain.sh 3038b621…, gc1_readout.py 93f63439… (hashes equal);
  Galvani venv provides squashed_relu_penalty, thresholds 3.5e6/2e3/1e-2 and aux power_values; light tests pass with
  Galvani's Python. Jobs 3031192–3031212 (r4 c1–c10, r3 c1–c10), list in fused2/data/gc1-20261031/.
- 19:15 Berlin (Oct 31): **Leonardo 1675 qualification started.** Q0: venv (python/3.11.7 module, Galvani freeze,
  jax 0.9.0.1 with cuda12 plugin, driver 535.274.02), dfbench 0.3.3 / differometor 0.0.5 / differometor-fast src /
  fused2 code and assets copied from Galvani: 209 files hash-equal. Q1 smoke 63060632 (debug QOS, 15 min): devices,
  parity on 64 R4 c1 donors vs INIT1 raw merits, batch 1/8/16 call times. Next: Q2/Q3 (init_sweep rerun on R4 c1 and
  R3 c2 vs Galvani curves and timings), Q4 (four 1 h S2fTX side by side on one node incl. R4 c2). All on
  aifac_p02_1675 only.
- 19:35 Berlin (Oct 31): **Leonardo Q1 passed** (63060632, COMPLETED 4:20, account aifac_p02_1675; saldo not yet
  updated). A100-SXM-64GB, driver 535.274.02, JAX sees CudaDevice 0. Parity on 64 R4 c1 donors vs INIT1 Galvani raw
  merits: median |diff| 1.1e-6, max 0.15 (same pattern as the Mac re-evaluation; poor designs only). Fused objective
  call: batch 1 0.0071 s, 8 0.0278 s, 16 0.0467 s. Submitted Q2/Q3 sweeps 63060978 (R4 c1), 63060980 (R3 c2) and Q4
  co-scheduling 63060982 (R4 c1/c2/c4/c7 side by side, 1 h each); compare with `leonardo/q23_compare.py`. Q5 (80
  GPU-h replication) waits for Q2–Q4.
- 23:00 Berlin (Oct 31): **Leonardo Q2–Q4 read out** (human: "Logged in, go"). 63060978/63060980/63060982 COMPLETED
  0:0 on aifac_p02_1675; raw in `fused2/data/leonardo-q-20261031/` (SHA256SUMS equal to Leonardo side, sacct.txt,
  q23-readout.txt). Step-0 merits equal to 2e-9; trajectories drift (merit@300 median |diff| 0.06–0.08), best@1500
  R4 c1 −0.292 G / −0.273 L, R3 c2 −0.593 / −0.603; sweep 1.08–1.09× Galvani time. Q4: R4 c2 compiles in 85 s with 8
  CPUs and reaches −0.428 (D0 hang = CPU-starved compile, most likely); R4 c4 same seeds −0.638 vs −0.613, 161 vs 167
  evals/s with 4 runs per node. Q5 not submitted. GC1 interim (7/20 targets, not a readout): every arm ≈ +1 above the
  library, no start below 0.
- Nov 1 Berlin: **GC1 read out** (human: "Yes, read out later" / "Logged in, go"). 3031192–3031212 COMPLETED 0:0;
  raw in `fused2/data/gc1-20261031/` (SHA256SUMS equal to Galvani's, sacct.txt, readout-20261031.txt); code hashes
  equal the committed sources. Every arm − library +0.99 to +1.11 (best@1500), 0/20, no start below 0. relax − NC1
  uniform +0.02 (−0.06..+0.09); grayplain − NC1 uniform −0.04 (best), −0.12 (8th, −0.19..−0.05); gray − grayplain
  −0.07 (−0.16..−0.00); grayrelax − gray +0.09 (+0.03..+0.15). Stage-2 bar not met; no confirmation run.
- Nov 1 Berlin: **Q5 predeclared before any run** (human: "Yes, submit Q5"). Change from the Oct 31 sketch (ten R3
  topologies × 2 seeds against E4): the E4 runs (Oct 19) used an older differometor-fast (share_core False, about 113
  vs 160 evals/s), so a Leonardo rerun would confound cluster with simulator version. Q5 instead replicates the 16
  completed INIT1 four-hour runs with today's code: ctl-r4 c1/c6/c8/c9 (lib-v4, official seeds) and orc-r3
  c2/c4/c5/c6/c7/c10 × seeds 2026101701/02 (their oracle libraries, hash-equal copies). Same fused_runner flags
  (`--k-steps 32 --commit-rows 4 --eval-equivalent --budget 14400`); fused_runner.py on Leonardo = Galvani
  (27a904f8…). Four runs per node, 8 CPUs each; 4 jobs × 4 GPUs × ≤ 5 h ≈ 70 GPU-h on aifac_p02_1675 only. Readout
  `fused2/leonardo/q5_readout.py`: Leonardo − Galvani best per pair (mean, bootstrap CI, k/16), against the one-run spread
  on Galvani from seed pairs (orc-r3 sd 0.036, e4 sd 0.070), and the evals/s ratio. Effect sizes only.
- Nov 1 Berlin: **Q5 submitted** on aifac_p02_1675: 63105259–63105262 (groups 0–3 of `leonardo/q5_cases.txt`, 4 runs
  each), all PENDING (Priority). Uploaded q5 files and oracle libraries hash-equal; fused_runner/s2ftx/fused_kernel/
  s2ft_base/lib-v4 on Leonardo equal to Galvani. Output `$L/runs/q5/`; raw goes to `fused2/data/leonardo-q5-20261101/raw/`.
- Nov 1 Berlin: **Q5 launcher bug, resubmitted** (human: "Logged in, go"). 63105259–63105262 started 11:32–11:40 UTC and
  COMPLETED in 4–5 s without starting any run: the cases were piped into `while read`, so the background sruns lived in
  a subshell that the job's `wait` did not see (cost ≈ 20 GPU-s). Fixed (process substitution, `--input=none`),
  mock-tested locally (job waits for all four), logs kept in `$L/runs/q5/launcher-bug-20261101/`. Resubmitted the same
  Q5 unchanged otherwise: 63111764/66/68/70 (PENDING) and a debug-QOS launcher smoke 63111762 (group 0, 60 s budget,
  output `$L/runs/q5-smoke/`). Runs, flags and readout unchanged.
- Nov 1 Berlin: **Q5 launcher smoke passed** (63111762, debug QOS): all four group-0 runs started side by side, ran
  580–600 s and wrote result.json (status success, 153–175 evals/s); the job waited for all four. The queued Q5 jobs
  63111764/66/68/70 stay as submitted. Smoke output `$L/runs/q5-smoke/` (not part of the readout).
- Nov 1 evening Berlin: **Q5 read out** (human earlier: "Yes, read out later"). 63111764/66/70 COMPLETED 4:12;
  63111768 TIMEOUT: both R3 c6 runs (topology 196619468) silent after "Random seed" for 5 h (warmup hang with 8 CPUs);
  the R3 c5 runs on the same node finished. Raw rsync'd to fused2/data/leonardo-q5-20261101/ (launcher-bug excluded),
  SHA256SUMS equal, sacct saved. Deviation: q5_readout.py skips missing Leonardo results and prints them; no other
  change. 14 pairs: mean −0.019 (CI −0.076..+0.028), median +0.016, deeper 6/14; evals ratio median 0.96. One-run
  sd on Galvani 0.036 (orc) / 0.070 (e4). Note docs/research/2026-11-01-leonardo-q5-result.md.
- Nov 2 morning Berlin: **PF1 pre-registered** (human: "Yes, pre-register"). Protocol
  docs/research/2026-11-02-pf1-protocol.md, readout fused2/pf1_readout.py, launcher fused2/leonardo/pf1.sbatch with
  pf1_cases.txt (NC1's 20 targets). pf_sweep.py now draws NC1's own power starts (seed 20261031, arm index 2) so each
  PF1 start is paired with an NC1 power start; dfbench imports in pf0_power_census.py made lazy (output unchanged).
  Nothing submitted; launch (debug smoke, then 5 nodes) needs the human's go.
- Nov 2 Berlin: **PF1 launched on Leonardo** (human: "Yes, launch PF1"). Code copied to $L/src/fused2 (pf_sweep.py
  5ac388cc, pf0_power_census.py 6b8db2de, pf1.sbatch f76e7fc4, pf1_cases.txt 0e8e7da3; s2ft_base, init_sweep,
  nc_sweep, skeleton_moves hash-equal). Debug smoke 63206282/84/85/86 and 63206837 (group 4 after the 4-job debug
  QOS limit) COMPLETED in 6.5 min each, 20/20 targets wrote results, no errors, R3 c6 included. Screen
  63208134/35/37/39 (groups 0-3, submitted as their smoke passed) and 63209107 (group 4), aifac_p02_1675 only.
- Nov 2 evening Berlin: **PF1 read out** (human: "give me an update"). All 5 jobs COMPLETED 0:0 2:12–2:39; raw
  rsync'd to fused2/data/pf1-20261102/ (45 files, SHA256SUMS equal; sacct saved); every result carries the committed
  code hashes. Pre-registered readout unchanged: resonly closes 0.68 (CI 0.60..0.76) of NC1 power's gap to the
  library (best, 1500 steps), pfres 0.63, pfroute 0.67; chain and routing add nothing detectable; all arms still
  +0.39..+0.46 behind the library. Note docs/research/2026-11-02-pf1-result.md.
- Nov 2 evening Berlin: PF1 census done (resonly 2.23 legs>3MW / series 0.90 / resonant 0.79; pfres, pfroute alike):
  routing follows the lock. Correction to the PF1 local check: NC1's generator stream depends on n, so its 32 local
  starts were not NC1's first 32 (same distribution); the n = 1184 screen is paired exactly (step-0 merits equal).
  **PZ1 pre-registered** (human: "Can we write our own ... and test with that?" and "also the follow ups sound
  nice"): pz_sweep.py 1cb703fb (chart / resmid / librand), pz1_readout.py d67dabe4, leonardo/pz1.sbatch 4a5bd2d8;
  pairing verified on R3 c2 at n = 1184. Not submitted.
- Nov 2 late Berlin: **PZ1 launched on Leonardo** (human: "Yes, launch PZ1"). pz_sweep.py, pz1.sbatch copied; 10
  files hash-equal incl. lib-v4.json. Debug smoke 63272983/86/87/88 COMPLETED, 16/16 targets, no errors; screen groups
  0-3 submitted as their smoke passed: 63273623, 63273624, 63274101, 63274266 (aifac_p02_1675). Smoke group 4
  (63273622) was running when the Leonardo SSH certificate expired; screen group 4 waits for its check.
  Certificate renewed by the human; smoke group 4 (63273622) COMPLETED, 20/20 targets passed; screen group 4
  63277939 submitted. All five screen jobs PENDING (Priority).
- Nov 2 night Berlin: **H2H pre-registered** (human: "Yes, after PZ1", then "queue them already or do we need these
  intermediary results?"). Zero-shot path gained `--start-sampler resonant` (zs_samplers.resonant_x = PF1 resonly)
  and `--native-slots K` (first draft `--admit-merit` admitted 0 resonant chains in a local 4-min run because they
  need ~300 steps to turn feasible; replaced before any cluster run). Tests lab/tests/test_zero_shot.py 13 passed
  incl. bitwise defaults. Protocol docs/research/2026-11-02-h2h-protocol.md, launcher leonardo/h2h.sbatch,
  h2h_cases.txt (30 runs), readout h2h_readout.py. Not yet submitted.
  Correction: committed h2h_cases.txt had lost its flag column in the reorder; first smoke (63283295-98) ran
  plain S2fTX for every arm and is set aside (runs/h2h-smoke-noflags-20261102), 97/98 cancelled; file regenerated
  (1998a2a9) and checked line by line before resubmitting the smoke.
- Nov 2 night Berlin: **KL1 pre-registered** (human: "keep pushing on this idea little more do and queue some runs",
  after the weight-space-programming discussion). kl_sweep.py (role reader, knowledge library, arms marg / role /
  roletun), kl1_readout.py, leonardo/kl1.sbatch; tests lab/tests/test_kl_sweep.py 3 passed; local R3 c2 check
  fused2/data/kl1-local-20261102. H2H smoke cases 1-5 passed with intended settings; screen groups 0-3 queued
  (63286852, 63286853, 63288476, 63288390).
  Queued (all PENDING, Priority): PZ1 5 jobs, H2H 8 jobs (smoke 30/30 correct after the case-file fix), KL1 5 jobs
  (smoke 20/20). About 230 A100-h on aifac_p02_1675 in total.
- 2026-11-03/04: Leonardo held all 18 jobs ~24 h (PartitionConfig, ~6,900 jobs cluster-wide); time limits lowered at
  the human's request (PZ1/KL1 3:15, H2H 4:30), protocols noted. PZ1 COMPLETED Nov 4 (20/20, hashes equal), read out
  with pz1_readout.py: chart +0.30 of the gap but no lock (~10 % tunings resonant); resmid lost (share -0.50);
  librand behind NC1 power (share -0.26): the library's advantage is its lock. Library mirror tunings 97 % beyond
  ±300° (descriptive). docs/research/2026-11-04-pz1-result.md; data fused2/data/pz1-20261104.
- 2026-11-05: KL1 COMPLETED (20/20, hashes equal), read out with kl1_readout.py: marg 0.60, role 0.74, roletun 0.63
  of the gap (resonly 0.68); role − marg −0.17; roletun − role +0.14; library − roletun −0.46; role − library +0.31
  on 20/20. Per-role knowledge adds a little; a quarter of the library advantage is joint.
  docs/research/2026-11-05-kl1-result.md; data fused2/data/kl1-20261105.
- 2026-11-05: H2H COMPLETED (30/30 success, hashes equal), read out with h2h_readout.py: res − ctl +0.41, mix − ctl
  +0.06, ctl − seament +0.38, ctl − s_boehler −0.14. Resonant starts do not carry to four hours; no arm near rank 1.
  docs/research/2026-11-05-h2h-result.md; data fused2/data/h2h-20261105.
