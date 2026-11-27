# CT1 protocol: is the commit rule too early? (pre-registered November 27, 2026)

Written and committed before any scored CT1 run. Owner approval, verbatim: "Yes launch"; then, before the screen,
"Also shift then more runs to Galvani" (see *Deviation before the screen*). The screen runs on ML Cloud Galvani
(`gehler`, `a100-galvani`, QOS normal), at most 210 A100-hours including the ctl rerun and both smokes. Exploration;
Codabench is not touched.

## Question

Our submitted method ([report](../../technical_report/submission-20261104/report.tex), "Committed refinement") and its
research version S2fTX run 16 Adam chains in two demes of eight. From 33 % of the budget (checks at 0.33, 0.38, 0.43,
0.48, 0.53, 0.58), as soon as any chain is feasible with negative loss, the rest of the budget goes to the best distinct
locked lineages with fresh optimizer state (two in the submission, four in S2fTX as run in H2H). In practice the run
commits at 0.33: all ten H2H ctl runs on Round 4 did. "Below zero" is a weak bar when the leaders sit near −0.9
(asuka −0.87 at 15 min). An earlier paired test of commit at 0.42 against 0.33 (+0.010, n = 21) only extended the same
chains. CT1 asks whether committing later, only to a clearly deeper or clearly leading lineage, or only after a broad
racing phase, ends deeper at the official horizon than committing at 0.33.

## Arms (four hours, the ten official Round 4 topologies with their official optimizer seeds)

