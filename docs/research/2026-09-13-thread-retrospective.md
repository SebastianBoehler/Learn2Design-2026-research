# Thread retrospective: from public reference to refinement

Written September13,2026 for transfer from task
01a086de-8014-7cb3-bb14-29e377eb545c to a fresh research task in this checkout.
This is an evidence-linked synthesis, not a claim to revalidate all historical
raw files. Current operational authority remains in STATUS.md and AGENTS.md.
The user requests a broader all-experiment review, twenty minutes of actual
scientific literature research, then a proposed48-hour experiment schedule.

## Objective and evolution

The practical goal was a submission substantially better than our Round1 entry,
with an identifiable contribution beyond the public rank4 implementation, and
ultimately performance near the best mean losses. A near-zero mean does not
require every individual case to be near zero. The travel constraint shifted
from Friday morning through a24-hour unattended campaign, then future Round3
work. Submission213 was uploaded; a subsequent replacement was discussed but
not authorized. Do not treat the latest research request as permission to upload.

## Evidence hierarchy and score comparison

Raw frozen results and source/seed/runtime identities outrank reports and chat.
Some results below are fully retained and locally validated; recent full-panel
results are cluster-validated with small local receipts but incomplete raw downloads.
Do not silently remove this distinction.

| Method | Evidence | Result |
|---|---|---|
| Original submission48 | Official Round1 ten-case H100 | Mean0.8858373735, rank31/43 |
| Public reference | Official Round1 ten-case H100 | Mean0.1797592251, rank4/43 |
| Current submission213 | Qualified mixed-clock ZIP, A100 matched development | No complete released-panel mean or official Round2 score verified |
| Refine64 | EXP120 ten released cases, four hours each, A100 | Mean0.2175682262; numerical insertion6, not official rank |

The new mean is75.4%lower numerically than original48. It is not a75.4%measured
gain over current213. Comparisons across officialH100 and localA100 lack an
established hardware-transfer equivalence and official base hashes.

Matched four-hour experiments provide our incremental evidence:

- EXP109,387/388: mixed clocks0.2671174406 versus native0.2979975091;
  both wins, mean delta-0.0308800685. Second gain is small. Fully locally validated.
- EXP112,393/394: exact portable mixed candidate mean-.0306789614 versus
  original48 .5018977398; both wins. Loss crosses zero: absolute deltas are useful,
  a percentage physical-gain interpretation is not. Fully locally validated.
- EXP118,397/399: refine64 .1999455779 versus exact current213 .2608544487;
  both wins, mean delta-.0609088708. The399win is only-.0016600312;397 supplies
  almost all the gain. Frozen cluster gate passed;25/26campaign rows locally
  validated, with the399candidate raw result/arrays still missing.

These are different panels; never compare their means across rows or multiply
improvement percentages. Earlier statements about beating rank4 applied to
matched local implementation tests, not the published ten-case leaderboard.

## What we changed and tested

The inherited strong recipe uses donor-based starts, screening1024candidates and
16parallel Adam chains with its existing search/selection schedule. Our successful
changes were small, identifiable interventions in that complete recipe.

| Family or experiment | Observation | Decision and scope |
|---|---|---|
| Complete public baseline reproduction | Beat original48 across six development groups | Strong architecture justified; this inherited gain is not our contribution |
| Selection, geometry/diversity, fixed learning-rate variants | Some early wins, repeated full-budget gates failed | Retain native tested components; no cosmetic retuning of failed variants |
| EXP106 reset-age mechanism | Four90min prefixes and mechanism gates passed | Correct execution only; no endpoint benefit established |
| EXP107 all-reset-age clocks | One4hwin, one loss; mean delta+.0032074 | Failed development gate; confirmation reserve unused |
| EXP109 mixed clocks | Eight native/global-clock chains plus eight reset-age chains won both4hpairs | Qualified incremental change; preserve fixed mixture |
| EXP112 versus original48 | Both fresh4hwins, exact portable package passed | Became submission213 |
| EXP110/111 | Prepared alternatives superseded by submission-first priority | Unlaunched, not negative science |
| EXP113 survivor-history retention | .4116886 versus unchanged mixed .0719975 on fresh395 | Valid large loss on one case; no promotion |
| EXP114 mixed versus native prefix | .2992055 versus .3434861 at2h on fresh396 | Favorable prefix only; not a4hcomparison |
| EXP118 refine64 | Refine64shortlist for24gradient evaluations each, before selecting final16chains; two public1hwins and two fresh4hwins | Best-supported successor to213; small second fresh effect remains a limitation |
| EXP118 donor64 | More donor centers; short mean delta+.05617 on two cases | Broader donor coverage alone not supported here |
| EXP118 combined donor64+refinement | Short mean nearly tied on a different panel; one fresh4hwin .1932581 versus .2044243 | Interaction not established; do not pool this with refine64replications |
| EXP120 deep64 |64candidates ×48steps; short mean delta+.0005186 | Roughly tied on two cases; no positive mean evidence |
| EXP120 wide128 |128candidates ×24steps; short mean delta+.0300335 | Worse mean on two cases; no promotion |
| EXP117/119 | Superseded before launch;119refused replacement when118alreadyrunning | Operational outcomes, not algorithm failures |

