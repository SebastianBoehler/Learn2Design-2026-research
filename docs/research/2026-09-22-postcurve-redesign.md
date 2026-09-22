# Two redesign hypotheses after the first architecture curves

User steering after this draft: defer the next four-persona review until the
current four-arm schedule is complete and its results are retrieved and verified.
Then explicitly obtain four independent expert reviews: physics/GW PhD
perspective, ML expert, GPU/kernel expert, and theoretical mathematician with
geometry and number-theory expertise. The mathematician should examine the
high-dimensional constrained landscape, curvature, conditioning, saddle points,
boundary behavior and coordinate transformations; connect abstractions to
measurable diagnostics and avoid assuming convexity or unproved guarantees.
All four receive the complete new evidence and prior negative results. This document
is a provisional hypothesis list, not the selected next algorithms. Do not start
those reviews early or infer authorization to launch another GPU campaign.
No heartbeat was re-enabled; the existing no-heartbeat preference remains.

Design discussion, September 22, 2026. Not a frozen protocol or dispatch
instruction. The second architecture arms were still running at the last
observation. First-arm curves/endpoints are locally hash-verified; their complete
raw-array replay remains in progress. No new compute is submitted by this note.

## Evidence and attribution

Primary local evidence:
`run_data/architecture-search/first-results-20260922/loss-curve-comparison.json`,
`comparison.json`, the source-pinned native reference and current algorithm files.

- BASIN424 beats native at30/50/60min, then loses by0.009256 at4h. Its first
  scout replacement occurs at61.86min. Therefore replacements cannot cause its
  earlier lead. Native includes per-step exploration noise; BASIN has no such
  noise between replacements. Reduced disturbance is a plausible explanation,
  not an established cause: implementations, trajectories and runtime differ.
- Fixed423 starts worse but ends0.563193 below native with the same Adam
  refinement recipe. This establishes a large effect of that proposal policy
  on this case. A more useful attraction region is plausible, but the winning
  ancestor and dynamics must be reconstructed before claiming the mechanism.
- QN423 reaches its final best at21.73min, despite subsequent curvature and
  restart activation. It uses8 rather than16 chains and logit coordinates;
  62540 of118780 actual post-screen evaluations are padding duplicates.
  This is an evaluation-count overhead, not a measurement of wasted GPU-time
  percentage. It does not prove that second-order optimization is ineffective.
- Current loss, improvement slope, discovery probability, local refinement and
  implementation throughput are different quantities. The curves alone cannot
  identify the counterfactual benefit of switching an individual trajectory.

## Proposal A: population basin hopping with refinement-based admission

Question: can global search identify useful regions by what they become after
refinement, rather than their raw sampled losses?

The outer algorithm operates on an archive of partially refined solutions.
Generate a batched cohort from both independent starts and perturbations of
archived solutions. Refine each trial for a fixed, explicitly charged tranche
before evaluating its admission to the persistent search population. Preserve
optimizer state for continuing trials. Keep a protected exploration allocation
and long-lived trajectories, so poor short prefixes do not eliminate all late
bloomers. Archive all feasible improvements, even from rejected trials.

Use a frozen local refiner initially: the central new mechanism is the outer
search/admission process. Exploration occurs through distinct moves followed by
refinement, rather than noise at every local gradient step. This differs from
current BASIN's two clock-triggered worst-scout replacements: proposed moves
are refined and compared before displacing persistent trajectories.

Population size, tranche duration, independent-start fraction, archive diversity
rule and final refinement reserve require explicit preregistration. Do not tune
those choices on the eventual test-case outcomes. The finite-budget version is
inspired by basin hopping, not exact minimization or a claim of global convergence.

Matched-cost decisive ablation: refine the same trial cohorts for the same
budget, then select continuation identities using either original raw fitness
or post-refinement fitness. This isolates admission information from extra
refinement work. Longer protected trajectories are necessary because earlier
fixed423 gains arrived only after one hour. If refined ranking adds no value,
the motivating admission hypothesis has not earned more complexity.

