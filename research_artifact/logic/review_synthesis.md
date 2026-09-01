# Independent review synthesis updated through EXP-076

Date: 2026-09-01

Three independent personas reviewed the completed campaign: a senior statistical
machine-learning researcher, a photonic inverse-design postdoc, and a
reproducibility/ML-systems researcher. This record distinguishes consensus from
interpretation and preserves the issues that the short report cannot fully explain.

The EXP-049--053 closeout was then checked against that review. It confirmed the
selective-rescue interpretation while changing the submission decision: the exact
archive20/archive60 candidate now has a passing ten-topology comparison against
Adam, and a shared-prefix fork isolates optimizer-state reset as a small,
consistent action on four additional topologies.

An author synthesis then added four explicit lenses: physics/inverse design,
statistical ML and meta-learning, scientific reproducibility, and low-level
systems engineering. It reviewed the completed initialization branch through
EXP-062 and the evidence architecture used for EXP-063--067.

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
6. **Endpoint imitation is not the downstream objective.** EXP-059/060 showed
   reproducible topology-disjoint endpoint signal, while EXP-062 failed breadth
   and harm gates under Adam. Static endpoint MAE cannot promote an initializer.
7. **Meta-learning should target a decision at shared optimizer state.** The
   reusable unit is a topology/trajectory/action/outcome label, not another
   coordinate prior. EXP-061 proved the old six labels insufficient.
8. **Lifecycle and provenance are part of scientific validity.** Compatibility,
   source identity, strict clocks, raw persistence, and exact cleanup are evidence
   gates rather than operational decoration.
9. **EXP-065 closes the uniform-action lane but opens a data lane.** Two rescue
   wins, two archive wins, and one tie show heterogeneous action value. Five valid
   labels are new information, not permission to fit a controller.
10. **The sign convention is load-bearing.** Raw positive cosine is ascent-like;
    `descent_alignment = -raw_cosine`; the geometry is the last evaluated
    gradient/update leading into the fork.
11. **EXP-067 is a hypothesis artifact.** The zero threshold separates the five
    development rows only posthoc and requires frozen testing on fresh topologies.
12. **Parallel throughput is real but insufficient.** EXP-075 delivered at least
    `2.185915x` evaluations across all seven paired comparisons, yet one primary
    pair regressed by `+1.539675`; throughput cannot override bounded harm.
13. **Recorded identity does not imply repeat determinism.** The exact same-pod
    repeat reversed its pair sign and exceeded both within-arm spread bounds.
    This proves material run variability without identifying a specific kernel.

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
| Is fixed 80% broadly better than fixed 60%? | EXP-049 | No promotion; 3/5 wins despite favorable mean. |
| Does the exact candidate beat Adam at 20 minutes? | EXP-051 | Yes on the frozen mean/bootstrap gate; 6/10 wins. |
| Does one state reset help after a shared prefix? | EXP-052/053 | Current reset 4/4; archive reset 3/4 with larger rescue. |
| Should the exact incumbent use current reset at 60%? | EXP-054 | No promotion: 1/5 wins, positive mean delta, excessive regression; evidence caveat applies. |
| Can descent alignment select archive versus continuation? | EXP-055 | No promotion: archive won 5/6, but the frozen selector was correct only 3/6 and trailed always archive. |
| Does typed donor transfer improve the retained optimizer? | EXP-056 | No: 1/5 wins and worse paired mean. |
| Does richer topology context beat role-only endpoint prediction? | EXP-057/058 | No under the frozen topology-disjoint screens. |
| Is a robust endpoint prior sufficient as initialization? | EXP-059/060/062 | No: CPU proxy gates passed, but downstream breadth and harm gates failed. |
| Can the old action labels train a selector? | EXP-061 | No: six pairs and one minority-action win were insufficient. |
| Does either EXP-065 action work uniformly? | EXP-065 | No: rescue and archive each won twice and one topology tied; worst rescue harm was `+2.166648`. |
| Is the zero-cosine separator validated? | EXP-067 | No: it is a zero-evaluation posthoc freeze for fresh-topology falsification. |
| Does parallel-8 survive a replicated fresh-topology gate? | EXP-075 | No: robustness and throughput passed, but worst harm and exact-repeat consistency failed. |
| Is same-state same-pod execution numerically stable enough for a single-row effect? | EXP-075 | No: pair delta reversed and within-arm loss spreads were 2.963545 and 1.186710. |
| Did EXP-076 reproduce public NAAdam or test smaller populations? | EXP-076 | No: dependency setup failed before runtime binding or any Objective evaluation. |

## New quantitative synthesis

