# DL1 protocol: do deeper donors make rep2-long go deeper? (pre-registered November 28, 2026)

Written and committed before any scored DL1 run. Owner, November 28: campaign DL1 approved ("test whether better donors
in the transplant library make rep2-long go deeper"). Exploration only; Codabench is not touched.

## Question

rep2-long (HX1 replicate 2, `cands/followup/rep2-long.py`, sha256 c4e591e3…) starts from `ctx.transplant_all()` over
the donor library. Its library is lib-v4 (built mid-October: 1,184 entries on 327 topologies, median loss −0.38, 78
entries below −0.6). rep2-long now ends at about −0.55 to −0.63 at 30 minutes, so most donors are shallower than the
endpoints the method already reaches. Since October our runs have produced many deeper endpoints on non-Round-4
topologies. DL1 asks one thing: if those endpoints join the library (lib-v5), does rep2-long end deeper on Round 4
at 30 minutes, with everything else fixed?

## Library lib-v5 (no new compute; `lab/dl1/harvest.py`)

lib-v5 = lib-v4's entries, unchanged and in the same order, followed by harvested endpoints. Built by the rule below
and saved as `fused2/data/assets/lib-v5.json` (lib-v4 is not modified), with a manifest
(`fused2/data/dl1-20261128/lib-v5-manifest.json`: every source path, counts, loss distribution, sha256).

1. *Sources.* Every run file present at build time under `fused2/data/{hx1-20261126, hx1r2-20261127, hx2-20261127,
   hx3-20261128, ct1-20261127, gs1-20261128}/raw/`: HX1 rounds, follow-up, fresh set 1 and the four-hour
   confirmation; HX1 replicate 2; HX2 step 2 (fresh set 2 stage) and final test (tx set); HX3 rounds (R3 development
   cases, still running; files present at build time only); CT1; GS1 (30-minute ctl30 and Galvani). Earlier
   November campaigns (PF1, KL1, PZ1, H2H, q5) are not harvested: H2H is Round 4 only, the others are short local
   or single-topology pilots.
2. *One design per run.* The harness-scored best feasible design of the run: evaluator JSONs (`hx1/hx2/hx3.eval.v1`,
   any status with a recorded `best` and `best_x`) give `best` and `best_x` in their `keys` order; S2fTX/CT1
   `ferranti-result.v1` with status success give `best` and `best_bounded` in that problem's `optimization_pairs`
   order. Runs killed before writing a result are skipped.
3. *Round 4 exclusion.* A run is dropped when its topology lies in the C4 orbit of any of the ten Round 4 topologies
   (`fused2/r4cases.txt`), so no Round 4 design, rotated or not, enters lib-v5. A test in
   `lab/tests/test_dl1_library.py` checks this on the saved file.
4. *Selection, as lib-v4 (`fused2/build_library.py`).* Loss at or below 0; per topology the deepest designs, at most
   four, whose losses differ by at least 0.01 (this is also the deduplication: many HX rounds re-ran the same
   development topologies); then the three exact quarter turns of each selected design (`fused2/symmetry.py`);
   `lock_prior` 0.1986 (lib-v4's no-lock-evidence prior); `source` keeps the raw path.

Fresh sets 1–3 (HX1 `fresh-cases.json`, HX2 step-2 cases, HX2 `test-cases.json`) feed lib-v5, so they are no longer
fresh for any method that uses lib-v5. Future holdouts need a fresh set 4.

## Arms (Leonardo `aifac_p02_1675` only, `boost_usr_prod`, QOS normal; the ten Round 4 topologies)

| arm | library | runs | source |
|---|---|---|---|
| v4 (control) | lib-v4 (f0c9d97c) | 10 | **reused**: HX1 follow-up Round 4 second look, `r4-leo-b5…b7`, jobs 65367841–65367843 (mean −0.561, as read by GS1) |
| v5 | lib-v5 | 10 | new |

Identical: candidate file (c4e591e3…), evaluator, context and sandbox (`lab/hx1/`, 8c7c6aff / 69615e8e / d681be56),
fused2 modules (s2ft_base def2719d, skeleton_moves 9f4f0ac6, kl_sweep f7740947), train-v1 (016440bb), Leonardo
venv and `differometor-fast` tree (unchanged on Leonardo since before the control ran), budget 1,800 s on the
harness clock, topology seeds (the evaluator has no separate optimizer seed; the candidate's rng is seeded from the
topology seed), one A100 and 8 CPUs per run, four runs per node grouped as the control (c1–c4, c5–c8, c9–c10).
Only `--library assets/lib-v5.json` changes. `lab/dl1/dl1.sbatch` is `lab/hx1/hx1.sbatch` with that one flag, its
own job name and output directory, and a probe file of source hashes; `campaign.py check` diffs the executed source
hashes against the control's recorded `code_sha256` before submission and refuses to submit on any difference other
than the library.

*Why the control is reused.* Same cluster, files and seeds; a rerun with lib-v4 would be another draw of the same
GPU-nondeterministic method, not a better control. Same-method run-to-run spread is about 0.1 per case (CT1, GS1),
so a single paired comparison over ten cases resolves mean shifts of roughly 0.05–0.07.

*Known confound, not corrected.* rep2-long probes all distinct transplants for a fixed share of its budget (30 % then
38 %). A larger library means more rows and fewer probe steps per row. The DL1 contrast is therefore "lib-v5 as
rep2-long uses it", not "deeper donors at fixed screen cost". The readout reports library size after orbit exclusion
and the probe-phase timing from each run's log.

Smoke (not scored): one v5 run on R3 c2 (topology 650941223, a development case) at 600 s in `boost_qos_dbg`, to check
that lib-v5 loads, the orbit exclusion runs and the job writes its result.

## Readout (`lab/dl1/readout.py`; no pass/fail cut)

Primary: best feasible loss at 1,800 s, v5 − v4, paired per Round 4 case; mean with bootstrap 95 % CI over cases
(4,000 resamples, seed 20261128) and the number of cases where v5 is deeper. Secondary, descriptive: the same at
300/600/900/1,200 s; per-case library size; whether each v5 run's final design is closest (in the sigmoid chart) to a
transplant from a lib-v5 addition or from lib-v4; GPU hours. A missing or killed run is reported, not replaced.

## Decision use

A clear gain (CI excluding zero, most cases deeper) → round 2: generate endpoints on fresh topologies (fresh set 4,
never Round 4) with rep2-long + lib-v5, build lib-v6 from them, and test a four-hour arm. No gain → donor depth is not
what limits rep2-long at 30 minutes; the next lever is elsewhere (descent schedule, screen breadth). Either reading is
about 30 minutes on Round 4 only and does not reject a four-hour effect.

## Cost

About 10 × 0.53 A100-h ≈ 5.3 A100-h plus a 0.5 A100-h smoke, booked in `fused2/data/dl1-20261128/gpu_ledger.json`
and `fused2/leonardo/submitted.txt`. No GPU cap applies (owner, Nov 28). No Galvani use unless Leonardo is unusable;
then a same-cluster lib-v4 arm would be added and this protocol amended before any Galvani run.

## Addendum, November 28, 2026 (afternoon; owner-approved, before any scored DL1 run): Galvani replicate

Leonardo's queue is congested and Galvani nearly idle, so a self-contained second DL1 pair runs on Galvani: rep2-long-30
with lib-v4 **and** with lib-v5 on all ten Round 4 cases (20 single-A100 jobs of about 35 min, about 13 A100-h).
Analysed on its own (lib-v5 − lib-v4 paired per case, same statistics as the primary) and reported next to the
Leonardo contrast as a second replicate. Clusters are never mixed within a contrast; the Leonardo plan is unchanged.

Launch path: the HX1 follow-up's Galvani sbatch chain (`lab/hx1/galvani/submit.sh`: lock, nonce, no-clobber ledger,
held submit, `scontrol` verification, release of the exact job), copied to `lab/dl1/galvani/` with its own root
`sb/dl1`, controller directory `.learn2design/slurm-controller/dl1`, job names `l2d-dl1-*` and one change to
`job.sbatch`: `--library $DL1_LIB`, set per job to `assets/lib-v4.json` or `assets/lib-v5.json`. Both arms run the
same job script, the same evaluator/context/sandbox (hashes as above), the same fused2 modules (own copy, hashed
against this checkout) and the HX1 Galvani venv and `differometor-fast` tree (fingerprint recorded; it differs from
Leonardo's, which is why the clusters are not pooled). Account `gehler`, partition `a100-galvani`, QOS normal,
8 CPUs and 64 GB per job, walltime 45 min, `umask 077`. Concurrency: at most 20 of our Galvani jobs queued or
running at once (cooling limit), counting other campaigns' jobs; GS1's 3175562–3175564 are not touched.
Arm order is interleaved per case (v4 then v5 for c1, then c2, …) so both arms see the same queue conditions.
One smoke (lib-v5, R3 c2, 600 s) precedes the 20 runs. A run that hangs or is killed is reported, not replaced.
