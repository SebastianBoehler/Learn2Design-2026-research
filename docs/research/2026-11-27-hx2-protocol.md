# HX2 protocol: measuring and controlling overfitting in agent-written search methods (November 27, 2026)

Written before any HX2 score was seen (smokes excepted, which are not scored). Builds on the
[HX1 protocol](2026-11-26-hx1-protocol.md), [HX1 result](2026-11-26-hx1-result.md) and runs alongside the
[HX1 follow-up](2026-11-27-hx1-followup-protocol.md) without touching its files, jobs or data. Owner approval, verbatim:
"Agree implement all and start runs".

## Why

HX1's long-context arm narrowed (4 labelled families, 60 % in one); its best method (long-r12, development −0.51) lost
0.14 on held-out Round 4 at 30 minutes, its follow-ups never reproduced −0.51 and its r6→r12 gain was almost all on
Round 3 c2. The steered arm had 12 labels but nearly one scaffold; its best (steered-r14, −0.54) lost 0.07 and was
reproduced by later rounds. Two lessons: family labels measure names, not mechanisms; self-review on the development
score cannot detect overfitting. HX2 builds measures for both, calibrates them on the 40 frozen HX1 candidates and runs
one arm whose controller uses them.

## Measures (`lab/hx2/measures.py`; Step 1 is offline over HX1, `lab/hx2/offline.py`)

- **(a) Re-run gate.** A candidate whose development mean beats the incumbent's confirmed mean is re-run on both
  development cases with a fresh optimizer seed (`ctx.rng`; the evaluator is otherwise HX1's). Its confirmed score is
  the per-case mean over the two runs; re-run noise is the mean absolute run-to-run difference.
- **(b) Task balance.** Per-case change against a reference (library control, or the incumbent); worst-case change
  next to the mean; the best case's share of the gain; *single-task gain* = the mean improves while one case does not.
- **(c) Behaviour fingerprint.** Per case: the final design in unit-box coordinates (RMS distance), the surviving
  donors (library indices nearest, in non-tuning coordinates, to the feasible rows evaluated in the last quarter of the
  budget; Jaccard distance) and the best-so-far curve shape (values at 25–100 % of the budget minus the final value,
  plus the time of the first feasible record). Diversity = mean pairwise distance. *Near-duplicate:* every available
  component is within the re-run envelope, the largest distance between two runs of the same code on the same case.
  The HX2 evaluator (`lab/hx2/evaluator.py`) records survivors and bounds; it copies rows only after 75 % of the
  budget into a 2,048-row reservoir and computes survivors after the clock stops, so scoring is HX1's.
- **(d) Code structure.** Jaccard similarity of 5-shingles of the normalised AST (identifiers renamed by first use,
  constants blanked, `ctx` API names kept); a local open code embedding (`nomic-embed-text` through Ollama on this
  machine; no project data leaves it); scaffold features from the `ctx` calls used (transplants, resonate, Adam, coarse
  grids) plus a racing structure (argsort inside a loop); *library-race scaffold* = transplants + Adam + racing; the
  number of numeric constants.

## Cases and clusters

- *Development:* Round 3 c2 (650941223) and c4 (1363760596), 15-minute budget scored at 15 minutes, as in HX1.
- *Hidden validation (Step 3 only):* Round 3 c5 (1795982962) and c8 (1410548495), drawn with
  `np.random.default_rng(20261127).choice([1, 3, 5, 7, 8, 9, 10], 2)`; c6 is excluded for its recorded warmup hang.
- *Fresh set 1 (Step 2):* the first five of the HX1 follow-up's fresh topologies (`hx1-20261126/fresh-cases.json`,
  fx-c1..c5: 1702297265, 792750861, 687369548, 343844767, 1711113349).
- *Fresh set 2 (Step 3 test):* ten new topologies from `lab/hx2/fresh_cases2.py` (`hx2-20261127/test-cases.json`):
  HX1 follow-up's rule (public generator, challenge readouts, no challenge or difo-public seed, orbit outside every
  Round 3/4 task) with meta seed 20261128, also excluding HX1's ten fresh seeds and their C4 orbits. Topology seeds
  58841202, 1948502731, 1524985008, 1451740114, 2089018043, 1439854575, 2053001238, 892900572, 1381817227, 906800745;
  none appears in this checkout outside the HX2 data directory. No set used for an HX2 decision is used for its test.