EXP-051 candidate mean was `1.577190` versus `2.492913` for paired Adam, a
36.7% reduction and paired mean delta `-0.915723`. Its median paired delta was
`-0.148931`, and the frozen one-sided bootstrap upper 95% bound was `-0.118168`.
The candidate won 5/6 cases where Adam loss exceeded two but only 1/4 easier
cases. This is objective-aligned evidence because the competition scores a mean,
but it also exposes controller risk.

Across the four EXP-052/053 forks, continuation mean was `1.004765`, current-point
state-reset mean `0.828803`, and archive-reset mean `0.666395`. Current reset
improved all four with mean delta `-0.175962`; archive reset improved three with
mean delta `-0.338370` and maximum regression `+0.005544`. The sample is too
narrow to fit a selector from absolute loss.

Across the six strict EXP-055 exact-prefix forks, archive reanchor mean was
`1.257049` versus `1.816131` for continuation. Archive won 5/6, but seed 159
favored continuation by `0.019244`, confirming that action value is not perfectly
uniform. The prospective descent-alignment selector was correct only 3/6 and had
mean regret `0.059818`; a one-feature threshold is therefore rejected for
promotion even though conditional control remains a valid research question.

EXP-062 candidate-control deltas were `+3.361586`, `+1.271628`, `+1.128900`,
`-3.697294`, and `-3.248384`. The favorable mean `-0.236713` came from two
large rescues while three topologies regressed. This rejected the exact static
confidence-gated role prior, not all topology information or meta-learning.

EXP-065 rescue-minus-archive deltas were `+0.000268`, `-3.286966`,
`+2.166648`, `-0.258454`, and `0.000000`. Rescue and archive each won two of
five independent topology pairs and one tied. Mean delta was `-0.275701`, but
the `+2.166648` worst rescue regression closed the uniform lane. The selector-data
lane opened because each action won twice; this remains only five topology labels,
with zero trained controllers. Raw positive cosine happened to separate these
development labels at zero, but that threshold was chosen posthoc.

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
- Keep measured EXP-065 outcomes distinct from the EXP-067 hypothesis. A
  deterministic preregistration with zero evaluations prevents threshold drift;
  it does not convert development separation into validation.
- Bind evaluator/runtime/package/GPU identity prospectively, but also measure
  same-state repeats. Fingerprints localize the execution boundary; they do not
  establish exact accelerator numerics.

## Final first-round sequence

EXP-054 executed the bounded five-topology contrast and current reset failed all
three numerical promotion conditions. Archive20/archive60 was retained and the
audited ZIP was uploaded as Codabench submission 48. The gate carries an evidence
caveat: parameter generation preceded logging, clock order/full row identity were
not mechanically checked by the summarizer, and fork arrays were not synchronized
locally. These defects prevent describing EXP-054 as fully strict-clock evidence;
they do not reverse its failed numerical promotion or the independent EXP-051
selection of the submitted archive policy.

EXP-055 subsequently executed the strict common-state archive-versus-continuation
fork on six fresh topologies. It preserved submission 48: always archive had the
best observed policy mean, while the frozen selector failed to improve it. These
short-tail labels are descriptive and do not estimate organizer four-hour scores.

EXP-056--062 then closed unconditional static endpoint-imitation initialization.
EXP-063 audited an earlier-fingerprint version of the paired-action protocol;
EXP-064 completed compatibility preflight under the final EXP-065 fingerprint,
and EXP-065 acquired five source- and fork-fingerprinted labels.
EXP-066 remained unrun. EXP-067 froze the simplest zero-threshold rule with zero
Objective evaluations, archive fallback, and no promotion authority. Frozen fresh-
topology testing is the next scientific falsifier; resource choice, seeds, and
launch authorization remain separate human decisions. Submission 48 is unchanged.

Round 2 then screened parallel Adam. EXP-072 was positive on two diagnostic
topologies, while EXP-074R exposed identity-matched control divergence and rejected
parallel-16 on harm. EXP-075 bound one exact runtime/evaluator and completed six
fresh primary pairs plus a same-state repeat. Four primary wins, favorable median
and mean deltas, and `2.185915x` minimum throughput passed the robust/throughput
checks. Worst harm `+1.539675`, repeat sign reversal, and excessive within-arm
spreads failed the remaining checks. The frozen decision stops the parallel-8
family without a long run, scaling experiment, or submission change.

EXP-076 then froze the official public-recipe comparison before population
sizing, but stopped in the first remote setup task. Its durable failure proves
zero scientific output, not optimizer failure. Any retry must first preserve
interpreter/resolver diagnostics and clear the unchanged zero-evaluation
runtime/evaluator identity gate.

The literature supports observable restart signals in accelerated methods and
explicit perturb/local-search/acceptance cycles in basin hopping. It does not
support a universal tail fraction or validate this Adam/archive selector. The
failed EXP-045 trigger must not be revived by analogy.
