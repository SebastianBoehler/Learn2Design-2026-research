# HX1 follow-up protocol: 4-hour confirmation, 20 more rounds, a second replicate and a fresh held-out set (November 27, 2026)

Written before any follow-up score was seen. Extends the [HX1 protocol](2026-11-26-hx1-protocol.md) and builds on the
[HX1 result](2026-11-26-hx1-result.md). Owner approvals, verbatim: "yes launch the 4h confirmation, also run it maybe
for further round would be intesrestng how much it can push it" and "also run on mlcloud galvani some runs" (relayed
with the instruction to use Galvani for an independent second replicate of HX1).

## Budgets and clusters

- *Leonardo* (`aifac_p02_1675` only, `boost_usr_prod`): parts A and B and the Leonardo held-out stages, together at most
  120 A100-hours and 25 USD of model calls. A100-hours are Slurm elapsed time times the GPUs allocated (4 per full node;
  partial nodes request 2). B's development rounds stop before the round that could take them past 26 A100-hours
  (orchestrator cap on `gpu_ledger.json`, 34.15 h already booked by HX1, so the cap is 60.15).
- *Galvani* (`gehler`, `a100-galvani`, QOS `normal`, one A100 per evaluation, 8 CPUs, 64 GB): part C and the Galvani
  held-out stage, at most 60 A100-hours and 15 USD of model calls. Rounds stop before the round that could take them past
  29 A100-hours. Submission only through `lab/hx1/galvani/submit.sh` (lock, nonce in `--comment`, no-clobber ledger,
  held submit, `scontrol` verification, release of that job only), preflight per `docs/operations/mlcloud.md` done on
  November 27 (cluster `galvani`, association `gehler`/`normal,vs`, normal QOS 36 jobs per user, no jobs of ours).
- Model calls across A, B and C stay at most 40 USD (CLI-reported list cost; the calls run on the owner's plan).
- Never touched: Leonardo HV1 jobs 65300645–65300650 and all `r11e*` jobs; Galvani jobs of other users or campaigns
  (for example `fusion-fulltargets045`). If SSH authentication fails on either cluster, that part stops and is reported;
  no waiting loop beyond a few retries.
- *Engine identity:* `differometor-fast` source on Leonardo and Galvani hash-equal (sorted `src/**.py` digest d413370f);
  frozen `fused2` modules copied from this checkout (`s2ft_base.py` def2719d, `skeleton_moves.py` 9f4f0ac6, `kl_sweep.py`
  f7740947, `fused_runner.py` a712e53e, `lib-v4.json` f0c9d97c); Galvani uses its own copy under `sb/hx1r2/`.

## A. Four-hour confirmation (Leonardo)

- *Candidate:* `cands/heldout/steered-r14.py`, sha256 1abced0f…, unchanged, budget 14,400 s, on the ten Round 4
  topologies, one A100 each, evaluator unchanged (compile and engine setup inside the clock). Nodes of 4, 4 and 2 GPUs,
  normal QOS, 4:30 limit.
- *References, reused:* H2H ctl's existing four-hour curves on the same topologies (all ten reach 14,380–14,397 s, so ctl
  is not rerun) and the official checkpoints of seament, asuka and wzyfromhust (H100, conservative upper bounds).
- *Readout:* best feasible merit at 15, 30, 60, 120 and 240 minutes per case; paired differences with bootstrap 95 %
  intervals over cases and counts of cases where steered-r14 is deeper, against each reference
  (`lab/hx1/followup.py conf4h-readout`).
- *Expected by construction:* the module scales its schedule to the budget and spends about the first half on the
  10-frequency grid, so at a four-hour budget it records no full-fidelity merit before roughly two hours. The 15-, 30-
  and 60-minute values will then be missing and are reported as such; the 240-minute value is the primary comparison.
- *Reading:* the question is whether coarse-grid racing over locked transplants stays ahead of S2fTX at S2fTX's own
  horizon. Effect sizes with intervals, no pass/fail cutoff.

## B. Twenty more rounds per arm (Leonardo)

- Both arms continue for rounds 21–40 with everything else unchanged: same development cases (Round 3 c2 and c4), 15-
  minute budget and score, same worker (Sonnet 5.5 via `claude -p`), labeller (Opus 5.5) and families. The long arm
  resumes its session; the steered arm keeps the stagnation controller of rounds 15–20 (k = 2, explore round with the
  incumbent family banned, exploit after a successful explore). The prompt now says "round N of 40" instead of "of 20".
