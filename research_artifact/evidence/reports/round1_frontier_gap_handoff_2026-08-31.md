# Round 1 frontier-gap retrospective handoff

Date: 2026-08-31

## Mandate

Conduct a complete, evidence-backed retrospective of the Learn2Design campaign,
then perform at least 30 minutes of wall-clock primary-source research before
proposing the Round 2 experiment program. The purpose is to explain the gap to
the observed frontier, test whether the Round 1 result matched our evidence, and
identify important optimizer families or public implementations we missed.

This is an analysis and planning task. It does not authorize a cloud launch,
Codabench mutation, W&B mutation, submission replacement, or provider action.

## New external result

The user supplied the following organizer-email facts on 2026-08-31:

- evaluated submission: Codabench 48;
- Round 1 mean score: `0.885837`;
- rank: 31 of 43 evaluated participants;
- best score: `0.019674`;
- public leaderboard: organizer said it would be published shortly, but it was
  not visible when the email arrived.

Treat these values as organizer-email evidence until the public leaderboard or
portal provides independently retrievable rows. Do not invent per-topology
scores, tails, variance, or competitor methods from the aggregate email.

## Immediate quantitative calibration

- Lower loss is better.
- Submission 48 is `0.866163` loss units above the reported winner.
- Its score is `45.03x` the winner's positive loss. This ratio is descriptive;
  ratios become unstable around zero and cannot be used as the main effect size.
- Rank 31 means 30 evaluated entries were ahead and 12 were behind.
- EXP-051, the selection gate for the exact candidate, had mean `1.577190` over
  ten 20-minute public-topology runs. The hidden four-hour result is `0.691353`
  lower, a `43.83%` improvement in raw loss, but the topology sets and horizons
  differ and this is not a paired estimate.
- The previously recorded official AdamGD anchor is `1.1 +/- 0.3` at four hours.
  The hidden score is numerically better than its reported mean, but the anchor
  is not paired to the hidden Round 1 topologies. We therefore did not obviously
  fail below the published baseline; we failed to approach the participant
  frontier.
- The 2026-08-17 retrospective called a strict ten-topology four-hour result near
  or below `1.0` materially encouraging and consistent sub-`0.5` strong. On that
  coarse forecast, `0.885837` was plausible. The ranking and `0.019674` winner
  reveal that the forecast badly underestimated the field's frontier.

These are starting observations, not the final retrospective conclusion.

## Authoritative evidence order

Read and respect `AGENTS.md`, then inspect in this order:

1. `STATUS.md`, `docs/submission.md`, and `docs/scoring.md`;
2. `submissions/current/manifest.json` and the exact submission-48 ZIP/source;
3. `research_artifact/PAPER.md` and
   `research_artifact/catalog/experiments.json`;
4. `research_artifact/logic/`, `trace/exploration_tree.yaml`, and the evidence
   reports/tables;
5. frozen raw JSON and hashes for any quantitative claim;
6. post-snapshot EXP-068/069/069R/069S files under `run_data/`.

Frozen raw JSON and exact artifact fingerprints override prose summaries. Keep
scientific outcomes separate from SSH/provider interruptions and from validator
or accounting defects.

## Retrospective scope

Reconstruct the campaign from its earliest baseline and Weco work through
EXP-069S. For each lane, report:

- the hypothesis and why it was chosen;
- the tested algorithm and exact comparator;
- topology breadth, optimizer randomness, clock, hardware, and evidence class;
- gate result and whether it transferred at longer horizons;
- what was legitimately pruned versus what was only weakly screened;
- whether later decisions followed the evidence or overfocused on a local
  mechanism;
- opportunity cost: what other family could have been tested with that compute.

At minimum cover fixed Adam/Optax baselines, schedules and moment resets,
archive reanchoring, multistart/population search, perturbation and orthogonal
escape, curvature and line search, constraint/penalty handling, semantic and
topology-conditioned initialization, donor retrieval, selector/controller work,
ActFlow-inspired active trajectory work, and the failed EXP-069 variants.

EXP-069, EXP-069R, and EXP-069S are not performance conclusions. Their ledgers
record schedule/accounting validation failures. EXP-069S preserves accepted
topology-308 rows, but the campaign failed with `measured phases do not conserve
the scored tail clock`; do not interpret that as evidence for or against an
action.

## Score-calibration questions

Answer with calculations and explicit uncertainty:

1. Given our public-topology curves, horizons, and topology variance, what Round
   1 score range should we honestly have predicted before seeing the email?
2. Is `0.885837` consistent with submission 48's four-hour extrapolation, or is
   it evidence of a hidden-topology/domain shift or implementation mismatch?
3. Which local evidence was genuinely predictive and which was selected-seed,
   shared-checkpoint, short-horizon, or otherwise non-comparable?
4. Did resets/archive reanchoring help enough to matter, or did they optimize a
   second-order effect while the leaders used a stronger basin-discovery or
   topology-prior mechanism?
5. What observations would distinguish better initialization, more global
   search, stronger local refinement, learned priors, and topology-specific
   algorithm selection as explanations for the winner's result?

Do not infer tail heaviness or hidden per-topology dispersion from a single mean.
State what additional organizer output would be needed.

## Minimum 30-minute research audit

Record research start/end timestamps and spend at least 30 minutes of wall time
on source-backed investigation. Prefer official papers, source repositories,
challenge code/docs, and first-party APIs. Do not pad the timer with idle waiting;
use it to inspect implementations and mathematical assumptions.

Audit at least these surfaces:

- every optimizer/baseline already shipped or referenced by `dfbench` and the
  competition environment, including its exact initialization, constraints,
  batching, and four-hour defaults;
