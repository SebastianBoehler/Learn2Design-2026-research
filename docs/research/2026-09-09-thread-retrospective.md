# Retrospective of the September7–9 research task

Source task: `01a07d70-ef93-7d42-b42d-3327a23339e6`.
Evidence cutoff: September9,17:41 CEST. This document reviews this task's
reasoning, runs, decisions and corrections. It is not a new all-history audit.
Earlier experiments are background considered here, not runs newly conducted here.
The session record and dated reports were reviewed; numerical source authority
remains frozen raw JSON and its fingerprints. EXP105 endpoints were revalidated
in this task; older rows below are sourced to the linked validated reports.

## What we were trying to achieve

Develop an identifiable, attributed contribution that improves on the strong
public reference for Round2. Optimize continuous parameters of a supplied
topology; generating new topologies is not required. Judge performance by the
best feasible loss within four scored hours, averaged across unseen instances.
A100 development results cannot establish the official H100 hidden-panel rank.
The user wants the method to learn from public principles and our own evidence,
not simply submit an unchanged public implementation under our name.

Our questions evolved from which individual intervention improves optimization
to how starting proposals, coordinates, parallel trajectories and remaining time
interact. The longer-term idea is target hitting time / first-passage time:
choose starts and actions that reach useful feasible outcomes within the budget.
That is a research direction, not a trained controller already implemented here.

## Research completed in this task's context

The six-perspective review covered physics professor, physics PhD, electrical
engineering, machine learning, systems, and mathematics/statistics perspectives.
These were analytical agent roles, not consultation with real named experts.
Its synthesis and linked notes live in `2026-09-07-six-perspectives/`.
The review independently checked13 completed arms against six retained source
archives, plus corpus grouping and timing. It did not replay every historical run.

The useful deductions were specific:

- The whole public recipe matters: coherent donor proposals, screening,16 live
  positions, local gradients, decay, selection and kicks. A component's apparent
  plausibility does not explain the measured advantage of the whole recipe.
- Resetting Adam moments and resetting bias-correction age are separate actions.
  Their mathematical interaction is not itself evidence of a better endpoint.
- Zero violation inside feasibility supplies no signed interior power margin.
  Public-interface derivatives could support a future measurement study, but
  no general constraint bottleneck was demonstrated by existing traces.
- Corpus group imbalance and optimized-design selection affect surrogate labels.
  Test-group exclusion must include donor retrieval, not just model fitting.
- Existing traces omit full optimizer/RNG/archive/history state and outcomes of
  unused actions. They cannot directly train a reliable continuation/restart policy.
- Screening occupies only a small fraction of4h. A cheap predictor needs an
  explicit downstream benefit; training quickly is not that benefit.

The Freinberger representation analogy supported learning proposals followed by
exact refinement. It did not establish that cheap geometric labels transfer to
optical fields or that a compact local latent code makes the whole problem small.
The PINN discussion distinguished field-equation residual models from feature
based response surrogates. EXP099/100 tested the latter; no field-residual PINN
or general learned optimizer was trained.

## Runs, intentions, signals and decisions

| Experiment | Intended signal | Observed result | What this establishes |
|---|---|---|---|
| EXP095 completion,381/382; combined377–382 reference matrix | Verify the complete public recipe against our submission at4h | Final two native losses0.18294/0.39095 vs submitted control3.74687/1.04535; native6/6 overall, mean0.275398 vs1.358453 | Strong development benchmark established. Its roughly80% gain belongs to the public recipe, not our new contribution |
| EXP096 fixed learning rate,377/379 | Test whether removing decay improves refinement | Fixed0.213141/0.432955 vs native0.175789/0.420584; mean harm+0.024862 | Retain decay in this recipe. Does not isolate decay as the cause of the public method's whole advantage |
| EXP097 current-merit survivor selection,377/379/380 | Test simpler survivor choice against forecast merit |2/3 wins; mean delta−0.009449; excluding380 reverses mean advantage | Small, fragile development signal. Required contemporary repetition; early differences before selection limited causal interpretation |
| EXP098 contemporary selection repeats,377/379 | See whether that apparent improvement repeats under shared instrumentation/runtime | Selection0.161091 vs native0.154052 on377;0.347523 vs0.380751 on379;1/2 wins; both historical winner signs reversed | Failed frozen both-win gate. Closed this selection modification; neither repeat spread nor average establishes universal selection benefit |
| EXP099 small surrogate pilot | Test cross-topology quality/power prediction with aligned physical roles | Held-out performance gate failed; about50s fitting/evaluation,151 total GPU-seconds | Cheap training was feasible; predictive usefulness and optimizer benefit were not established |
| EXP100 scaling/physics follow-up | Distinguish numerical scaling pathology from physical-feature value | Bounded raw macro-MAE2.538764→0.760811,8/8 groups; physical0.688978,9.44% better than bounded raw and3.67% than best ridge | Scaling diagnostic passed. Physics feature gate failed. No downstream optimizer test or tight CPU/GPU equivalence demonstrated |
| EXP101 geometry pairs,377/379 | Test diversity in logit search coordinates with unchanged candidate pool and optimizer | Geometry0.163944/0.414168 vs native0.168938/0.427591; both win, mean delta−0.009208 | Modest local benefit, but failed required mean≤−0.02. Early advantage narrowed by4h. Not confirmation |
| EXP104 geometry383 + EXP102 native383/384 | Replicate on383 and establish384 reference | Geometry3830.397253 vs native0.426736;6.91% gain. Native3840.410490 | Encouraging383 result with unresolved NumPy installation-hash mismatch across allocations;384 only a reference |
| EXP103 donor structure | Separate coherent joint donor information from marginal parameter information | Prepared25min diagnostic, not run; superseded by full383 arm | No result. Do not cite it as evidence for donor causality |
| EXP105 shared-runtime383/384, four4h arms | Resolve383 runtime caveat and test geometry breadth on384 |3830.399340 vs native0.410039,2.61% better;3840.423580 vs0.399688,5.98% worse; mean delta+0.006597 | Both endpoints valid, advancement gate failed. Smaller383 benefit repeats, broad geometry claim does not.384 early lead reversed late |