All arms are S2fTX with H2H ctl's flags (`--k-steps 32 --commit-rows 4 --eval-equivalent --budget 14400 --library
assets/lib-v4.json`), the same topology and optimizer seed per case, and change only the commit decision, never what
is committed (S2fTX's commit rows: up to four distinct locked lineages). Code `lab/ct1/` (`algo.py`, `policy.py`,
`global_phase.py`, `runner.py`) around the frozen `fused2` modules, which are hash-equal to the Leonardo and Galvani copies
(`s2ftx.py` 2de01ef6, `s2ft_base.py` def2719d, `fused_runner.py` a712e53e, `lib-v4.json` f0c9d97c).

| arm | rule at each check |
|---|---|
| ctl | S2fTX: commit if any chain is locked (rerun on Galvani as CT1 with policy ctl, bit-identical to S2fTX) |
| thr03 | commit once the best locked lineage is below −0.3 |
| thr05 | commit once the best locked lineage is below −0.5 |
| rel | commit once the best locked lineage leads the third-best distinct locked lineage by at least 0.08 (a missing third lineage counts at 0) |
| never | no commit; the 16-chain population with selections and kicks runs to the end |
| global | 0 to 0.40 of the budget: the HX1 winner's racing, then S2fTX chains from its 16 best distinct points, checks at 0.40, 0.43, 0.48, 0.53, 0.58 with the −0.3 threshold |

- *Fallback:* thr03, thr05, rel and global commit at the last check (0.58) under the current rule if their own rule has
  not fired; a run with nothing locked by then never commits, as in S2fTX.
- *Margin 0.08,* fixed from data before launch: the median lead (first minus third distinct locked lineage) at the 0.33
  check over the 20 four-hour S2fTX lib-v4 runs of `data/init1-20261030/e4-controls`, all on non-Round-4 topologies
  (quartiles 0.053 and 0.126). `lab/ct1/plan.py` computes it.
- *global:* the frozen module `data/hx1-20261126/cands/heldout/steered-r14.py` (sha256 1abced0f…, checked at load)
  runs its own `search(ctx)` with HX1's Context (`lab/hx1/context.py`, unchanged) until 0.40 × 14,400 s: 10-frequency
  racing over the lib-v4 library outside the target's C4 orbit plus 256 fresh resonant uniform starts (PF1's resonly
  rule, seed per topology), then full-fidelity Adam on its 64 survivors. Its full-fidelity rows go through the run's
  own Objective, so the arm is scored exactly like the others; the 10-point grid is HX1's unscored second engine,
  compiled inside the clock. At 0.40 the 16 best distinct points (RMS u-distance ≥ 0.05) of the 64 survivors become
  the chains; deme B kicks scheduled before 0.40 are dropped. By construction this arm records no full-fidelity merit
  before about 48 minutes; its 15- and 30-minute values are missing, not zero.

## Decision-equivalent cases are not rerun

An arm runs S2fTX's code path unchanged until its first commit check. Where the matched Galvani ctl run's own log at
0.33 shows that the arm's rule would also fire there, the arm commits the same rows at the same point of the same
trajectory, so its outcome on that case is ctl's outcome. Those (arm, case) pairs take ctl's curve and contribute a
difference of exactly zero; every other pair is run. The rule is `plan.same_at_033`, applied on the cluster by the lane
chain (`galvani/next.sh` → `equiv.py`) once the ctl run of that case exists; a missing or failed ctl run means the arm
runs. Applied to the Leonardo H2H ctl logs, the same rule gives this preview (the Galvani ctl runs decide):

| arm | runs | same as ctl at 0.33 |
|---|---|---|
| thr03 | c1, c8, c9 | 7 cases (ctl best at 0.33 below −0.3) |
| thr05 | all but c4 | c4 (−0.60) |
| rel | c1, c6, c9 | 7 cases |
| never, global | all ten | none |

With a similar Galvani ctl on the nine Galvani cases (c2 excluded, see below) that is 9 ctl + about 32 arm runs, roughly 180 A100-hours at 4.35 h per Galvani run. The estimand is the effect of the rule on ctl's realised runs.
A rerun case also carries run-to-run noise from the first 79 minutes (Q5 replicates of four ctl cases differed by up
to 0.23 at four hours), which widens the intervals but does not bias them. A rerun arm may still commit at 0.33 if its
own trajectory crosses the rule there; that is the arm's behaviour and is reported per run.

## Check before launch (smoke, not scored)

- Leonardo debug job 65337375: one run of each of global (1080 s budget, so the 10-point grid path runs), thr03, never and rel (600 s).
- Determinism (Leonardo 65337376): `det_check.py` runs S2fTX and CT1 with policy ctl on det_run.py's evaluation-budget setup (6000
  evaluations) and requires identical logged losses and phase logs; it also runs thr (unreachable threshold, so the
  0.58 fallback fires) and never.
- `lab/tests/test_ct1.py`: policies, lead, `commit_rows` equality, archive, racing adapters, plan rules.

## Launch and limits

- *Galvani lane chain* (`lab/ct1/galvani/`): one run per one-A100 job (8 CPUs, 64 GB, 4:40 limit), each submitted
  through `submit.sh` (the HX1 follow-up controller pattern under `docs/operations/mlcloud.md`: lock, nonce
  reservation, no-clobber ledger, hash-checked script bytes on stdin, held submit, `scontrol` verification, release of
  that job only). Twelve lanes are started from the login node; each finished job launches its lane's next queued run
  (`next.sh`), so at most 12 CT1 jobs are on Galvani at any time and the chain survives the operator's SSH session.
- *Queue order* (`galvani-tasks.txt`): ctl c1–c10, global c1–c10, never c1–c10, then thr03, rel, thr05 (each c1–c10,
  `cond`), so arms finish as whole topology sets and the ctl runs exist before any conditional arm is decided.
- *Cap:* at most 46 launched screen runs (`queue/screen/max`), which keeps the total under 210 A100-hours with the
  smokes. If the cap stops the queue, the arm it cuts is reported as incomplete. A `STOP` file halts the chain.
- A run that fails or is cut off is reported missing, not rerun into this readout.
- Never touched: Leonardo HV1 65300645–65300650, all `r11e*` jobs, `fusion-fulltargets045`, other delegates'
  HX1/HX2 jobs on either cluster.

## Deviation before the screen (November 27, 09:10 CET)

Owner, verbatim: "Also shift then more runs to Galvani", relayed with: the Leonardo normal queue barely moves (HV1 waited
about 36 hours); run the screen on Galvani; all arms and the ctl control on Galvani A100s on the same ten seeds so every
pair is matched hardware; the Leonardo ctl curves become a labelled reference; cap 210 A100-hours; at most 12 CT1 jobs
on Galvani at once. Consequences: ctl is rerun on Galvani (as CT1 policy ctl), decision-equivalence is judged on the
Galvani ctl runs instead of H2H's logs, and the readout compares every arm with Galvani ctl and lists Leonardo H2H ctl
as `h2h-ctl`. Arms, margin, thresholds, switch point, budget and readout measures are unchanged. The Leonardo smoke
(65337375, 65337376) had already been submitted and is kept as the code-path check; no Leonardo screen job was
submitted. A second smoke on Galvani (queue `smoke`: global at 1080 s, chained to never at 600 s) checks the
environment and the lane chain before the screen queue starts.

## Smoke results and second deviation (November 27, 12:30 CET, before the screen)

- *Leonardo 65337375* (debug, 4 A100, COMPLETED 0:32): all four arms ran to `success`. global's racing ran the
  10-point grid (130,624 low-fidelity and 29,888 logged rows), handed 16 distinct points over and committed at its 0.40
  check; thr03 and rel did not fire and fell back at 0.58; never ran to the end without a commit.
- *Determinism:* on Leonardo's GPU two S2fTX runs on the same evaluation budget already differ (65346911: the deme-A
  kick at step 52 picks different chains), so the GPU check cannot separate code from platform. On CPU (65346912),
  CT1 with policy ctl and S2fTX log identical losses and phase logs (`ctl_equal: true`). The first combined GPU checks
  (65337376 timeout, 65339304 unequal) are explained by the GPU result.
- *Galvani smoke* (lane chain 3171660 → 3171855): the chain launched its second run from inside the first job, as
  designed. Galvani spends up to about 21 minutes outside the budget (engine build and compile), so the job's kill
  timer was raised from budget + 20 to budget + 45 minutes and the lane limit to 5:00; a SIGABRT with Python's fault
  handler now precedes the kill.
- *R4 c2 does not start on Galvani:* with 8 CPUs (3171855, 3172473) and with 16 CPUs (3172674) the process prints
  nothing after the seed lines and the fault handler shows no Python frame, i.e. it hangs in native code before the
  warmup, as R4 c2 did on Leonardo with 2 CPUs in Q4. **The Galvani screen therefore runs nine cases (all but c2)**,
  every arm and ctl on the same nine; c2 is reported as not run. Queue: 54 lines (6 arms × 9 cases), cap 46 launches.
- Spent before the screen: about 3.8 A100-hours on Leonardo and 2.5 on Galvani.

## Third deviation, during the screen (November 28, 00:20 CET)

Galvani was unreachable from the operator's machine from about 15:10 to 23:55 on November 27 (login1 down; the alias
now points to login2); the lane chain kept running on the cluster. On reconnecting:
- *R4 c3, c5, c7 and c10 never start on Galvani,* like c2: in every arm (ctl, global, never, thr03) the process prints
  nothing after the seed lines, uses about 14 CPU-minutes in two hours (healthy runs use about 55) and is killed by
  the job timer at 4:45 with an empty Python stack. On Leonardo all ten cases ran (H2H, the smoke).
- *ctl-r4-c4 and global-r4-c4 were cut off* at 0.75 and 0.80 of the budget by the same timer (start-up on their nodes
  took over an hour); never-r4-c4 finished. Under the protocol they are missing, not rerun, so c4 has no matched ctl.
- *Action, at 00:20 CET:* the queue lines not yet launched for c3, c4, c5, c7 and c10 were removed under the queue
  lock (`tasks.orig.txt` kept) so no further run is started that cannot finish or cannot be paired, and the launch cap
  went from 46 to 44 to stay inside 210 A100-hours (135.5 Galvani A100-hours booked by then, running jobs included).
  Five jobs already running on those cases (thr03 c3, c5, c7, c10 and never c10) are expected to be killed at 4:45;
  they were not cancelled, because cancelling released jobs needs explicit approval.
- Paired comparisons with ctl are therefore possible on at most four cases (c1, c6, c8, c9). The readout is unchanged
  and reports whatever pairs exist; an interim readout was run at 00:20 on 11 finished runs.

## Readout (`lab/ct1/readout.py`, committed with this protocol)

- At 15, 30, 60, 120 and 240 minutes on the run's objective clock: mean best feasible loss per arm; paired differences
  arm − ctl and arm − seament/asuka/wzyfromhust with bootstrap 95 % CI over cases and the number of cases where the arm
  is deeper. The leaders' values are the official Round 4 checkpoints (H100, conservative upper bounds; the official
  H100 counted about 10 % more evaluations than our A100s).
- Per run: commit progress and minute, best and lead at commit, rule or fallback; distinct locked lineages seen before
  commit (`LineageArchive`, sampled every 200 steps and at each check; a lower bound, not available for imputed
  cases); for global, the racing best, the number of distinct points and locked lineages handed over.
- Cost: Slurm elapsed × GPUs per job.
- Hardware per run: `<run>.probe.txt` (node, GPU name/UUID/driver, source hashes) next to each result.

## How we will read it

Effect sizes with intervals, no pass/fail cut. Primary: arm − ctl at 240 minutes.
- *A threshold or margin arm deeper than ctl:* committing at 0.33 to a lineage that is merely below zero gives up depth;
  the size says how much a later, stricter commit buys at the official horizon.
- *never level with or deeper than ctl:* the committed refinement is not where the four-hour depth comes from.
- *global deeper than ctl:* broad racing before the commit finds better basins than S2fTX's audition and pre-commit
  phase; with the HX1 4-hour confirmation (steered-r14 alone), it separates racing from committed refinement.
- *Every arm within noise of ctl:* the commit rule is not the bottleneck, and the 0.38 gap to seament lies elsewhere.

**Limits.** One run per (arm, case), ten cases, so per-case noise of about 0.05–0.2; imputed cases add exact zeros,
which narrows intervals for thr03 and rel to the three rerun cases' contribution. A100 against H100 references. The
margin and the 0.40 switch were each fixed once, not tuned.
