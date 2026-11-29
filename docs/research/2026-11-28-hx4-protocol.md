# HX4 protocol: a paired, narrowed agent search over rep2-long's global stage (November 28, 2026)

Pre-registration, committed before any HX4 job is submitted. Code `lab/hx4/` (`frame.py`, `brief.py`, `score.py`,
`hx4_campaign.py`, `hx4_controller.py`, `orchestrate.py`, `holdout.py`, `fresh_cases4.py`, `hx4.sbatch`, `galvani/`); tests
`lab/tests/test_hx4.py`; raw data, plans and ledgers `.journal/day-review-20261011/fused2/data/hx4-20261128/`.

## Owner decisions (November 28)

- Campaign HX4 approved. Model calls capped at **30 USD**; no GPU cap, A100-hours logged.
- Leonardo account `aifac_p02_1675` only; Galvani `gehler` / `a100-galvani` through the sbatch controller chain, at most
  about 20 of our Galvani jobs queued or running across all campaigns (cooling limit). Each paired comparison stays on
  one cluster.
- At most 40 rounds; going beyond 40 needs the owner.

## Why HX4 differs from HX3

HX3 (four brief variants, 10 rounds, 8 R3 topologies, 600 s) rebuilt a rep2-long-level method by round 2-3 (best
−0.540 against rep2-long's −0.511) and then stayed flat within about ±0.03, the size of its noise. HX2 showed the
unpaired development score separates working from broken methods (Spearman +0.86) but does not rank the good ones
(+0.18), and good methods lose about 0.2 on new topologies. HX4 therefore (1) fixes everything except rep2-long's
global/explore stage, (2) scores every candidate paired against rep2-long on the same topologies and optimizer seeds,
(3) checks the current best on never-used topologies every 10 rounds with a pre-registered stop rule, and (4) runs
longer.

## Fixed base and what the agent may change

- **Base:** rep2-long (HX1 replicate 2, `hx1-20261126/cands/followup/rep2-long.py`, sha256 c4e591e3…) with
  `--library assets/lib-v5.json` (DL1, db2999a6…).
- **Frame (`lab/hx4/frame.py`):** the agent writes one function `explore(ctx, S)` plus helpers. The harness appends a
  frozen frame: rep2-long's setup, a commit-deadline guard, and rep2-long's lines 95–114 verbatim (one full-fidelity
  commit step, then 10-frequency Adam with one full step in 24 and the 100 s refresh of the 16 worst rows from the 16
  best, rep2-long's learning-rate schedule over the whole budget). explore returns rows (sigmoid chart), optional Adam
  moments and step count, and low-fi bests; more than 64 rows are cut to the 64 best by low-fi best, fewer are
  repeated. `BASE_EXPLORE` is rep2-long's own global stage in this form; a test shows the assembled base makes the
  same evaluation calls in the same order and reaches the same best as rep2-long on a deterministic fake context.
- **Commit deadline:** explore must return by 0.75 of the budget; afterwards every evaluation inside explore raises,
  the tail never runs and the run keeps only what it had found. The agent is told this.
- **Allowed levers (stated in the brief):** number and kind of starts/drops; the fidelity ladder (`eval_z_lowfi` with
  5, 10, 25 frequencies; full = 50), steps per level and switch times; evaporation/halving cuts; respawn or water-cycle
  rules; step, noise and temperature schedules inside the stage; the commit point. Agent code that defines `search`,
  `prepare` or the frame's names is rejected; the assembled module must pass HX1's sandbox check.

## Brief (`lab/hx4/brief.py`)

HX3's two briefs that worked, V1 (global-goal) and V3 (blocks), merged and narrowed; V4's neutral framing and V2's
physics section are not used. Sections: HX1 head and problem paragraph with the HX4 paired score; GOAL (V1's global
section, rewritten for one fixed tail, with the HX3 plateau as the reason for this design); NARROW (contract, levers,
deadline); the frame and BASE verbatim; V3's `ctx.blocks` stages as tools inside explore; HX1 related work and
interface (prepare dropped); answer format. Round 0 results appear under Controls.

## Harness

- **One worker per round** (Sonnet 5.5 through `claude -p`, stateless, fresh context, as HX3). Why one: a round is 24
  runs, one 6-node debug job; the per-user debug limit is two jobs and one stays free for GS1; HX3's four variants
  converged on the same scaffold, so with a narrow brief more rounds per hour buy more than parallel workers. No
  labeller (the brief fixes the family; labels carry no information here).
- **Prompt:** brief, the archive (round, mode, paired score with CI, deeper count, median commit fraction, title), the
  last round's per-run feedback (both merits, commit fraction, row counts, errors, output tail), the mode instruction.
- **Controller (fixed now):** *normal* = refine the incumbent (code attached). After 2 consecutive rounds without a
  new best (excluding diversify rounds), one *diversify* round (change the mechanism of at least one lever, not only
  constants; incumbent shown as reference). After a diversify round that did not become the incumbent, one *exploit*
  round refining it. The incumbent is the candidate with the lowest paired development score (ties: earlier round).
  An identical resubmission reuses its earlier result.

## Development score (lower noise)

- **Set:** 12 topologies: R3 c1–c5, c7–c9 (HX3's) plus HX1 fresh set 1 fx-c1..c4 (`dev-cases.json`); none is a
  Round 4 or fresh-set-4 topology. Optimizer seeds 1 and 2 (`--opt-seed`, ctx.rng from (seed, topology)).
- **Runs:** 600 s, cached clock (shared keyed compile cache `cache/hx4/shared`, warmed once for the full engine and
  the 5/10/25 grids on all 12 topologies), one Leonardo A100-SXM-64GB with 8 CPUs per run, `boost_qos_dbg`,
  6 nodes per round (24 runs), HX3 evaluator unchanged (`lab/hx3/evaluator.py`), lib-v5.
- **Reference:** rep2-long verbatim with lib-v5 on the 24 (topology, seed) pairs, run **once** before round 1 and
  reused every round.
- **Score:** per pair, candidate best feasible merit at 600 s minus the reference's; averaged over the two seeds per
  topology; the score is the mean over the 12 topologies with a percentile bootstrap 95 % CI over topologies
  (4,000 resamples, seed 20261128). A candidate missing a value on any pair has no score; a missing reference value
  drops the pair. The 300 s paired value is logged.
- **Round 0 (null):** the assembled base (frame + BASE_EXPLORE) scored like a candidate. Its paired score is the
  same-code noise of this score (GPU nondeterminism and timing only) and is shown to the worker under Controls.

## Holdout: fresh set 4 (`hx4-20261128/fresh4-cases.json`)

- Ten UIFO size-3 topologies f4-c1..c10, drawn before any HX4 job by `lab/hx4/fresh_cases4.py` (meta seed
  2026112804): HX3's rule (challenge readout, not a challenge or difo-public seed, C4 orbit outside Round 3/4 and
  fresh sets 1–3) plus: no design on the orbit in lib-v5 or train-v1; the seed appears in no `seed`/`topology_seed`
  field under `fused2/data` and in no topology list; no topology string on the orbit appears anywhere under
  `fused2/data`. `test_fresh4_disjoint` checks all of this and disjointness from the dev set.
- **Runs (Galvani):** 1800 s, wall clock from engine construction, no compile cache (HX3 evaluator, wall mode),
  optimizer seeds 1 and 2, one A100 per job, 50-minute walltime. rep2-long(lib-v5) runs once on the 20 pairs;
  each checkpoint runs the frozen candidate on the same 20 pairs. Both arms on Galvani; never pooled with Leonardo.
- **Checkpoints:** after rounds 10, 20, 30 and 40 the incumbent (chosen by development score only) is frozen to
  `checkpoints/ckK.json` (code sha256) before any of its holdout runs exist. Rounds continue while it runs. If the
  frozen code is identical to an earlier checkpoint's, that result is reused.
- **Readout:** paired difference at 1800 s (primary) and 900 s, same statistics as the development score.
- **Stop rule (the only pre-registered threshold):** the best *fails* at a checkpoint when the 1800 s paired CI's upper
  end is at or above 0 (or it has no score). Two consecutive failing checkpoints stop HX4 after the round in progress.
  Otherwise HX4 runs to round 40, or stops when model calls reach 28.5 USD.
- Infrastructure smoke before the holdout reference (not scored): rep2-long on R3 c2, 600 s, Galvani.

## Reporting

Per round: round, mode, paired development score with CI, deeper count, A100-hours, USD (`rounds.log`, records in
`rounds/rNN.json`). At the end: the per-round curve, checkpoint results on fresh set 4 with effect sizes and CIs, the
final method's description, cost, commits, a proposed STATUS entry and research-guide lesson. No pass/fail cut beyond
the stop rule.

## Interpretation limits stated in advance

- Pairing removes topology difficulty from the score, not GPU nondeterminism; the null round measures what is left.
- The incumbent is the minimum over many noisy scores; its development score is biased low (winner's curse). The
  holdout checkpoint is the unbiased estimate.
- One harness run; no replicate. The development clock is cached, the holdout clock is not: a stage that adds extra
  low-fi grids pays their compile only on the holdout.
- 30-minute results do not speak for four-hour budgets.

## Cost estimate

Development: about 4.5 A100-h per round (24 runs of ~11 min), about 180 A100-h for 40 rounds, plus warm-up, reference
and null (about 10). Holdout: about 15 A100-h for the reference and per checkpoint (about 75 in total). Model calls:
about 0.1–0.3 USD per round. GPU in `gpu_ledger.json` (Leonardo) and `gpu_ledger_galvani.json`; USD in `ledger.jsonl`.

## Deviation v1 (November 28, about 17:40 Berlin; found by us, before round 2 was read): reference rerun

The reference job (65427408) ran right after the warm-up and missed one compile-cache entry per run that `warm.py`
does not exercise (one backend compile of about 75 s): its first full evaluation came at about 204 s against about
127 s for the null round (65428160, 0 misses), and it made about 13 % fewer full evaluations. The null round scored
−0.020 (CI −0.035 to −0.006), a clock artefact of that miss, not same-code noise. Change: rep2-long is rerun once on
the now fully warm cache (batch `ref2`, same lines); `ref2.json` replaces `ref.json` as the reference; the null round
and rounds 1–2 are rescored against it (old values kept as `paired_ref1`); the worker's controls show the rescored
null. The loop was paused after round 2 for this. `ref.json` and its raw stay as recorded.

## Operational note (November 28, evening; owner)

The Galvani concurrency cap across all our campaigns is now 36 (GS1-G moves its four-hour arms there). The holdout
launcher's cap follows (`holdout.CAP`). The owner allowed moving the per-round scoring to Galvani with its own
reference; HX4 stays on Leonardo: debug jobs start within minutes, a round takes about 15 minutes, and the warm cache
and reference exist there, while Galvani's A100-PCIE nodes would need a new warm cache and reference and would compete
with GS1-G for slots. The holdout reference on fresh set 4 (20 Galvani runs) is complete.

## Deviation v2 (November 28, 22:30 Berlin; before round 15 is proposed): FL1 fidelity evidence in the brief

FL1's deep-region fidelity check (`docs/research/2026-11-28-fl1-protocol.md`, job 65446794) found that at deep
endpoints the 10-frequency grid ranks designs only loosely (best by 10 can be 20th by the full merit; gradient cosine
0.73–0.83) while 25 frequencies track closely (0.97–0.98). The GOAL section's fidelity sentence was correct only for
screening depth; it now states both, from the round after the loop restarts (the restart happens between rounds).
The frame, the levers and the score are unchanged; the 25-frequency grid was already allowed and warmed.

## Deviation v3 (November 29, about 02:00 Berlin; owner-approved retarget, before round 32 is proposed)

The owner retargeted HX4 after ST1 (`docs/research/2026-11-29-st1-result.md`, e6c61a5c: our four-hour endpoints sit at
their family's floor; polish +0.04 in 150 min, limits ×2 +0.08 with the same bright components, relax-then-reimpose
and single hops equal polish; the leaders' −0.92 at 3.5 MW is a different, more power-efficient family) and FL1
(extra frequency levels cost about 100 s of compile each at 30 min and do not pay). Round 31 had already been
submitted under the v1/v2 brief and is kept as such; from round 32:
- **Brief** (`lab/hx4/brief_v3.py`): the ST1/FL1 evidence and the marker (a family near −0.73 at the limit that only
  improves when the limit is relaxed is ours; a target family must already be deeper at 3.5 MW) replace the levers
  section. Allowed moves: family diversity in the explore stage, global routing choices (which arms carry the
  megawatts, series pairs, readout circulator: re-locking subsets of tunings, recombining a donor's lock pattern with
  another's parameters, donor choice), and family scoring by power efficiency alongside loss. Out of scope: step sizes,
  restart/respawn rules, cuts and commit timing, the fidelity ladder, late refinement (kept as in the incumbent).
  Mode texts say the same (normal: improve the incumbent's family choice keeping its schedule; diversify: a different
  family-choice mechanism; exploit: refine the last round's family choice).
- **Donor power diagnostics** (`lab/hx4/donor_diag.py`): ST1's CPU reference-simulator diagnostics
  (`lab/st1/diagnose.py`) for each of lib-v5's 313 base designs on its own topology (rotations inherit), as
  `data/hx4-20261128/donor-diag-table.json`. The evaluator's library loader drops extra fields, so the v3 frame
  embeds the table and exposes `S.donor_diag[i]` aligned with `ctx.library[i]` and `S.diag_cols`. The library, the
  transplants, the tail and the evaluator are unchanged; the reference stays rep2-long(lib-v5).
- **Horizon stays at 600 s.** A 1800 s development score would need 24 runs of about 40 min per round: beyond the
  debug QOS wall limit (30 min), so on Leonardo's normal queue (hours of pending) or on Galvani (full with GS1-G's
  four-hour arms at the 36-job cap). The 1800 s question is answered by the fresh-set-4 checkpoints, which stay.
- Unchanged: paired score against the same `ref2`, the controller, the incumbent rule over all rounds (dev score
  only), checkpoints after rounds 30 and 40, the stop rule, the 30 USD cap. Rounds before 32 are marked v1 in the
  archive the worker sees; rounds from 32 are marked [family].