## What the ten-case data actually show

Refine64 is numerically better than published rank4 on6/10cases but worse on mean.
Its large win on1(delta-.3527723) does not compensate for losses on3(+.3997482),
8(+.1808980),10(+.2536588), and9(+.0663267), together with the other smaller wins.
The mean gap is+.0378090. This motivates examining costly misses and convergence
paths, not counting wins alone or tuning to the worst released seeds.

Publiccase3 is especially diagnostic: our1h .4390659 versus rank4's sampled
.4443836 looks competitive, but at4h ours .3573948 versus rank4's exact-.0423534
is far apart. EXP109 also reversed its early ordering against native by4h.
Thirty-minute or one-hour tests can prioritize mechanisms and gross failures;
these results do not support a universal early ranking or rejection rule.

The best official mean .0196744 is a useful target, not an established trajectory
for our method. Hidden-topology performance and a near-zero mean remain open.

## Reasoning that worked

1. Evaluate against both the strong complete reference and our actual submission.
   One measures incremental contribution; the other measures practical progress.
2. Separate mechanism validity, timed cost and final feasible loss. Freeze the
   decision before seeing results; preserve failed gates and source bytes.
3. Keep nominal4h schedules during short runs. Preserve separate optimizer and
   topology seeds, reconstructed base identity, arrays and runtime fingerprints.
4. Use contemporary matched fresh cases for advancement; use public data for
   broad diagnostics and historical context. Do not reuse public cases as fresh.
5. Put bounded unattended sequences and dependencies inside durable Slurm jobs.
   EXP120 followed118automatically, preserving the two-GPU concurrency limit.
6. Attribute inherited architecture while isolating our specific intervention.
   Useful originality does not require rewriting every component.

## Errors, blind spots and corrections

- Baseline anchoring: too much earlier work optimized against a weak reference.
  Reproduce the strongest complete recipe early in future branches.
- Early-score optimism: plausible geometry, throughput or early wins were treated
  as stronger endpoint signals than the evidence allowed. Retain full4h tests.
- Limited sample size: two fresh wins qualify a narrow development decision,
  not confidence intervals, robust superiority, or a hidden-rank guarantee.
- Mean/rank ambiguity: local scores, official scores and different case panels
  were sometimes compressed too aggressively in chat. Label comparator/panel/time.
- Interaction assumptions: wider donor retrieval and refinement were not proven
  additive. Different short panels cannot isolate their interaction.
- Missing comparator:213has no complete same-panel4h mean; EXP120estimates
  refinement's historical position but does not measure its ten-case gain over213.
- Backend identity error: EXP116incorrectly gated CPU/GPU random diagnostic bytes
  as topology identity; zero scoring. Keep base identity and proposal bytes separate.
- Error-classification error: EXP116Rmisclassified a recovered native warmup
  condition after scoring; its original failure and narrow corrective review remain.
- Launch-state ambiguity: prepared, queued, running and scored were occasionally
  discussed too loosely. Exact job IDs and observed states are authoritative.
- Transfer design: repeated large non-resumable tar/rsync attempts failed on the
  travel connection. Some repeated attempts added delay without new information.
  Small summaries worked; local full verification stayed incomplete. Future plans
  need immutable per-file manifests, bounded resumable retrieval, small decision
  receipts first, and reuse of already-hashed static assets. Do not call partial
  archives complete or modify frozen science to repair transport.
