# GS1 addendum: GS1-G, the decisive arms as a self-contained Galvani block (November 28, 2026, evening)

Committed before any GS1-G four-hour run is scored. Owner-approved move (November 28 evening, relayed): after about
ten hours on Leonardo only two of sixteen GS1 node jobs had run (65409221: global25/global60 on c10; 65415649: anneal40
on c9/c10); fourteen were still pending on priority. Galvani had free A100s. Later the same evening the owner lifted
the ~20-job Galvani ceiling to our 36-job QOS cap ("lets use galvani and fill it again"). Parent protocol:
[GS1](2026-11-28-gs1-protocol.md) and its anneal40 addendum (f17f7507). Exploration only; Codabench is not touched.

## Question (unchanged from GS1, narrowed)

On one cluster and all ten Round 4 cases at four hours: how large are global40 − ctl, anneal40 − global40,
anneal40 − ctl and rep2-long-4h − ctl, at 15/30/60/120/240 minutes?

## Arms (Galvani `gehler`, `a100-galvani`, QOS normal; one A100, 8 CPUs, 64 GB per run; 40 runs)

| arm | kind | what runs (identical lines to the Leonardo plan) |
|---|---|---|
| ctl | ctl | `fused2/fused_runner.py` with H2H ctl's flags (`--k-steps 32 --commit-rows 4 --eval-equivalent --library assets/lib-v4.json --budget 14400`): S2fTX, the H2H ctl definition. New runs: Galvani has no H2H ctl. |
| global40 | ct1 | CT1 runner, `--policy global --global-frac 0.40 --threshold -0.3 --steered frozen/steered-r14.py` |
| anneal40 | ann | `lab/gs1/runner_anneal.py`, same policy, `--steered gs1/anneal.py` (σ0 0.05, f17f7507) |
| rep2-long-4h | hx1 | `lab/hx1/evaluator.py` on `cands/rep2-long.py` (c4e591e3…), 14,400 s |

- *Same seeds:* the ten R4 topology and official optimizer seeds of `r4cases.txt`; the global40, anneal40 and
  rep2-long-4h task lines are byte-identical to `plan/leo-4h.txt` / `plan/leo-ann.txt` (checked by diff); the ctl
  line is `gs1.sbatch`'s `ctl` kind at 14,400 s. Task file: `plan/galvani-g-tasks.txt` (case-major).
- *Same executed source:* the tree was copied from Leonardo `$L/src` (ct1, ct1/frozen, gs1, hx1, all fused2 `*.py`,
  lib-v4, differometor-fast `src`) to `sb/gs1g`; `galvani.py check` hashes every file on both clusters: 61 files and
  the differometor-fast tree, 0 differences (`galvani-g-source-identity.json`). These equal this checkout's
  `lab/ct1`, `lab/gs1`, `lab/hx1` and `fused2` files.
- *Dropped from this block:* global25, global60, global40-c58. Deferred; rerun only if the main result calls for it.

## Galvani environment: why a new venv (decision made before launch)

S2fTX's warmup hung on Galvani on R4 c2, c3, c5, c7 and c10 (CT1, HX1 follow-up): the stack stops in
`jax.block_until_ready` at `s2ftx.py:193`, the fused-kernel warmup, while HX1-evaluator runs on the same topologies
finish. `pip freeze` of the Galvani venv used so far (exp123) and of Leonardo's venv differ only in the CUDA stack
(Galvani: `jax-cuda13-plugin` 0.9.0.1 with CUDA 13 wheels; Leonardo: `jax-cuda12-plugin` 0.9.0.1 with CUDA 12 wheels;
jax/jaxlib 0.9.0.1 and everything else equal). GS1-G therefore runs every arm in a new Galvani venv built from
Leonardo's exact freeze (`lab/gs1/galvani/requirements-leo.txt`, `venv.sbatch`, job 3176082). All four arms use it,
so the block stays self-contained. The CT1-lane Galvani runs (old venv) are only compared descriptively.

*Smoke (not scored; `raw/galvani-g-smoke/`, `galvani-g-jobs.json`).* Two infrastructure misses first: rounds a
(3176083–3176087, 3176090) and b (3176131–3176136) stopped within seconds on missing data files
(`fused2/assets/endpoint_library.json`, then `differometor_fast/data/gravitune_grids.json`; only `*.py` had been
copied). Smokes 3176088/3176089 (round a) were cancelled before they could run. The whole `fused2` and
differometor-fast `src` trees are now copied and hashed (tree hashes equal on both clusters). Round c:
- ctl at 300 s with the new venv: c3 (3176138), c2 (3176140) and c10 (3176141) all warm up in 263–268 s and finish
  `success` (−0.35, −0.28, −0.54). All three cases had hung on Galvani before.