- *Engine identity:* `differometor-fast` sorted `src/**.py` digest d413370f on Leonardo and Galvani (checked today);
  frozen `fused2` modules as in the HX1 follow-up; HX2 has its own copies under `l2d/src/hx2` (Leonardo) and
  `sb/hx2` (Galvani).

## Step 2: calibration on HX1's candidates (Galvani)

- All 40 HX1 candidates (rounds 1–20 of both arms, frozen by SHA-256 in `step2-candidates.json`) at 15 minutes on
  fx-c1..c5 with the HX2 evaluator (200 evaluations), plus development re-runs (seed 2027) of the five best development
  candidates per arm (20 evaluations). One A100 per evaluation, `gehler`/`a100-galvani`/`normal`, jobs at nice 10,000
  so the HX1 follow-up's jobs (same user) keep priority, submitted through HX2's copy of the follow-up's held-submit
  controller (`lab/hx2/galvani/submit.sh`, own lock, nonce and ledger root).
- *Readout (`calibrate.py readout`):* correlation (Pearson and Spearman, bootstrap 95 % intervals over candidates) of
  development score with the fresh mean, overall and per arm; per-candidate gap = fresh − development; for every
  measure in (a)–(d), its Spearman correlation with the gap and with the gap's residual after regressing on the
  development score (regression to the mean is expected and is not a finding about the measure). For the ten
  re-run candidates: does the confirmed score rank the fresh score better than the first score.
- *Caveats fixed now:* development scores come from Leonardo and fresh scores from Galvani; a cluster offset shifts
  every gap equally and does not affect correlations across candidates. Fresh topologies differ in difficulty from the
  development pair, so the absolute gap has an offset; only its variation across candidates is read. n = 40 (10 for
  (a)), so intervals will be wide; no measure is accepted or rejected by a cutoff.

## Step 3: HX2 run (Leonardo debug QOS, as HX1's rounds)

- *Same as HX1:* worker Sonnet 5.5 through `claude -p` (no tools), HX1's task text and controls, the Opus labeller
  (labels recorded, not used for control), development cases and budget, one debug node per round, 20 rounds.
- *Added to the prompt:* the rules below and an archive grouped by behaviour cluster (members, best score, scaffold
  shares, surviving donors) with per-case development scores, re-run scores and one hidden bit per method.
- *Round 0:* the library-halving control on the hidden cases and re-run (seed 1000) on the development cases; the
  development reference is the mean of HX1's run and this re-run; its re-run pair seeds the re-run envelope.
- *Each round:* the candidate on c2, c4, c5, c8 (one node). Then:
  1. *Thresholdout* (Dwork et al., Science 2015): query = candidate − control mean merit on development (S) and on
     hidden (H). "Does not generalise" if H − S exceeds T + Laplace noise (T = 0.10, σ = 0.03; threshold noise 2σ,
     comparison noise 4σ; budget 20 over-threshold answers; seed 20261127). One-sided. T sits between HX1's two
     observed development→held-out losses (0.07 steered-r14, 0.14 long-r12), so a loss like long-r12's would usually
     be flagged and one like steered-r14's would not. Only the bit reaches the worker.
  2. *Behaviour cluster:* nearest earlier candidate that is a near-duplicate (re-run envelope so far) gives the
     cluster; otherwise a new cluster (novel).
  3. *Re-run gate:* a feasible candidate below the incumbent's confirmed mean (or the first) is re-run at once (seed
     1000 + round, 2 GPUs). It becomes the incumbent if its confirmed mean is lower than the incumbent's, it is no
     worse on either development case (confirmed per-case means) and Thresholdout did not flag it.
