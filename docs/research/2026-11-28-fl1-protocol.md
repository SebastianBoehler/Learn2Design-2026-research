# FL1 protocol: does a multi-level frequency schedule make rep2-long go deeper at 30 minutes? (pre-registered November 28, 2026)

Written and committed before any scored FL1 run. Owner, November 28 (night): campaign FL1 approved, an adaptive
level-of-detail idea: evaluate everything coarsely first and raise the frequency count only for promising candidates,
in several levels. Exploration only; Codabench is not touched.

## Question and mechanism

rep2-long (`cands/followup/rep2-long.py`, sha256 c4e591e3…) runs two fidelity levels: 10 frequencies for every
transplant until its cuts (all rows → 192 → 64), then 10-frequency Adam steps on 64 rows with a full 50-frequency step
every 24th step. Only full steps are scored by the harness (`eval_z_lowfi` is never scored). In the DL1 lib-v5 runs
the probe and mid phases end by step count at about 270 s, so about 85 % of the 30 minutes is the final phase, which
descends on the 10-frequency gradient.

FL1 asks whether more levels, tied to the cuts, go deeper. Two things pull in opposite directions and the runs measure
the net: (a) a finer grid in the final phase follows the 50-frequency landscape more closely where designs are deep
and the 10-frequency grid may miss narrow features; (b) each grid compiles its own engine inside the budget on the
official clock (about 80–105 s cold per grid, HX3 check C and the DL1 logs), and a 25-frequency row costs 0.51 of a
full row against 0.20 at 10, so the final phase takes about 2.4× fewer steps.

## Fidelity check (before any scored run; descriptive)

