# HX3 protocol: does the brief steer agent-written global search? (November 28, 2026)

Pre-registration, committed before any round-1 proposal is scored. Code `lab/hx3/` (`briefs.py`, `blocks.py`,
`orchestrate.py`, `selection.py`, `campaign.py`, `hx3.sbatch`); raw data, plans, job and cost ledgers
`.journal/day-review-20261011/fused2/data/hx3-20261128/`.

## Owner decisions (November 28)

- Launch HX3, an LLM harness that searches for global-search methods that get deep early (HX1's proposer setup:
  Sonnet 5.5 through `claude -p`, blind Opus 5.5 labeller), configured from the [HX3 checks](2026-11-27-hx3-checks.md).
- Caps: first 45 A100-h and 15 USD. The full design (10 rounds, re-run gate, holdout) costs about 68 A100-h, so the
  owner raised the cap to 70. The owner then lifted the GPU cap; A100-h are still logged and reported. Model calls are
  capped at **30 USD**.
- **The brief is the variable under test.** The two-arm plan (long-context arm against a steered arm) was replaced by
  four brief variants before any round was scored. No round ran under the two-arm plan, so there is no pilot.
- Leonardo `aifac_p02_1675` only. Galvani is permitted, but HX3 does not use it: R3/R4 topologies hang there, and every
  paired comparison must stay on one cluster. No four-hour runs in HX3.

## Factor: four brief variants (`lab/hx3/briefs.py`)

Every variant is built from sections of the frozen HX1 brief (`lab/hx1/task.py`, unedited) plus HX3 sections. All four
share the same problem statement and score paragraph. Both drop HX1's leader and our-method numbers and state the
10-minute, 8-topology score, the 30-minute held-out budget and the cached/cold compile times. All four also share the
related-work and interface sections (the API includes `eval_z_lowfi`, as in HX1) and the answer format.

| variant | adds to the shared sections |
|---|---|
| V4 neutral | nothing: no global-search and no physics content, no control scores |
| V1 global-goal | GLOBAL (global search is the goal; the CT1 `global` and rep2-long evidence; improve coverage, starting set, low-fi schedule, switch point) + both code bases verbatim (rep2-long c4e591e3…, steered-r14 1abced0f…) |
| V2 physics | V1 + HX1's "What is established" section + PHYSICS (series-arm circulator class, internal ponderomotive squeezing as the mechanism, locks from library transplants, leaders at about −0.87 by 15 minutes) |
| V3 blocks | GLOBAL + `ctx.blocks` (tested stages re-expressing both methods: starts, low-fi descent with periodic full steps, cuts, racing, full re-rank, commit and refine) + two compositions; free code allowed, blocks are the default; no raw code bases |

Since the earlier HX3 brief (`lab/hx3/task.py`) put physics content into its deep-early section, V1 holds the
deep-early brief without that content, which now sits in V2. `ctx.blocks` exists in every run (`lab/hx3/evaluator.py`).
Only V3's brief documents it. S2fTX's committed phase cannot be reached through ctx. `blocks.refine` is
steered-r14's full-fidelity Adam refinement, and the brief says so.

## Common harness

- **Fresh context every round, the same for all variants.** Each round makes one stateless `claude -p --model sonnet`
  call. The prompt holds the variant's brief, the variant's own archive (round, family, title, score), the per-case
  feedback of its last round, and the mode instruction from HX1's stagnation controller (k = 2):
  - *normal*: refine the variant's best method; its code is attached.
  - *explore*: the incumbent's family is banned.
  - *exploit*: refine the last explore round's method.

  Round 1 has only the brief. **Why steered-style:** fresh context per round was decided for all variants. HX1's arm
  type (long-context or steered) was not a stable factor across replicates. Assigned families are dropped: they would
  override the brief, the factor under test. The stagnation controller is brief-neutral and identical across variants.