- *Mode of the next round:* **nurture** if the newest mechanism line has fewer than 3 attempts and none became the
  incumbent (a line opens with every explore round whose candidate is not in the incumbent's behaviour cluster,
  crashed or infeasible ones included; the worker sees the line's best code and its last development feedback); else
  **explore** after 2 consecutive free/exploit rounds without a new incumbent (the worker must behave differently from
  the incumbent's cluster and every cluster with ≥ 3 members, described by members and scaffold); else **exploit**
  (refine the incumbent, code shown); round 1 free. Behaviour clusters, not labels, define what "different" means.
- *Logged:* every decision is frozen in `rounds/rNN.json` (mode, cluster, envelope, Thresholdout gap and answer,
  re-run, gate reason, line) so a restart continues identically.
- *Selection:* HX2's incumbent after round 20, frozen by SHA-256 before any test job. If the best single-run
  development candidate differs and the budget allows, it runs as a labelled extra (what HX1's rule would have picked).

## Final test (Galvani, fresh set 2)

HX2's incumbent, steered-r14 and long-r12 (frozen HX1 modules, sha 1abced0f… and 111f862d…) with the HX2 evaluator and
ctl (S2fTX + lib-v4 at its own 1,800 s schedule, optimizer seeds from `test-cases.json`), 30-minute budget, one A100
each, on the ten test topologies. Readout (`final.py readout`): best feasible merit at 15 and 30 minutes per case; paired
differences of HX2 against each with bootstrap 95 % intervals over cases and counts of deeper cases. All four on one
cluster. As in HX1, budget-scaled modules may have no 15-minute value; that is reported as missing. HX2 vs HX1 is one
replicate per arm and is read descriptively.

## Budgets and resources

- *Caps for the whole task:* 130 A100-hours across clusters and 30 USD of model calls (CLI-reported list cost, ledger
  `hx2-20261127/ledger.jsonl`). Planned: Step 2 about 62 (stop at 66), Step 3 at most 40 (the orchestrator stops before
  a round that could cross it), final test about 22, smokes under 1.
- *Leonardo:* `aifac_p02_1675` only, `boost_usr_prod`, `boost_qos_dbg`; one HX2 job at a time so the HX1 follow-up keeps
  the other debug slot. *Galvani:* preflight per `docs/operations/mlcloud.md` done today (cluster `galvani`,
  association `gehler`/`normal,vs`, normal QOS 36 GPUs per user shared with the follow-up, control-plane tests 104
  passed). Jobs recorded in `fused2/leonardo/submitted.txt` and `hx2-20261127/galvani-submitted.txt`.
- *Never touched:* HV1 65300645–65300650, all `r11e*`, `fusion-fulltargets045`, every HX1 or HX1 follow-up job and file.
  If SSH authentication fails, the affected step stops after six short retries and is reported.

## How results will be read

- Step 2 says which measures carry information about the development→fresh loss beyond the development score, with
  intervals; with n = 40 a null is weak evidence. It does not change Step 3's frozen controller.
- Step 3 asks whether the measures-driven arm ends with a method that holds up on new topologies at least as well as
  HX1's best, and how its coverage (behaviour clusters, scaffold share) compares. One replicate; effect sizes only.

## Deviation, November 27 (before any HX2 round was scored)

Owner, verbatim: "Also shift then more runs to Galvani". Three delegates now share Leonardo's debug limit (HX2 round 1,
65337445, waited on `QOSMaxJobsPerUserLimit`) and the normal queue barely moves; on Galvani HX2 may hold at most 12 jobs
at once (shared per-user cap). Changes, all before any round-1 score:
- *Rounds move to Galvani* (one A100 per evaluation, same controller, `HX2_SITE=galvani`). Leonardo 65337445 (pending)
  was cancelled by exact ID; its worker proposal is kept as `rounds/r01-leonardo-abandoned.py` and round 1 is proposed
  again. Round 0 is redone on Galvani (control on the hidden cases, control re-run on the development cases) so each
  Thresholdout query and re-run compares runs from one cluster; the Leonardo round 0 (65336935, 1.10 A100-h) is kept
  as `round0-leonardo.json` and not used. The development reference stays the mean of HX1's Leonardo control run and
  the re-run; the cluster check of November 1 found no offset (−0.019, CI −0.076 to +0.028).
- *Throttling:* Step 2 keeps at most 6 jobs queued (6 slots stay free for the rounds; at most 12 HX2 jobs in all). The
  149 Step-2 jobs that were still pending were cancelled by exact ID (`step2-cancelled-20261127.txt`) and are
  resubmitted under new batch names through the same controller; the 36 already running continue. The final test
  submits in batches under the same cap. All four final arms stay on Galvani.
- *Cost so far:* Step 2 evaluations take about 0.25 A100-hours each on Galvani, below the 0.28 assumed.

## Deviation v2, November 27 afternoon (after round 9; approved by the owner the same day)

*Defect found in the frozen Thresholdout query.* It compared the candidate's advantage over the library control on
development and hidden cases and flagged shrinkage beyond T. The hidden pair (R3 c5, c8) leaves less room for gain
than c2/c4, so every deep candidate was flagged: r01, r06, r07 and r08 (development −0.33 to −0.42, hidden 0.10 to 0.15
below the control) were blocked, while r02/r03 (development +0.46/+0.37, hidden far worse than the blocked ones) became
incumbents. The rule therefore selected against exactly the generalising methods it was meant to protect.

*Change, from round 10:* the query is the candidate minus the reference (the incumbent, or the control while there is
none) in mean merit, on development (first runs against the reference's confirmed mean) and on hidden cases. Thresholdout
proper with a sign readout: if the two values agree within T + noise the bit comes from development (gain iff
negative); otherwise from the hidden value plus Laplace noise, spending budget. Same T, σ, budget and seed; agents see
"gain holds on hidden" / "gain does not hold on hidden". Rounds 1–9 are replayed in order under v2
(`orchestrate.py replay-v2`): signals and incumbents re-decided from the saved scores and re-runs, the original
decisions kept under `v1` in each record; modes, prompts and lines of rounds 1–9 stay as they were run. A v2 challenger
that had no re-run under v1 cannot become incumbent in the replay. The test set (fresh set 2) has not been touched, so
the final test stays clean; the change was made after seeing development and hidden scores, which the result reports.

*Owner decision on v2 (November 27, relayed):* keep v2 as applied (incumbent-relative query from round 10, rounds 1–9
replayed, the original decisions retained under `v1`).

## Deviation v3, November 27 evening (owner decision; committed before round 11 was proposed or scored)

The owner replaced the strict "no worse on either development case" rule with a tolerance equal to the measured
re-run noise. Rounds 1–10 are not re-decided.

- *Statistic, exactly:* the 95th percentile (numpy, linear interpolation) of |first run − re-run| of the best feasible
  merit at 15 minutes over the 20 (method, case) development pairs of Step 2: the five best HX1 candidates per arm
  on Round 3 c2 and c4, first runs from HX1 (Leonardo), re-runs from Step 2 (Galvani, optimizer seed 2027). Computed by
  `lab/hx2/calibrate.py v3` into `hx2-20261127/v3-tolerance.json` once all 20 pairs were in.
- *Value:* **τ = 0.1276** (n = 20; median 0.023; the sorted differences run 0.003 … 0.060, 0.100, 0.127, 0.144, so the
  value is set by the two largest pairs and is a lenient tolerance). The pairs mix clusters (Leonardo first runs,
  Galvani re-runs), so τ includes any cluster offset.
- *Rule from round 11:* a re-run-confirmed challenger becomes the incumbent if its confirmed mean is below the
  incumbent's, no development case is worse than the incumbent's confirmed per-case mean by more than τ, and the v2
  Thresholdout bit does not say the gain fails on hidden cases. The orchestrator refuses to run round 11 without this
  file (`orchestrate.py`, `V3_FROM = 11`).
- *Information only, not applied:* under τ, r07 (worse on c4 by 0.006) and r08 (by 0.029) would have passed the gate;
  r07 (confirmed −0.421) would have replaced r01 (−0.382) in round 7 and r08 (−0.423) would have replaced r07 in round
  8. The actual incumbent after round 10 is r10 (confirmed −0.464).