HX3 check C (`hx3-checks-20261127/raw/ac-mps-lowfi`, R3 c2/c4/c5/c7, lib-v4 transplants, 0/50/150 full Adam steps)
already covers transplants and shallow descents: per snapshot, Spearman with the 50-frequency merit on feasible rows
is 0.966–0.998 at 5, 0.993–1.000 at 10 and 0.999–1.000 at 25 frequencies; the 5-frequency top-32 ordering is the
loosest (Spearman within the full top 32 down to 0.87). Those designs are shallow (best merit +0.06 or higher).
FL1 adds the deep region the final phase works in (`lab/fl1/fidelity.py`, one debug job, not a scored run): on four
R3 development topologies (650941223, 1363760596, 239637960, 1211049875; never Round 4), set E = up to 192 distinct
harness-best endpoints of HX1/HX3/HX4 runs (deepest −0.61 to −0.68), set P = the deepest endpoint and 63
perturbations of it (z + 0.1 N(0, 1), rep2-long's refresh move). Reported per set and grid: Spearman with the full
merit, top-8-in-16 recall, the full rank of the grid's argmin, median and 10 % quantile of the gradient cosine, mean
merit offset. The arms below are frozen and are run whatever the check shows; if the 25-frequency grid ranked deep
designs or pointed gradients worse than the 10-frequency grid does, I would report that to the owner before the
scored runs instead of running a final phase built on it.

## Arms (identical executed source apart from the schedule)

All: `--library assets/lib-v5.json`, lab/hx1 evaluator/context/sandbox (8c7c6aff / 69615e8e / d681be56), fused2
modules (s2ft_base def2719d, skeleton_moves 9f4f0ac6, kl_sweep f7740947), lib-v5 (db2999a6), train-v1 (016440bb),
Leonardo venv and `differometor-fast` tree (a646aaa4, as recorded by DL1), topology seeds of `fused2/r4cases.txt`
(the evaluator has no separate optimizer seed; the candidate rng is seeded from the topology seed), budget 1,800 s on
the harness clock with no compile cache (official clock), one A100 and 8 CPUs per run, four runs per node grouped
c1–c4, c5–c8, c9–c10 as REF. `lab/fl1/fl1.sbatch` is `lab/dl1/dl1.sbatch` with its own job name and output
directory; `lab/fl1/campaign.py check` compares the executed sources on Leonardo with REF's recorded hashes and
refuses to submit on any difference other than the candidate file.

| arm | candidate | schedule |
|---|---|---|
| REF | rep2-long (c4e591e3), **reused**: DL1 lib-v5 Leonardo runs 65421603, 65421608, 65421613 | 10 freq. until cut 2; final phase 10 freq. with a full step every 24th |
| L4 | `lab/fl1/cands/rep2-long-l4.py` | ladder tied to the cuts (below) |
| AD | `lab/fl1/cands/rep2-long-ad.py` | per-candidate promotion (below) |

*REF is reused* because it ran on the same cluster with the same files, library and seeds, and its executed-source
hashes are recorded per run; a rerun would be another draw of the same GPU-nondeterministic method.

**L4** is rep2-long with three changes: the probe on all rows uses 5 frequencies; after the cut to 192 rows, 10
frequencies, and the running low-fi best is reset at that switch so the cut to 64 ranks on the 10-frequency grid only;
after the cut to 64 (rep2-long's final phase) 25 frequencies with a full scored step every k-th step. *k = 10*: it
keeps the share of final-phase compute spent on scored full steps equal to rep2-long's, 1/(1 + 23 × 0.20) ≈ 0.18 =
1/(1 + (k − 1) × 0.51). A pure 50-frequency final phase was not chosen: it would cut final-phase steps 4.3× against
REF and test step count more than fidelity. Cuts, time guards (30 % / 38 %), learning rate, refresh every 100 s and
the all-full last 30 s are rep2-long's. Four levels: 5 → 10 → 25, with 50 as the scored check.

**AD** replaces the two global cuts by per-candidate promotion. Every distinct transplant starts at level 0 (5
frequencies); every row takes one Adam step per round on its own level's grid (level 1: 10, level 2: 25). Every R = 10
rounds is a re-ranking point: level-2 rows take that round's step at full fidelity (scored; the same check period as
L4) and are capped at the best 64 by full-fidelity best; in levels 0 and 1 the best 25 % (rounded up) by the running
best on the level's grid move up one level (running best reset, Adam state kept), the worst 50 % (rounded down) are
dropped, the rest stay. When levels 0 and 1 are empty, or at 38 % of the budget (then levels 0–1 are dropped), every
row takes one full step, the best 64 stay and the final phase is L4's. From about 1,600 transplants this drains in
about 80 rounds and sends about 180 rows through level 2 (fake-clock trace, `lab/tests/test_fl1_schedule.py`).

## Smoke (not scored)

One job, `boost_qos_dbg`: L4 and AD on R3 c2 (650941223, development case) at 600 s, to check that every grid
compiles, the logs show the level transitions and the result file is written.

## Readout (`lab/fl1/readout.py`; no pass/fail cut)

Best feasible loss on the harness clock at 600/900/1,200/1,800 s, paired per Round 4 case. Contrasts L4 − REF,
AD − REF and L4 − AD: mean with a bootstrap 95 % CI over cases (4,000 resamples, seed 20261128) and the number of cases
where the first arm is deeper (wins/10). Noise context, not a threshold: two runs of the same code differ by about
0.03 in the ten-case mean (HX4) and by about 0.1 per case (CT1, GS1, DL1). Descriptive: per-grid compile seconds,
time of the cut to 64 (or AD's final transition), number of full and low-fi row evaluations, final-phase steps, AD's
level counts at each re-ranking point, and GPU hours. A missing or killed run is reported, not replaced.

## Decision use

A clear gain for either arm → the schedule is a lever on rep2-long at 30 minutes; next would be a four-hour pair and
a fresh-set check. No gain or a loss → at 30 minutes the extra compiles and slower final steps cost at least as much
as the finer grid gives; the readout's compile and step counts show which side dominates. Either reading is about 30
minutes on Round 4 only and does not reject a four-hour effect, where the compile cost is a smaller share.

## Cost

Twenty scored runs in six jobs (about 13 A100-h), a two-GPU smoke (about 0.6 A100-h) and the fidelity job (about 1.7
A100-h), booked in `fused2/data/fl1-20261128/gpu_ledger.json` and `fused2/leonardo/submitted.txt`. Leonardo
`aifac_p02_1675` only, `boost_usr_prod`, QOS normal (debug QOS for smoke and fidelity), 40-minute walltime. No GPU cap
applies (owner, Nov 28). Galvani is not used: GS1-G holds most of the 36-job cap and REF exists on Leonardo.
