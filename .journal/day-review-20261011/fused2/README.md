# fused2: S2fTX research knobs + polish runner (Oct 18, post-competition)

Copy of `fused/` (S2fTX, archived at `.journal/day-review-20261011/fused/`) with stacking knobs and a
warm-start polish runner. Research tools on the fast exact simulator; not submissions. Every logged
value is a fresh exact-simulator evaluation of the logged z (`Objective.log_evaluation`).

Files: `s2ftx.py` (knobs), `chart.py` (S2fTC chart, numpy + jnp), `fused_kernel.py` (chart + per-row
Adam clocks), `fused_runner.py`, `polish.py`, `polish_runner.py`, `det_run.py` (deterministic
evaluation-budget run for tests), tests `test_s2ftx.py`, `test_fused2.py`, `test_polish.py`.

## fused_runner.py (S2fTX): new flags; all defaults = S2fTX bit for bit

| flag | default | meaning |
|---|---|---|
| `--commit-start P` | none (0.33, 0.38, ..., 0.58) | first commit check at P, then S2fT's checks > P + 0.025 (0.42 gives 0.42/0.48/0.53/0.58 = S2fTL) |
| `--chart` | off | S2fTC mirror-tuning chart: transplants, screen, audition, main loop, selection clones, kicks, rescues, fused kernel |
| `--chart-index s2ftc\|mirrors` | s2ftc | `s2ftc` = S2fTC's set; `mirrors` drops the BHBS tuning (not periodic, see below) |
| `--lr-final X` | none (LR*0.1 = 0.02) | main schedule LR 0.2 -> X, linear in progress (pre- and post-commit) |
| `--tail-lr-end X` | none (0.002) | annealing clone's LR at progress 1 |
| `--k-steps`, `--commit-rows` | 32, 4 | as before |

result.json gains `commit_start, chart, chart_index, lr_final, tail_lr_end, commit_checks`.

## polish_runner.py

Input: JSONL rows `{topology_seed, best, best_bounded}` (best_bounded in `objective.optimization_pairs`
order; other topologies are ignored). The runner imports every design, re-evaluates all of them (unlogged),
takes the best M distinct ones (RMS u-distance >= `--min-u`) as lineages, logs them fresh after
`start_logging` (`start_best`), then runs fused Adam at LR `--lr-start -> --lr-end` with C child slots:
`noise` (z + sigma N), `reopen` (1-2 component blocks z / 3, the S2fH hop) and `clone` (exact copy, LR
annealed to `--clone-lr-end` over the episode). A child replaces its parent lineage, including its moments
and Adam clock, once it beats the parent by `--adopt-margin`. It is respawned from the current best lineage
on adoption or after `--child-steps`.

| flag | default | | flag | default |
|---|---|---|---|---|
| `--max-starts` | 8 (1..8) | | `--children` | 4 |
| `--lr-start` / `--lr-end` | 0.02 / 0.0005 | | `--child-steps` | 256 |
| `--lr-shape` | geom (or linear) | | `--child-kinds` | noise,reopen,clone |
| `--chart` / `--chart-index` | off / mirrors | | `--noise` / `--reopen` | 0.05 / 3.0 |
| `--k-steps` | 32 | | `--child-lr-mult` | 1.0 |
| `--clone-lr-end` | lr_end / 10 | | `--adopt-margin` / `--min-u` | 0.0 / 0.05 |
| `--optimizer-seed` | 0 | | `--max-evals`, `--self-check`, `--engine`, `--kind` | as fused_runner |

result.json has the fused_runner schema (`optimizer: polish`, stats under `s2ftx` plus spawned/adopted per
kind), plus `start_best` and `polish` (config, designs path/sha256, start merits).

## Cluster commands