- *Logged per round and arm:* family, cumulative families covered, dominant family and share, best development score so
  far (`followup.py arms`).
- *Selection:* for each arm, the best development candidate of rounds 21–40 (ties to the earlier round), frozen by
  SHA-256 before any held-out job, and only if it beats that arm's rounds 1–20 best by more than 0.001. An arm without
  a new best has nothing new to test.
- *Primary test, fresh held-out set:* Round 4 has been looked at once, so new bests are tested on ten fresh UIFO size-3
  topologies drawn with the public generator (`UIFOProblem(size=3, topology_seed=s)`, the same way as the Round 3/4
  tasks), `lab/hx1/fresh_cases.py`: seeds from `np.random.default_rng(20261127)`, kept when the readout is one
  photodiode or one homodyne detector as in every Round 3/4 task, never a challenge seed or one of difo-public's four
  seeds, and never in the C4 orbit of a Round 3/4 topology. No candidate was skipped. Topology seeds: 1702297265,
  792750861, 687369548, 343844767, 1711113349, 1043072155, 1792589930, 690013196, 1617194957, 2013664405 (optimizer
  seeds for the control from a second stream, listed in `fresh-cases.json`). A search of this checkout and the
  differometor-fast repository found none of these numbers before this draw. The library loses each target's own
  C4 orbit inside the evaluator, as before.
- *Fresh-set comparison (30-minute budget, scored at 15 and 30 minutes):* each new best against steered-r14, long-r12 and
  ctl on the same cluster. ctl here is S2fTX + lib-v4 with H2H ctl's flags at a 1,800 s budget, i.e. its own 30-minute
  schedule (`hx1ctl.sbatch`, `fused_runner.py`), which is a stronger 30-minute control than reading a four-hour schedule at
  30 minutes; its clock starts at its first evaluation, ours includes compile. If neither arm has a new best, the
  Leonardo fresh stage does not run and the Galvani fresh table (below) carries steered-r14, long-r12 and ctl.
- *Second look:* new bests also run on Round 4 at 30 minutes, reported only as a labelled second look against the
  existing Round 4 runs (H2H ctl, steered-r14, long-r12, leaders).

## C. Second replicate of HX1 (Galvani)

- Both arms, rounds 1–20 from scratch, with fresh worker sessions and exactly the HX1 protocol: same task text, same
  development cases and 15-minute budget, the same family-assignment order for steered rounds 1–14 (shuffle seed
  20261126), the controller for rounds 15–20, same labeller. The task text shows the same control scores as replicate 1
  (`controls.json` copied; the controls are not rerun on Galvani). Data: `data/hx1r2-20261127/`.
- *What differs:* the cluster (Galvani A100 instead of Leonardo A100; 8 CPUs per evaluation on both) and the workers'
  sampling. The Leonardo/Galvani S2fTX comparison of November 1 found no cluster offset (−0.019, CI −0.076 to +0.028),
  but trajectories are not bit-reproducible, so replicate-2 scores are compared with replicate 1 only descriptively.
- *Readout:* best-by-round, families covered, dominant share per arm, as for replicate 1; then the best candidate of each
  replicate-2 arm (frozen by SHA-256) on the fresh held-out set at 30 minutes on Galvani, in one table with steered-r14,
  long-r12 and ctl run on Galvani on the same set. The three reference runs may start before the rounds finish.
- *Second look:* replicate-2 bests on Round 4 at 30 minutes on Leonardo (matched with the existing Leonardo Round 4
  runs) if the Leonardo cap allows after A and B; otherwise dropped and reported as not run.
- *Question:* does "the steered arm generalises, the long-context arm narrows" hold in a second replicate, and do the
  replicates' best methods differ on fresh topologies?

## Smoke (not scored)

One Galvani job with the HX1 library-halving control at a 240 s budget on Round 3 c2 checks the controller, the copied
modules, the GPU and the runtime probe before any replicate round.

## Limits

- Development scores still come from two cases; the extension and replicate select on the same noise as HX1.
- Fresh-set comparisons are one run per method and case. Different clusters are never pooled in one comparison.
- The leaders' checkpoints are H100 runs and conservative upper bounds; our clock includes engine construction.

## Deviations (dated)

- *November 27, morning: ctl batch on Galvani failed at start.* `fresh-gal-b1` (3171209–3171218) exited in 1 s
  because the Galvani copy lacked `assets/endpoint_library.json` (a hashed `fused_runner.py` source, 42d4af1f). Copied
  and resubmitted unchanged as `fresh-gal-b3` (3171517–3171526). No result was seen.