All losses above are lower-is-better. A negative intervention result is a
successful information-gathering run when it answers the frozen question. It is
not confirmation of our hoped-for mechanism. None of these experiments proves
a universal optimization principle or that an unseen topology behaves similarly.

## Did our understanding survive contact with the results?

Partly. We correctly identified that the complete public method was a much
stronger benchmark than our submitted method, that representation/scaling can
matter, and that changing distance changes selected starts. Retaining decay is
supported by the tested contrasts. The scaling benefit is direct prediction
evidence for that representation and split.

The stronger claims did not survive: current-merit selection was not reliably
better, physics features did not clear their threshold, and unweighted logit
geometry did not generalize across today's two cases. There is no evidence that
we have found a universal bottleneck, reached a plateau, learned a useful action
policy, or established that more width/resets/curvature must help.384 is a direct
warning against using an early lead as the final decision.

A plausible next question is why initial coverage and late refinement trade off.
That is an inference motivating measurement, not an identified cause of384's
reversal. Inspect traces before choosing an intervention. No retrospective
threshold adjustment, selective pooling, or topology-specific switching rule
should turn these development failures into a claimed general win.

## Corrections to our process and communication

1. We initially treated the public reference as a submission fallback and gave
   overly confident Thursday readiness language. That conflicted with the user's
   contribution goal. We then overcorrected toward requiring a wholesale rewrite.
   The final boundary is an identifiable, attributed improvement with evidence;
   code size is irrelevant. No candidate currently clears that scientific bar.
2. Rank4 is an attainable benchmark, not an upper bound or our current rank.
   The public reproduction is not authenticated as the exact ranked ZIP. Merely
   beating it on development data does not imply rank3. The displayed Round1
   third/fourth scores require more than4.64% relative improvement on that same
   panel; local percentage transfers were illustrations, not rank predictions.
3. We distinguished queued jobs from conditional plans after repeated schedule
   confusion. The proposed13:15 geometry384 finish never became an actual queued
   successor. EXP105 was a separately authorized frozen follow-up, not bypassing
   EXP101's failed gate.
4. Full4h horizons, separate topology/optimizer seeds, frozen source validators,
   complete1024 pools, selected16 bytes and actual terminal accounting improved
   evidence quality. Historical RECORD differences remain unresolved where raw
   installation records were not retained; matching version strings is weaker.
5. More allotted GPU time does not automatically supply more useful signal.
   Both sparse surrogate pilots finished in502 total GPU-seconds; enlarging them
   without a measured hypothesis would not repair the failed predictive gate.
6. Schedule arithmetic matters: five8h confirmation pairs on two lanes require
   three waves,24 elapsed science hours plus setup/queue, not20 elapsed hours.
   Friday08:00 readiness has a tight critical path if we first invent a new method.

## Sources and scope boundaries

- Six-perspective synthesis, evidence ledger and experiment sequence in
  `docs/research/2026-09-07-six-perspectives/`.
- `docs/research/2026-09-08-retrospective-and-day-plan.md` and
  `2026-09-08-evening-review-and-night-plan.md` record intermediate reasoning.
- `2026-09-08-originality-boundary.md` and `2026-09-08-contribution-hypothesis.md`
  record the corrected authorship/contribution interpretation.
- Reports in `research_artifact/evidence/reports/`: EXP096 terminal paired
  decision, EXP097 terminal380, EXP098 terminal paired decision, EXP100 scaling
  physics terminal, EXP101 paired terminal, EXP102 morning review, EXP105 paired
  results (all September8–9). These link exact retained local raw and archives.
- Fresh EXP105 verification: `run_data/exp105/paired-endpoints-20260909-1739-terminal.json`.
- Earlier EXP051,065,075/076,080,082–091 were considered as background here.
  The successor task should review them in its requested all-experiment review;
  this document does not claim they were newly run or fully reaudited here.