```bash
DFF=<differometor-fast>   # branch round3-speed
F2=<fused2>
export PYTHONPATH=$DFF/src:$F2

# S2fTX defaults (reproduce the current runs)
python $F2/fused_runner.py --topology-seed $S --optimizer-seed $O --budget 14400 --out $RUNS/s2ftx-$S-$O
# stacked screen winners: early commit + tuning chart
python $F2/fused_runner.py --topology-seed $S --optimizer-seed $O --budget 14400 --out $RUNS/s2ftx-lc-$S-$O \
    --commit-start 0.42 --chart
# the same with the mirrors-only chart, and with lower LR ends
python $F2/fused_runner.py ... --commit-start 0.42 --chart --chart-index mirrors
python $F2/fused_runner.py ... --commit-start 0.42 --chart --lr-final 0.01 --tail-lr-end 0.001

# polish: designs from earlier result.json files (any topologies; the runner filters)
jq -c '{topology_seed, best, best_bounded}' $RUNS/*/result.json > $RUNS/designs.jsonl
python $F2/polish_runner.py --topology-seed $S --designs $RUNS/designs.jsonl --budget 14400 \
    --out $RUNS/polish-$S [--chart] [--lr-start 0.02 --lr-end 0.0005]

# CPU tests (approx. 35 min total; the bitwise test runs two 6000-evaluation S2fTX runs)
cd $F2 && PYTHONPATH=$DFF/src:. python -m pytest -q test_fused2.py test_polish.py test_s2ftx.py -s
```

## Findings while building this

* S2fTC's chart index contains `boundaryNNbhbs|tuning` (balanced-homodyne BS, present on 4 of 8 checked
  topologies). It is not 180-deg periodic: on the 1491006541 CPU endpoint, +180 deg changes the loss by
  +0.114 and +360 by +0.015, while all mirrors stay within 7e-8. Wrapping it moves the design. `--chart`
  keeps S2fTC's set so it reproduces the S2fTC screen; `--chart-index mirrors` is the corrected chart.
* S2fT's `bounded_to_z` clips u to [1e-12, 1-1e-12]. Deep designs sit closer to the box: 28 parameters on
  that endpoint, and the clip alone moves its loss from -0.374153 to -0.372933. Polish imports with an
  unclipped logit plus Newton steps (max |x(z)-x| 4.5e-13 vs 7.2e-10) and reproduces the recorded loss to
  2e-11 without the chart, or 1.5e-7 with the mirrors chart from the 360-deg mirror shifts.

## Donor chain (Oct 18 10:45; rules in fable-log)

`build_library.py` (base library + deep designs from JSONL/result.json, best 4 per topology, exact C4 turns via `symmetry.py`,
a copy of lab/structgen/symmetry.py), `fused_runner.py --library PATH` (result.json gains `library` path/sha/entries),
`factory_pick.py` (48 non-R3 factory topologies -> `factory_topos.txt`), `rotcheck.py` (turned donors keep their loss),
`donor_chain.sh` (Galvani submission: A1, E1, factory 1 -> v3 -> E3 + factory 2 -> v4 -> E4), `donor_read.py` (evening read,
run in the cluster root). Library files live only on the clusters and in the scratchpad (`assets/lib-v2.json`, sha 7c0ccfcd65918d97).

## Zero-shot (no-donor) arms (Oct 23)

`zero_shot.py` (ZeroShot = S2fTX + hooks), `zs_samplers.py` (physics / structure-prior starts),
`zs_audition.py` (wide audition, MLSL dedup), `zs_deflate.py` (basin deflation), `zs_cli.py` (flags,
`--dump-top`), `homotopy_runner.py` (Z2). With every new flag at its default fused_runner builds plain
S2fTX and writes no new result.json keys (`lab/tests/test_zero_shot.py` checks a bitwise-equal history).
Protocol: `docs/research/2026-10-23-zero-shot-protocol.md`; pilot job lines: `zs_jobs.txt`.

| flag | default | meaning |
|---|---|---|
| `--start-sampler uniform\|physics\|structure` | uniform | screen-start sampler (Z3 physics marginals, Z1 structure prior) |
| `--screen-scale S` / `--natives N` | 1 / 16 | screen S x 1024 rows, keep N diverse natives (unprotected in the audition) |
| `--screen-cap F` | 0.25 | budget fraction the wide screen may use (blocks of 1024) |
| `--dedup mlsl` | off | MLSL dedup before each rung and at admission (Z4) |
| `--deflate` (+ `--deflate-sigma/-height/-patience`) | off (0.03 / 1.0 / 0.03) | basin deflation and archive commit (Z5) |
| `--allow-own-topology` | off | keep library entries of the target's own C4 orbit (self libraries) |
| `--dump-top N` | 0 | write `top_designs.json`: best N distinct feasible logged designs |
