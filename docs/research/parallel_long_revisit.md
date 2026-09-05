# Parallel search revisit and public refresh — September 5, 2026

The user requested reconsidering longer runs and different population sizes after
retiring the cumulative GPU-hour ceiling. This opens a new prospective campaign;
it does not change EXP-075's frozen rejection or any deployed experiment.

## Why the four-hour question remains open

EXP-075 used600-second arms. Parallel8 won4/6 primary pairs, mean delta
-0.636427, median-1.027345, but worst harm+1.539675 and a repeated pair reversed
from-2.346304 to+1.803951. Those six primary pairs represented three topologies,
two optimizer seeds each. The historical gate correctly rejected promotion.
EXP-083 later showed numerical divergence in control runs at identical inputs;
it explains why repeatability needs care, not why parallel8 necessarily wins.

Parallel8 delivered about2.2x total evaluations, about0.275x single-chain depth
per member under even allocation. Eight starts compete for finite refinement
time. A10-minute rejection cannot establish four-hour failure. Conversely,
more time does not guarantee success. EXP-074R's lone parallel16 comparison
added only1.106x total evaluations over8 while worsening loss by1.069244.
No valid parallel32 result exists. Do not infer population scaling is monotonic.

## Current profile and prospective four-hour campaign

The user's follow-up hypothesis is that longer refinement will improve parallel
search, followed by combining it with the archive reset method. The historical
parallel implementation already contains that combination: at 20% and 60% of
the shared scored clock, each chain with a finite feasible archive returns to
its own best parameters and clears both Adam moments and its step counter.
Chains without an archive remain unchanged. It does not collapse all chains
onto the global winner. At four hours these events occur at 48 and 144 minutes.

Keep those semantics fixed in the first long comparison. This tests whether
parallel search with our existing resets benefits from the full runtime.
If promising, a subsequent matched ablation can isolate reset benefit by
comparing the selected population with and without resets. Per-chain adaptive
reset timing or transfer from another chain's winner would be new mechanisms,
requiring separate comparisons; neither is assumed beneficial here.

1. Profile n=1/2/4/8/16 on the target A100 using two development topologies,
   EXP085 is running eight minutes per configuration (80 science minutes total),
   within a two-hour allocation including setup. Record total and per-chain
   evaluations, setup/compilation and valid clock behavior; no peak-memory claim.
   This is a hardware/depth check, not a loss-selection tournament. No n32 yet.
2. Subject to runtime feasibility, compare exact control, parallel4 and parallel8
   on two fresh development topologies for four hours each:24 science GPU-hours.
   Use one frozen parallel implementation, changing only population size between
   parallel arms. Nest initial populations and match the first control start;
   keep optimizer/proposal seeds separate and rotate arm order. Preserve common
   best-feasible archives and all traces. Do not add corpus transfer, a new restart
   rule or curvature in the same comparison.
3. Read one-, two- and four-hour checkpoints from the same runs. Compare time
   curves, per-chain progress, final paired losses and worst harm. Two topologies
   are a diagnostic, not confirmation. Do not promote from them; freeze a single
   candidate before the untouched five-pair confirmation campaign.

The user subsequently clarified one GPU by default, with second-GPU overlap
limited to short jobs capped at two hours including setup. EXP085 uses80science minutes to
leave setup/compilation room inside that complete allocation.
The24-hour diagnostic must use the default single GPU after EXP082 finishes.
Its concrete prospective matrix is in `parallel_four_hour_protocol.md`.
Do not chain short overlaps into a sustained second lane.

Run only after a permitted GPU slot opens, exact protocol/source/seed/runtime checks pass,
and queue plus execution plus analysis fit before candidate freeze. Individual
job caps and two-GPU concurrency remain. Selective member recycling is a separate
future mechanism; do not confound it with population size in this first revisit.

## Public refresh scope and observations

Read-only GitHub repository search, official fork listing, recent commit history,
public submission source and targeted web/arXiv searches completed September5.
Private uploaded ZIPs are not visible through public repositories. Push timestamps
alone do not establish a new algorithm or submission.

- Official repository HEAD0e204134508073a1202aaca3cf0c7c5101e10d2b, September3:
  README detail removal. September2 commit5c4a0ab records Round1 evaluation;
  September1 commit39c3372 updates environment details. No new optimizer method
  identified in these updates. Source:
  https://github.com/artificial-scientist-lab/Learn2Design-2026/commits/main/
- Imbernoulli fork HEAD8a9fa0f41bc922d88beeb007c6ac232a26eb4651, August23.
  Public submission still uses the richer parallel portfolio discussed in the
  August31 forensic review. Latest commit reports that surrogate-guided variants
  were not adopted after mixed two-seed tests; the earlier portfolio stayed.
  This is author-reported development evidence, not independently verified raw
  results or proof of the exact uploaded ZIP. Source:
  https://github.com/Imbernoulli/Learn2Design-2026/commit/8a9fa0f41bc922d88beeb007c6ac232a26eb4651
- YesterdaysLemon default-branch HEADf117bed969a483699c1cb21c8d5a1a8fe3bd3989,
  August27, despite a September2 repository push timestamp. README retains
  patience600/random-start candidate. Coverage initialization reported5/8 wins
  on H100 but missed its7/8 gate; no new promoted method was found. Source:
  https://github.com/YesterdaysLemon/learn2design/blob/f117bed969a483699c1cb21c8d5a1a8fe3bd3989/README.md
- Repository search and official fork list exposed no additional recent public
  competition solution in this bounded search. This is not proof none exists.
- Targeted Learn2Design/Differometor and2026 optical/multi-start searches did not
  identify a newly published directly applicable result that changes this plan.
  A January2026 differentiable waveguide-design paper concerns another optical
  system; its improvements do not validate our optimizer on UIFO:
  https://arxiv.org/abs/2601.04370

The strongest actionable external evidence remains the existing public code:
independent per-member restarts, late trajectory selection and diverse starting
regions. Our current EXP-084 first-group result supports studying start diversity,
but does not establish benefits from true parallel batching or corpus retrieval.