Risk: short refinement may still misrank long-term utility; excessive scouting
can consume the time needed by eventual winners.

## Proposal B: batched bounded subspace trust-region search

Question: does the present coordinate geometry and expensive line-search
organization obstruct useful local movement?

Work in normalized bounded coordinates using documented Objective bounds and
space controls; apply the exact chain rule to public gradients. Preserve tied
parameters and original loss/feasibility semantics. Start from the same
physical candidate population as the controls, not the same numeric vector
interpreted in a different space.

Maintain independent local models for16 persistent regions. Construct small
search subspaces from recent gradients/accepted displacements plus randomized
orthogonal directions. Fit regularized reduced quadratic models from actual
retained values and gradients. Propose bound-feasible trust-region steps;
adjust each radius using actual versus predicted decrease. Rejected steps keep
the accepted state unchanged. Batch independent region proposals into useful
fixed-shape calls; record all real evaluations and costs. No Adam moments,
mandatory full Hessian, private simulator matrices or aux-constraint gradients
are assumed. No guarantee from the cited unconstrained analysis is inherited.

Freeze restart/allocation rules separately from this local solver so population
size does not silently explain the comparison. Model quality is measured by
predicted/actual agreement, accepted progress, feasibility and progress per
scored second, not merely by curvature activation.

Decisive later ablations: geometry at matched solver/population, and reduced
curvature versus a first-order trust-region model at matched geometry. A small
factorial design is needed to distinguish coordinate and model interactions;
one four-hour whole-policy arm cannot identify both effects.

Risk: raw range normalization can be poorly conditioned for wide physical
ranges; projected boundaries and feasibility kinks can defeat a local quadratic
model. Fit/solve/evaluation overhead must all be charged. These are measurable
risks, not reasons to silently insert alternative solvers.

## Attribution checks and next decision

Before choosing numeric protocols, finish the existing opposite-topology arms
and raw lineage audit. Examine which parents produced new incumbents, diversity,
accepted physical displacement, transformed/physical gradient norms, feasibility,
line-search padding and actual call timings. Local replay cannot prove missing
counterfactual outcomes.

Useful narrow contrasts are native with/without per-step noise (all else fixed),
post-refinement versus raw admission at equal work, and coordinate/model ablations
for trust-region search. Whole-policy trials and these attribution trials are
separate experiments; do not squeeze all of them into four runs and claim
component causality.

A proposed next full-policy comparison is two algorithms on two common reused
cases with verified native controls. Compare against native and the best existing
same-case method, including fixed423. Record20/30/50min curves and time-to-target,
with four-hour feasible loss still primary. Freeze per-case harm and mean-gain
criteria before launch. Any promising development result then needs independent
seeds and untouched topology confirmation. The current schedule is unchanged.

## Meta-learning extension

The useful learned target is additional feasible improvement after a specified
amount of future refinement, conditioned on trajectory, topology features and
remaining budget. It is not raw candidate loss. Prior negative selector/static
initializer studies remain relevant: a new model name is not a new mechanism.
Existing logs provide censored, policy-selected trajectories, not labels for
untried continuations. Audit label coverage and obtain matched continuation labels
before training a selector. Split by topology, not by points from the same run;
protect exploration when uncertainty is high. The two initial proposals above
are untrained algorithms; learned admission/allocation is a later explicit test.

## Primary-source grounding

- Wales and Doye, basin hopping: evaluate movement through local refinement.
  https://arxiv.org/abs/cond-mat/9803344
- Cartis, Fowkes and Shao, randomized subspace methods with trust-region or
  regularization safeguards: https://arxiv.org/abs/2211.09873
- Eriksson et al., TuRBO: multiple local models and global allocation.
  https://proceedings.neurips.cc/paper/2019/hash/6c990b7aca7bc7058f5e98ea909e924b-Abstract.html

These mechanisms motivate designs; results on other objectives do not predict
performance on this constrained interferometer or the hidden competition panel.