- Submission readiness: recommending an algorithm is not a qualified replacement
  ZIP. Reserve explicit packaging/portable execution time;213remains the fallback.

## Directions justified for investigation, not yet proven solutions

| Question | Why it is worth testing | Discriminating evidence |
|---|---|---|
| Is the reference gap mostly throughput or search behavior? | A100/H100 differs; late paths diverge | Same-runtime reference/213/refine64, time and evaluation-count curves, feasibility and phase costs |
| Which search decisions create or miss late useful basins? | Full-budget reversals; deficits3/8/10 | Event-aligned traces; matched continuation versus replacement from complete saved state |
| Can computation follow promising candidates without erasing diversity? | Fixed extra depth/breadth failed; modest refinement helped | Timed selective refinement versus unchangedrefine64, matched total budget and fresh full endpoints |
| Is the mixed population robust beyond two fresh groups? | Two small-panel wins do not establish generality | Contemporary fresh replication; paired mean, worst harm and seed variability |
| Which learned or geometric prior can be connected to actual endpoint value? | Earlier priors/surrogates predicted proxies but failed search gates | Revisit only with a new mechanism, calibrated uncertainty and comparison to the complete strong baseline |

Do not present adaptive allocation, restarts, surrogate models or a specific
optimizer as the proven fix. The next task should challenge these hypotheses
against all historical negative evidence and current primary literature.

## Cross-project evidence map for the successor task

- Required authority chain: STATUS.md; docs/submission.md; docs/scoring.md;
  submissions/current/manifest.json; research_artifact/PAPER.md;
  research_artifact/catalog/experiments.json; docs/agents/research-approach.md.
- All-history retrospective through105:
  docs/research/2026-09-09-all-experiment-retrospective.md and its three linked
  inventories001–062,063–091,092–105. Catalog is not the whole experiment census.
- EXP109/112/113/114reports: research_artifact/evidence/reports/.
- Latest public panel: docs/research/2026-09-13-refinement-panel-results.md;
  run_data/exp120/full-panel-comparison-20260913.json;
  run_data/exp120/observation-20260913-0752.json (actual09:30UTC observation).
- Official data: run_data/round1-release-20260911/,43participants,430runs;
  exact endpoints versus sampled checkpoint upper bounds must stay distinct.
- EXP118local evidence: run_data/exp118/overnight-review-20260912-0308.json;
  partial-terminal-validation-20260912-1127.json; observation-20260912-0802.json.
- Frozen executable sources: run_data/exp118/prepared-repo and
  run_data/exp120/prepared-repo. Do not edit historical campaigns in place.
- Hardware/ownership/cleanup rules: docs/operations/mlcloud.md.
- Exact submitted artifact: submissions/current/manifest.json, submission213.

## Handoff deliverable and authority

The successor task should synthesize all experiment families, then spend at least
20minutes of measured active wall-clock scientific research, searching recent
primary papers, official implementations and relevant state-of-the-art methods.
Start a timestamped research log after orientation; include queries, sources,
publication/version dates, applicability, contradictions and rejection reasons.
Do not count idle waiting, repo orientation or a premature summary as the20minutes.
Do not constrain research only to the hypotheses above. Favor mechanisms that
fit the actual differentiable constrained objective, dimensionality, donor data,
wall-clock budget and evaluator APIs. Distinguish published SOTA from applicability.

Then propose a concrete next48-hour schedule, assuming two concurrent GPUs unless
the user changes that constraint: maximum96GPU-hours before overhead, with actual
scored budgets, setup margins, queue contingencies, stop/promotion rules, fresh
seeds and meaningful reference comparisons. Stage cheap mechanism checks before
selected four-hour validation; retain baseline213andrefine64 and negative evidence.
Include explicit alternative outcomes and which branch they would admit.

This request authorizes research and a proposal, not launching unreviewed48-hour
GPU work or changing the competition submission. The existing heartbeat transfers
to the successor and retains exact118/120validation/accounting obligations; neither
campaign currently has running jobs. Finish exact accounting once; retain roots.
Do not silently spend budget reserved by unresolved accounting or duplicate jobs.