- *November 27, about 09:00: A moved to Galvani* (owner: "Also shift then more runs to Galvani"; the Leonardo normal
  queue held the three 4-h jobs 65335926/28/30, which were cancelled while pending and never started). A now runs on
  Galvani A100s, one per run: steered-r14 (unchanged, sha256 1abced0f…) **and** the H2H ctl configuration (S2fTX +
  lib-v4, H2H flags, 14,400 s budget, the official Round 4 optimizer seeds) on the same ten Round 4 seeds, so the
  primary pair is on matched hardware. Leonardo's existing H2H ctl curves and the leaders are reported only as labelled
  references. Readout unchanged otherwise (15/30/60/120/240 minutes, paired differences, bootstrap intervals, win
  counts). Galvani S2fTX runs get a kill margin of 1,800 s after the budget (was 900 s) and a 5:30 limit, because
  four-hour fused_runner runs took up to about 4:10 wall time on Leonardo.
- *Galvani cap raised to 140 A100-hours; at most 12 of this task's jobs on Galvani at once* (shared per-user cap).
  The submitter waits for free slots: development rounds may use all 12, A and held-out stages at most 8.
  If the cap binds, priority is A, then replicate 2's rounds and fresh-set stage, then B's fresh-set stage. B's fresh
  stage runs on Galvani (with steered-r14, long-r12 and ctl from the Galvani fresh table) if the cap allows; otherwise
  on Leonardo with its own references. The B round loop stays on Leonardo's debug QOS, which is moving.
- *November 27, 10:30: S2fTX hangs in warmup on Galvani for about half the topologies, with 8 or 16 CPUs.* Five of
  ten fresh ctl runs (fx-c1, c2, c6, c8, c10; `fresh-gal-b3`) never finished the fused-kernel warmup and were killed at
  45 min; rerun with 16 CPUs (`fresh-gal-b4`, 3171888–3171893), fx-c1 again showed no warmup after 25 min (watchdog),
  so the Q4 explanation (CPU-starved compile) does not hold on Galvani. HX1-evaluator runs (steered-r14, long-r12) are
  unaffected on the same topologies. The S2fTX job script now stops a run whose warmup has not finished after 25 min.
  Consequences: (i) A's Galvani ctl runs only on Round 4 topologies not known to hang there (c1, c6, c8, c9; INIT1 and
  R4 c2 on Nov 27 hung on the rest; the R4 c2 ctl job 3171873 predates the watchdog and runs to its limit). The primary
  A comparison is the matched Galvani pair on those cases; steered-r14 runs on all ten, and the Leonardo H2H ctl curves
  give a labelled cross-cluster comparison on all ten (Q5: no S2fTX cluster offset, −0.019, CI −0.076 to +0.028).
  (ii) The five fresh ctl runs that hung on Galvani run on Leonardo (`fresh-leo-b0/b1`, 65344159, 65344165, normal QOS);
  the fresh table reports the Galvani-matched ctl pairs and the cross-cluster pairs separately.
- *November 27, about 15:15: Galvani login unreachable* (TCP to galvani-login:2221 times out; the SSH master is gone).
  The replicate-2 orchestrator stopped while waiting for round 20 (jobs 3173720–3173724 were submitted and keep running
  under Slurm), and the A submitter stopped after 12 of 14 jobs (steered-r14 on R4 c9 and c10 and ctl on c9 not yet
  submitted). The login returned at about 15:45. Round 20 was rerun from its proposal step under the batch name
  `r20b`; the first attempt's candidates (`rounds/r20-attempt1/`) and results (`raw/r20-attempt1/`, jobs 3173720–
  3173724, all COMPLETED) are kept but not scored, because their proposal records were lost with the process. The
  A submitter resumed with the remaining jobs.
- *B's fresh stage moves to Leonardo, as one table.* Both arms set a new development best in rounds 21–40 (long r40
  −0.523 vs r12 −0.509; steered r25 −0.549 vs r14 −0.537; frozen as ext-long 96e59058…, ext-steered e63b71eb…). With
  Galvani down, the fresh-set comparison for B runs entirely on Leonardo (normal QOS): ext-long, ext-steered,
  steered-r14, long-r12 and ctl on all ten fresh topologies (ctl reuses `fresh-leo-b0/b1` for five and adds the other
  five). The Galvani fresh table (steered-r14, long-r12, ctl where it compiled) stays a separate, matched table. The
  Round 4 second look for ext-long and ext-steered also runs on Leonardo.
