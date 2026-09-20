# All-history decision synthesis, September19

Planning evidence, not a new experiment result. [STATUS](../../STATUS.md)
supersedes historical operational claims; frozen raw results outrank this summary.
Read with the [literature review](2026-09-19-literature-review.md),
[mechanism specification](2026-09-19-correlated-proposals.md) and
[48h proposal](2026-09-19-48h-proposal.md).

## What changed the decision

The strongest demonstrated intervention was adopting the complete attributed
public recipe, not inventing a replacement optimizer. Later improvements over
our submission do not consistently improve on that native reference. Preserve
native N as the primary comparator, uploaded213 as S, and fixed refinement as R.
Lower **signed**, equal-topology mean best-feasible loss is the objective;
negative values are good, not an error or distance from zero.

The next inexpensive unresolved question is whether a structured initial proposal
distribution can improve N without spending extra simulator evaluations or
changing its optimizer. This is a hypothesis, not an established donor mechanism.
EXP103's joint-donor ablation was never run. A new covariance proposal is not a
retroactive completion of that experiment.

## Complete history map

This map includes numbered gaps and non-results; it does not imply every integer
was a completed experiment. Detailed source limitations remain in the linked
inventories and [September13 synthesis](2026-09-13-all-history-synthesis.md).

| IDs | Evidence and consequence |
|---|---|
|001–020|Early proxy, schedule and Adan gains reversed at longer horizons.019 L-BFGS incomplete, not a clean negative;020 projection/snap failed.|
|021–033|Feasible-only line search lost all three comparisons;022 fusion delivered only roughly1.5–1.7% throughput.030B gauge was valid without endpoint gain;032 low-rank intervention was almost identity.|
|034–040|Early donor gains did not survive charged-time comparisons;038 unrun. Transplant quality and target evaluation cost must be separated.|
|041–051|Archive/reset search improved over Adam;051 ten-case20min means1.577190 versus2.492913, six wins, supported submission48. This was not a comparison with the later complete native recipe.050 unrun.|
|052–062|Common-state reset positives did not predict054 actual-prefix benefit;055 selector failed. Static-prior predictiveness was not downstream utility;062 mean benefit hid severe harms. Executed056–062 source bytes were not preserved.|
|063–068|063 audited earlier fingerprints, not065.065 five pairs split two rescue/two archive/one tie.066 unrun;067 post-hoc rule lacked fresh validation;068 synthetic preflight was not policy evidence.|
|069–077|069 clock conservation failed;070 CMA timeout is not algorithm rejection;071 unrun.072 short p8 win lacked clean transport,073/074 infrastructure issues,074R/075 repeat reversals and harm.076 setup failure;076R RNA-Adam was not the complete public recipe.077 prospective only.|
|078–082|Static/90sec probes misranked rescue;240sec probes worked on two reused cases, not universally.081/083 showed numerical repeat differences.082 BFGS relay lost all three4h comparisons: self-improvement was not comparative gain.|
|083–091|084 incomplete accounting;085 memory-confounded/cancelled,085R width throughput plateau.086 annealed noise harmed;087 unrun;088 branch win reversed fresh in089.090 adaptive allocation lost both;091 wider starts lost with archive-collapse confounding.|
|092–095|Complete public-native reproduction beat48 on all six377–382 cases: means0.275398 versus1.358453. Most of the advantage was inherited and must be attributed.|
|096–105|No-decay096 lost;097/098 merit selection reversed under repeats.099/100 physical-surrogate proposals failed despite useful bounded scaling predictions.101/104/105 logit diversity failed the full gate;102 baseline only;103 intact-versus-column-scrambled donors unrun.|
|106–114|106 reset-age mechanism passed;107 all-reset mean harmed by0.003207.109 mixed clocks beat native on two cases by mean0.030880, despite trailing both at1h.112 beat48 on a different fresh panel and became213.110/111 deferred;113 survivor history failed;114 two-hour prefix only.|
|115–119|No dedicated115 result established.116 zero-evaluation identity gate failed;116R two prefixes are not a clean full campaign.117/119 superseded unlaunched.118R fixed64×24 refinement beat213 on397/399, mean delta−0.060909; one win was only about0.00166.|
|120|Public R mean0.217568 versus released rank4 mean0.179759, an unmatched hardware/artifact comparison. Six wins did not offset large3/8/10 deficits. Deep64 approximately tied at short horizon; wide128 harmed.|
|121|Equal1536-point selected allocation passed mechanics but failed45min selection: C−R=+0.004169, C−uniform=−0.003174, missing−0.01. No candidate4h arm. R comparisons used different N/S panels;402 repeated R endpoints differed0.466881.|
|122|Native-clock refinement F lost to N and R on405/406 despite beating S. Four-method means: F0.078731,R0.035029,N−0.002461,S0.217032.407 unlaunched. Selected numeric arrays explain tiny first-update differences, not endpoint causality.|
|123|Halving refinement LR reduced a perturbation-response diagnostic but failed full408/409 means against all three controls.410 unlaunched. Completed normally, not an infrastructure failure.|