- the official Learn2Design/Differometor documentation and any changes since our
  frozen snapshot;
- the Differometor-30k corpus: topology coverage, negative-design concentration,
  retrieval opportunities, leakage constraints, and feasible warm-start design;
- Urania and its primary paper/code lineage: population structure, adapted BFGS,
  donor selection, perturbation, replacement, and what can be compressed into a
  four-hour single-GPU submission;
- modern constrained high-dimensional global/local optimization with available
  source: trust-region methods, CMA/ES variants, differential evolution,
  basin-hopping/memetic search, quasi-Newton variants, surrogate-assisted search,
  and gradient-informed population methods;
- topology-conditioned retrieval, learned initialization, algorithm selection,
  learned optimizers, and generative/set-expansion methods such as the ActFlow
  idea, while separating scientific analogy from directly executable relevance;
- any public Learn2Design discussions, releases, example algorithms, or published
  leaderboard information available at research time.

## GPU transfer and cost audit

Treat hardware choice as both a scientific-validity question and a budget
allocation question. The campaign used A100-SXM4-80GB heavily, later performed
H100 profiling/compatibility work, and ran EXP-069 variants on an A40. Reconstruct
which experiment ran on which accelerator from raw records; directory names are
not sufficient evidence.

Separate and answer all of the following:

1. **Numerical transfer:** on an identical topology, seed, source fingerprint,
   starting state, and evaluation count, how closely do losses, feasibility,
   gradients, updates, and archives agree across A40, A100, and H100? Do not use
   byte identity as a functional gate; define justified numerical tolerances.
2. **Wall-clock transfer:** the official budget is time, not evaluation count.
   Measure warm evaluations/second, compilation overhead, time-to-target, and
   final feasible minima under equal clocks. A faster GPU may change the result
   simply by permitting more sequential optimizer steps.
3. **Algorithm-ranking transfer:** determine whether candidate-versus-control
   paired deltas preserve sign and useful magnitude across GPUs. This is the key
   test for whether cheap-GPU screening selects the same experiments.
4. **Memory/parallelism transfer:** quantify which population or batched methods
   require 80 GB. The H100 profile observed batch-16 forward temporary memory near
   29.3 GiB and batch-32 near 56.2 GiB, while sequential batch-1 value+gradient
   used about 3.16 GiB. Verify rather than assume that A40/A100 capacity or memory
   bandwidth is sufficient for each proposed lane.
5. **Cost efficiency:** compare current secure-provider prices and availability,
   but report cost per synchronized evaluation, cost per paired topology-hour,
   and cost per decision-quality gate—not only hourly rental price. Include
   compilation, setup, failure, storage, and idle overhead.
6. **Evaluator fidelity:** distinguish economical development hardware from the
   best evaluator-like final validation hardware. Record CUDA/JAX/container
   differences and identify the minimum final compatibility rerun needed.

Use `run_data/profiling/h100_campaign/GPU_PROFILE.md`, EXP-022 throughput evidence,
EXP-064, the A40 EXP-069 ledgers, `research_artifact/src/environment.md`, and raw
run JSON as starting evidence. The existing H100 profile is H100-only and cannot
by itself establish a cross-GPU speedup. It also shows why population methods may
benefit differently from sequential Adam: batching improved independent-candidate
throughput, but did not reduce the batch-1 dependency of a sequential step.

Propose the smallest matched cross-GPU calibration matrix needed to decide:

- which GPU should run cheap screens;
- which GPU should run breadth/confirmation gates;
- which GPU, if any, is required for final four-hour submission emulation;
- when H100/A100 premiums buy decision-relevant evidence rather than convenience.

No GPU rental or provider query/action is authorized by this handoff. Public price
research is allowed; any later live-provider preflight requires separate approval.

For each candidate family, identify a primary source, public implementation,
license/dependency feasibility, expected wall-clock behavior, compatibility with
the Objective lifecycle, and the smallest discriminating experiment. Explicitly
check whether a public algorithm could already beat or materially strengthen our
Adam/reset incumbent without speculative new modeling.

## Required deliverables

Write a single cited report at:

`research_artifact/evidence/reports/round1_frontier_gap_retrospective_2026-08-31.md`

The report must contain:

1. an executive diagnosis of the 31/43 result;
2. a chronological reasoning and experiment retrospective;
3. a forecast-versus-observation calibration section;
4. a lane matrix: tried thoroughly, weakly screened, invalid/unresolved, and
   never tried;
5. a primary-source state-of-the-art audit with implementation links;
6. at least three competing explanations for the frontier gap and evidence that
   would falsify each;
7. a ranked Round 2 experiment plan with budgets, topology breadth, controls,
   promotion gates, expected information gain, and stop rules;
8. a GPU transfer/cost matrix and hardware policy for screens, confirmations, and
   final emulation;
9. a clear recommendation for the next single experiment, but no launch.

Also update `STATUS.md`, the research artifact, and experiment catalog only when
supported by authoritative evidence. Run `make audit` and focused report/artifact
validators before claiming completion.

## Decision discipline

- Do not set “negative mean” as an unconditional gate merely because negative
  corpus designs exist or the winner is near zero.
- Do not assume the winner used meta-learning, a learned initializer, or Urania.
- Do not anchor the next plan on archive resets just because they were our best
  internal paired mechanism.
- Do not discard promising families based only on tiny, short, or confounded
  historical screens.
- Prefer experiments that distinguish whole performance-regime explanations
  before tuning another schedule coefficient.
- No provider, Codabench, W&B, latenttrace, or submission mutation is authorized.
