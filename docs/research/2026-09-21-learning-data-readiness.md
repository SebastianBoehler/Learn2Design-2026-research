# Round 3 learning data readiness

Read-only metadata audit; no model training or Objective evaluations. Reproducible
script and raw inventory: `run_data/round3-redesign/inventory.py` and
`run_data/round3-redesign/donor-inventory.json`. Public dataset SHA256:
`149f6aac17aff2e33750b4e1b6cebd3cef1c39d47ae49a3a7ed77315cb7838a7`.

The 29,650 endpoint rows contain 29,650 distinct IDs and 12,437 exact topology
strings. Median examples per exact topology is one, while the largest group has
2,878 rows. All losses are finite; 823 are negative. There are 2,171 declared
initialization links, all resolving to retained parents. The largest lineage
contains509 rows. Joining declared lineage and exact topology groups leaves
12,437 groups. Canonical graph equivalence remains to be audited: these counts
are not a count of independent tasks or a ready-made train/test split.

This changes the modeling choice. A large per-topology model is poorly supported
for most groups, and a random row split would let a few heavily represented
families dominate validation. Share parameters across component roles and graph
structure; weight groups deliberately. Fit preprocessing on training groups only.
Freeze exclusions for all existing development/confirmation cases and their
canonical equivalents before fitting. Report performance by topology and size,
including donor-sparse cases, rather than just an aggregate row error.

The file holds bounded parameters, endpoint losses, powers and sensitivities.
It does not contain the full solver states, tested alternative actions, and
remaining-budget outcomes needed to learn when to switch algorithms or replace
a chain. Saved powers/sensitivities are instance-specific training observations;
they cannot be treated as free target information at inference. Do not turn
endpoint prediction accuracy into a claimed search improvement.

## Proposed architecture after the current bounded experiment

1. Learn a compact, multimodal distribution over useful parameter regions,
   conditioned on public topology/component roles. Preserve the native donor
   proposals as a measured control. Start with a simple conditional density model;
   add flow/diffusion complexity only if simpler proposals fail a relevant test.
2. Evaluate a diverse proposed batch through the supplied Objective after logging
   starts. Charge proposal generation, evaluations and selection to the same
   four-hour clock. Select an archive of promising, distinct regions.
3. Refine with the complete native Adam process first. The ongoing CMA-ES study
   tests whether adapting distributions from target fitness adds useful regions
   beyond equal additional random proposal work. It does not establish learned
   proposal value or validate a continuous search controller.
4. Later collect state/action/outcome records for an allocation policy: continue,
   restart from archive, propose a new basin, or use a separately validated local
   solver. Record counterfactual matched continuations, optimizer memory, budget,
   actual time costs and final feasible improvement. Mere stagnation labels are
   insufficient: the stalled-chain pilot activated but did not justify expansion.

First offline deliverable: canonical topology/lineage grouping, train-only
normalization and a held-out proposal sampler. First scientific admission check:
proposal coverage and downstream exact-refinement utility against complete native
and equal-work controls, with all runtime costs included. Model-fit metrics alone
cannot admit a four-hour campaign. No training or further GPU campaign is
scheduled by this note; the current48GPU-hour authorization is already reserved
for the six-lane batch and its prospective conditional two-lane follow-up.