- Labels come from the blind Opus labeller (HX1's codebook, `lab/hx1/labeller.py`), which sees title, mechanism and
  code. Static sandbox check as in HX1. An identical resubmission reuses its earlier result.
- **Development set:** R3 c1–c5 and c7–c9 (seeds from `fused2/r3cases.txt`). Budget 600 s of wall clock, one Leonardo
  A100-SXM-64GB with 8 CPUs per run, no packing.
- **Cached clock:** a shared keyed compile cache (`cache/hx3c/shared`) is warmed once before round 0 for the full
  engine and the 5/10/25-frequency grids on all eight topologies. Development scores are labelled "cached clock" and
  are never pooled with official-clock values.
- **Score:** the mean over the eight topologies of the best feasible merit at 600 s. It is None when any topology has
  no feasible value by then. The 300 s value is logged as well. The same-seed noise floor is 0.002–0.034 per run.
- **Jobs:** two groups of two variants (V1+V4, V2+V3). Each group runs one 4-node `boost_qos_dbg` job per round, with
  16 solo runs. At most one of our debug jobs runs at a time, half the per-user limit of two, and the GS1 delegate uses
  the other. Groups advance independently, and each variant runs the same number of rounds.
- **Round 0 (controls):** rep2-long, steered-r14 and the two `ctx.blocks` compositions (`blocks-rep2`, `blocks-race`)
  on the development set. Their scores appear in V1–V3's briefs, not in V4's, and they are the reference for "did
  the agents improve on the code base".

## Rounds and extension

- **10 rounds** per variant. Model calls stop before a round once the ledger passes 27 USD.
- **Extension, fixed now:** after all four variants finish round 10, compare each variant's best development score after
  round 5 with its best after round 10. If any variant improved by more than 0.034 (the top of the noise floor),
  rounds 11–20 run for all four variants. Otherwise HX3 stops at 10. The model-call stop applies in both cases.

## Selection (after the last round, before any fresh-set run)

1. Per variant, rank the candidates that have a score by first-run development score. Ties go to the earlier round.
2. **Re-run gate (as HX2 v3):** re-run in rank order with optimizer seed 2028 (`--opt-seed`) on the same eight
   topologies, cached clock. A candidate passes when the re-run is feasible on all eight topologies and the re-run mean
   is no more than τ = 0.1276 worse than the first-run mean (HX2 v3, `hx2-20261127/v3-tolerance.json`). A per-case τ
   on eight cases would fail about a quarter of reproducible methods, so τ is applied to the mean. The **confirmed
   score** is the mean of the two runs.
3. Re-run wave 1: the top two of every variant. Later waves take the next-ranked candidate of each variant that has
   fewer than two passes, until it has two passes or four re-runs.
4. **Top 1 per variant (primary)** is the passer with the best confirmed score. **Top 2 (secondary)** is the next one.
   Both are decided now. A variant with no passer has no selection, and that is reported.

## Final test: fresh set 3 (`hx3-20261128/fresh3-cases.json`, sha256 471ca9ed…)

- Ten new UIFO size-3 topologies, f3-c1…c10 (`lab/hx3/fresh_cases3.py`, meta seed 2026112803). They are drawn by
  HX2's rule (challenge readouts; not a challenge or difo-public seed; C4 orbit outside every R3/R4 task and outside
  fresh sets 1 and 2), plus one exclusion: no design on the orbit in lib-v4 or in `train-v1.json`. Drawn before round
  1. No method sees this set before the final test.
- **Runs:** 1800 s, no cache, official clock (the HX3 evaluator in wall mode; engine construction and compile count),
  Leonardo normal QOS, solo A100-64GB:
  - every variant's top 1 and top 2 (identical code runs once);
  - rep2-long as a secondary reference;
  - **ctl** = S2fTX + lib-v4 with the H2H ctl flags on its own 1800 s schedule, using the file's optimizer seeds.

  All of these run on the same cluster.
- **Readout** (`lab/hx3/selection.py readout`): best feasible merit at 1800 s (primary) and 900 s, paired over the
  topologies, bootstrap 95 % intervals (4,000 resamples, seed 20261128), with deeper-on counts. A missing value drops
  that pair, and n is reported.
  - *Primary:* each variant's top 1 − ctl (four comparisons), and V1, V2, V3 top 1 − V4 top 1 (three).
  - *Secondary:* top 2 − ctl; each top 1 − rep2-long.
  - Only after this readout is the best method on the fresh set named. That pick is descriptive, because it is
    selected on the test.

## Interpretation limits stated in advance

- One harness run per variant: a difference between variants confounds the brief with run-to-run luck (HX1's two
  replicates flipped the arm ranking). The within-variant spread of development scores across rounds is reported as
  context.
- Development score is a filter, not a ranker (HX2 Step 2). Good methods lost about 0.17–0.20 on new topologies.
- The ctl clock starts at its first evaluation, while ours includes engine construction and compile. That favours ctl.

## Deviation 1, November 28 evening (infrastructure; decided before any rerun score)

In final-test job 65424399, two of its four nodes (lrdn2416, lrdn3238) refused every step launch ("Communication
connection failure"). Eight runs never started: V1-top1 on f3-c3, c4, c7, c8 and V1-top2 on f3-c1–c4. The other
92 runs (every other method, rep2-long and ctl) completed. Exactly those eight plan lines run again unchanged (same
code, budget, no cache, Leonardo normal QOS) as job 65439599 (`final-7`). The decision depends only on the launch
failure, not on any score. The readout before the rerun is kept as `readout-final-pre-rerun.txt`.