- ctl c3 at 300 s with the old CUDA 13 venv (3176139): nothing after the seed lines after 26 minutes, i.e. the hang
  reproduces on a different node in the same hour. **The CUDA 13 plugin is the cause; the CUDA 12 venv removes it.**
- global40 c3 at 1,080 s (3176142): warmup 270 s, racing, commit at 0.401 (−0.43), fused refinement running.
- anneal40 c5 at 1,080 s (3176143): warmup 259 s, annealing rungs, full-fidelity stage at 270 s.
- rep2-long c7 at 600 s (3176144): `ok`, −0.61.

## Control plane

`lab/gs1/galvani/` (`job.sbatch`, `submit.sh`, `next.sh`; copies of CT1's Galvani chain with GS1's kinds):
held submit with nonce, no-clobber ledger, scontrol verification, release of that job only; each finished job
launches the next queued line, so the chain survives SSH loss. Kill timer: S2fTX/CT1/anneal budget + 45 min (ABRT
first, CT1-Galvani's value), hx1 budget + 840 s (HX1's); wall limit 5:00. Lanes: 30 at start (with CT1's two
running jobs 32 of our 36-slot cap, room left for HX4); the remaining ten launch as lanes finish. A100-hours from
Slurm elapsed × 1 GPU, booked in `gpu_ledger_galvani_g.json`. Never touched: CT1-lane jobs 3176035/3176036, HX4
`l2d-hx4`, HX3 `l2d-hx3c`, HV1, `r11e*`, `fusion-fulltargets045`, other users.

## Readout (`lab/gs1/readout_galvani.py`, committed with this addendum)

- Primary, paired per case over the ten R4 cases, bootstrap 95 % CI (4,000 resamples, seed 20261128), wins/n:
  global40 − ctl, anneal40 − global40, anneal40 − ctl, rep2-long-4h − ctl, at 15/30/60/120/240 min.
- Secondary: rep2-long-4h − global40, anneal40 − rep2-long-4h, every arm − seament/asuka/wzyfromhust (official H100
  checkpoints, cross-hardware).
- Never pooled with Leonardo. Separately and descriptively: GS1-G ctl/global40 next to CT1's Galvani ctl/global and
  the CT1-lane g40rep/g40c58 (c1, c6, c8, c9; old venv), next to H2H ctl and any Leonardo global40; and the Leonardo
  GS1 partials (global25/global60 c10, anneal40 c9/c10) against H2H ctl.
- No pass/fail cut; ≈0.1 per case is the same-method noise floor. A run lost to infrastructure may be resubmitted
  once before the readout and is labelled; nothing is rerun because of its score. Clock caveat as in GS1 (rep2-long's
  clock includes engine build and compile).

## Leonardo

Once the Galvani smoke is good and the first lanes run, the fourteen pending Leonardo GS1 jobs (65409202,
65409204–65409209, 65409212, 65409214, 65409217, 65409219, 65409220, 65415636, 65415643) are cancelled by exact ID
after checking each is PENDING, named `l2d-gs1`, ours (owner instruction). Finished: 65409221 and 65415649, pulled to
`raw/leo-4h-b12/` and `raw/leo-ann-b2/`.

## Launch record

- *Smoke:* rounds a–c as above (Galvani 3176082 venv; 3176083–3176090, 3176131–3176144). The CUDA 13 control
  3176139 is left to its kill timer, which dumps its stack.
- *Main (after 050495cc):* 30 lanes started 20:32 UTC from `plan/galvani-g-tasks.txt`: c1…c7 all arms, c8 ctl and
  global40 = jobs 3176170–3176199 (`raw/galvani-g-gs1g/queue/launched.txt`). The other ten lines launch from
  finishing lanes. At launch HX4 had also queued 20 Galvani jobs, so our total was above the 36-job QOS cap. Slurm
  holds the excess pending; nothing was cancelled. Galvani is slow (cooling, ~380 pending jobs): the first six GS1-G
  runs started about 1 h 50 min after submission.
- *Leonardo cancellation (21:25 UTC):* with the smoke good and six GS1-G runs RUNNING (c1 all arms, c2 ctl and
  global40), the fourteen pending Leonardo GS1 jobs 65409202, 65409204–65409209, 65409212, 65409214, 65409217,
  65409219, 65409220, 65415636 and 65415643 were each re-checked (`l2d-gs1`, user sboehler, PENDING, account
  aifac_p02_1675) and cancelled by exact ID; sacct shows CANCELLED, elapsed 0 (`leonardo-cancel-precheck.txt`,
  `leonardo-cancel.txt`). No other job was touched.