Inventory sources: [001–062](2026-09-09-retrospective-001-062.md),
[063–091](2026-09-09-retrospective-063-091.md),
[092–105](2026-09-09-retrospective-092-105.md).
Later source-bound decisions: [121 context](2026-09-15-exp121-context-and-exp122.md),
[122 numerical review](2026-09-17-exp122-numerical-review.md),
[September19 retrospective](2026-09-19-thread-retrospective.md).
The legacy73-node normalized catalog and PAPER are not complete through123.

## Latest receipt: precise scope

Read local `run_data/exp123/compact-20260919-092652.json`; its current SHA256 is
`7994e41a2b5d0e5e3a28ba7191a3f5bdb8e301e2cdda6e7bc655ba7f33611578`.
It reports science2889068 completed0:0 after133691seconds on two GPUs,
74.272778allocatedGPUh, ending September18 13:09:19UTC. This is a retained
receipt review, not a fresh scheduler query, independent raw validation or debit.

| Topology | D, all four repeats | N, both repeats | R | S213 |
|---|---:|---:|---:|---:|
|408|0.1993317094|0.1220784868|0.1632344880|0.1621905991|
|409|−0.4810545770|−0.4705552598|−0.4580508361|−0.4859802671|
|Equal-topology mean|−0.1408614338|−0.1742383865|−0.1474081741|−0.1618948340|

D−N=+0.0333769527; D−R=+0.0065467402; D−S=+0.0210334002.
Do not select the favorable409 result or the initially narrow D repeat spread.
R/S are single runs per topology: their stability was not measured symmetrically.

## Retrospective: avoid the next repetitive loop

1. **Inherited method versus contribution:** native reproduction changed the
   baseline far more than optimizer substitutions. An improvement over213 alone
   is insufficient for a new scientific claim.
2. **Mechanism versus endpoint:** successful sensitivity, prediction, equal-work
   and short-prefix checks repeatedly failed to deliver four-hour value.
3. **Geometry versus physical function:** logit spread is not basin diversity;
   the native source already contains optional power-descriptor selection. Merely
   enabling an existing flag is an ablation, not an invented algorithm.
4. **Randomness versus numerical trajectories:** tiny floating-point differences
   can amplify, but byte inequality does not establish a serious numeric defect.
   Repeat N and candidate equally; do not explain all loss variation by counts.
5. **Cost versus popularity:** exact batched JAX gradients change the economics
   of surrogate and gradient-free literature. Charge learning and target setup.
6. **Failure taxonomy:** distinguish a failed scientific gate, an unrun proposal,
   incomplete source evidence and transport/setup failure. None licenses a
   universal rejection of its method family.

## Remaining obligations and recommendation

Submission213 remains unchanged; no qualified successor ZIP, verified Round2
official score or H100 transfer is established here. EXP118/120/121/122/123 local
raw/array/accounting closure remains separate and pending. Retain frozen roots
and reservations; do not treat this review as closure or new cloud authority.

Recommend a bounded **native plus donor-correlated initial jitter** test, after
CPU/source admission and separate campaign approval. Keep learned solver-guided
proposals as a serious longer-term alternative, not a rushed48h training detour.
Stop on a failed gate rather than spending the remaining allowance on siblings.
