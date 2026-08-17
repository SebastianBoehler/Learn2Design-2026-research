# Independent review synthesis after EXP-048

Date: 2026-08-17

Three independent personas reviewed the completed campaign: a senior statistical
machine-learning researcher, a photonic inverse-design postdoc, and a
reproducibility/ML-systems researcher. This record distinguishes consensus from
interpretation and preserves the issues that the short report cannot fully explain.

## Consensus findings

1. **The problem has narrowed to conditional basin management.** Adam 0.2 remains
   the local refiner. The open questions are whether to restore the feasible
   archive, when to restore it, and whether logged trajectory evidence predicts a
   beneficial intervention. There is no evidence yet for adding a generator,
   surrogate, or multi-optimizer portfolio.
2. **Archive restore is a selective rescue, not a uniform improvement.** EXP-047
   improved the arithmetic mean but won only 5/10. Seeds 113 and 116 supplied
   92.8% of aggregate improvement; removing the two largest rescues leaves mean
   delta about `-0.069`, and removing the three largest makes it positive.
3. **EXP-048 favors delay more than trigger intelligence.** Seed 123 had already
   reached its final best before the 80% trigger; seed 124 won using the 80%
   fallback; the early 55% trigger on seed 125 lost. The result does not establish
   that plateau/feasibility evidence selected the right time.
4. **Feasibility density is diagnostic, not the score.** Rare arrival at a much
   better feasible basin can dominate many infeasible evaluations. The archive is
   within-topology safety memory, not a cross-topology prior or a score improvement
   by itself.
5. **Small frozen gates are engineering decisions, not hypothesis tests.** A 2/3
   rule is useful for pruning but cannot support conventional significance claims,
   and repeated adaptive gates do not gain familywise error control from
   preregistration alone.

## Verified provenance qualification

The EXP-048 preregistration says the source was frozen before paid arms. A paid
seed-123 fixed row instead completed under fingerprint `82f775f8...`; source and
tests then changed, fingerprint `56279fea...` was frozen, and the arm was rerun.
The final six rows are internally valid, but the earlier source bytes were not
preserved in the research snapshot and the execution journal omitted this event.

The earlier fixed loss was `2.1711989979`, versus `4.1589642036` in the final
rerun. Substituting the earlier value produces paired deltas
`[-0.819491, -0.505941, +0.840437]`: still 2/3 wins, but mean delta `-0.161665`
rather than `-0.824254`. EXP-048 therefore remains directional preliminary
evidence, not a prospective effect estimate.

## Interpretation by mechanism

| Question | Evidence | Calibrated conclusion |
|---|---|---|
| Do resets ever change the outcome? | EXP-041 | Yes, materially, on its tested topologies. |
| Is fewer/more reset count monotonically better? | EXP-043/044 | No. One and three resets both reversed by topology. |
| Does a current-point event moment reset work? | EXP-045 | No for that timing-action bundle (0/3). |
| Does archive copy matter at a fixed time? | EXP-046/047 | It can rescue failures, but breadth was only 5/10. |
| Does the EXP-048 selector identify a good early time? | EXP-048 | Not shown; the sole early trigger lost. |
| Is 80% better than 60%? | Suggested EXP-049 | Plausible and not yet isolated. |

## Process lessons

- Preserve every paid row, source fingerprint, and reason for invalidation in the
  immutable artifact. Never describe a post-paid refreeze as prospectively frozen.
- Use independent wall-clock A/B arms for end-to-end policy estimates, but use
  common-state suffix forks when attributing a change to one reset decision.
- Report mean, median, win rate, trimmed/leave-largest-out means, and maximum harm.
  The official score is the mean, but the other statistics reveal rescue
  concentration and controller risk.
- Separate organizer-example clock interpretation in early experiments from the
  stricter post-start construction used from EXP-045 onward.
- The artifact validator currently proves package/hash integrity and pointer
  consistency, not full scientific replay. Do not describe it as recomputing every
  gate or table.

## Smallest next sequence

1. Compare fixed 80% versus fixed 60% on five fresh 600-second paired topologies,
   with the identical 20% action and identical archive-copy/full-Adam second action.
2. If late timing wins, compare the unchanged dynamic selector against fixed 80%
   on five new pairs. Count selector value only on genuine pre-80% activations.
3. Before another schedule change, use common-state suffix forks around 55%, 60%,
   and 80% to distinguish action effect from ordinary wall-clock trajectory noise.
4. Then perform a strict-clock ten-topology comparison against plain Adam at 1,200
   seconds. Long-horizon transfer comes only after breadth.

The literature supports observable restart signals in accelerated methods,
basin-sensitive local refinement in photonic inverse design, and global--local
portfolios. It does not validate this particular Adam/archive selector. That claim
must come from the controlled experiments above.
