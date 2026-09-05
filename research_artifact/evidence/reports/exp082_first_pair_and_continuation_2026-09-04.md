# EXP-082 first pair and authorized continuation

Observed 2026-09-04, approximately 21:23–21:30 CEST. Campaign remains live.

## Verified state

After the user refreshed MFA, exact Galvani science job `2847257` was RUNNING
on `galvani-cn214`, account `gehler`, user `gfh527`, with `Restarts=0`.
Probe `2847254` remained COMPLETED, exit `0:0`. The existing 30-minute
`complete-exp-082-e1-on-galvani` heartbeat transferred to the current task.
No submission, cancellation, or remote cleanup occurred.

The first complete pair was fetched to
`run_data/exp082/mlcloud/exp082-e1-20260904-183437-66be56ae/science-evidence/raw/short/exp082-short-t323-o82101-r0/`.
Its remote and local SHA-256 both equal
`99aafdf4b0a8b2431ad6c58888894e8226ffc7afa8ac0f0b64d08c78b62cd121`.
The pair's three referenced raw files also match their recorded SHA-256.
The new offline `lab.analysis.exp082` check independently reconstructs every
finite feasible incumbent, verifies the seeded base/fork against the probe,
checks clock ordering/budget and evaluation counts, and recomputes the pair delta.
It does not authorize campaign cleanup or replace the frozen aggregation rules.

| Measurement | Shared prefix | Adam tail | BFGS then Adam tail |
|---|---:|---:|---:|
| Best feasible loss | 1.459793337456388 | 0.9188327633909361 | 0.8179140427280505 |
| First time attaining best, scored seconds | 1175.129 | 2377.756 | 1102.023 |
| Evaluations | 3215 | 6438 | 6432 |
| Feasible evaluations | 572 | 5810 | 5418 |

Tail clocks start at the shared archive; they exclude the prefix. The paired
delta is `-0.10091872066288565`. BFGS itself made 65 evaluations in 24.353
scored seconds and improved the archive to `1.415596270734964`. SciPy reported
precision loss (status 2); the guarded Adam continuation completed. Most of the
final improvement happened after that handoff. One pair cannot establish a
reliable mean, optimizer-seed robustness, or a four-hour effect.

All frozen EXP-082 source bytes still match
`66be56aec36fc147cc37e58849a2bab13d21888adc9c654da0fabc8def7dfc1b`.
No deployed or historical source was edited. Ten focused offline trace tests
passed, and the actual fetched pair passed the hash/identity/trace check.
Four-hour validation has not yet been exercised against a real four-hour row.

## Current official metric and frontier

The [official FAQ](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/dfbench/FAQ.md)
was checked live. Sensitivity loss is logarithmic relative to Voyager; roughly
zero is reference-level and negative is better than reference. Feasibility is
still required. This is not normalized AUC. The
[scoring contract](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md)
averages ten hidden-topology best feasible losses over four hours each.

The [live leaderboard](https://submit.learn2design2026.com/competitions/4/#/results-tab)
still shows 43 Round 1 rows, `s_boehler` rank 31, loss `0.885837`, time-to-best
`9886.05`, evaluations `56433.1`, failures `0.0`. The displayed evaluation row
ID is `156`; the submitted artifact remains submission `48`. These identifiers
must not be conflated. Leader `jagarwal` has loss `0.019674`, time-to-best
`4762.53`, evaluations `140135.2`, failures `0.0`. The loss gap is `0.866163`;
ratios of signed log-loss values are not meaningful performance multipliers.
Round 2's results tab explicitly has no submissions on its leaderboard yet.
The portal displays current phase end September 13 at 13:59 CEST; this is not
authorization to replace the submitted artifact.

## Continuation scope and finite resource envelope

The user's current authorization explicitly requests more four-hour reset
experiments and the guide's meta-learning approach on ML Cloud. That supersedes
older research recommendations against more reset timing work; it does not
reopen stopped NAAdam or homogeneous parallel-8 campaigns. The following is a
bounded design envelope, not a source-frozen launch specification. Complete the
scientific implementation, fresh-seed registry check, exact cluster preregistration,
focused tests and operational preflight before any new submission.

1. **Reset mechanism at four hours:** three fresh topology groups, one optimizer
   seed, three arms: exact submission-48 control; archive reanchor plus Adam
   reset at 20/40/60/80%; and Adam-state-only reset at those same times. Add one
   exact repeat of the three-arm group, with the same arm order. Twelve
   four-hour arms use 48 scored GPU-hours. This separates denser scheduling
   from parameter reanchoring. Record every reset's evaluated archive identity,
   clock and evaluation index, including inherited best, without resetting the
   global feasible archive. Counterbalance primary arm order. Report per-topology
   effects, mean/median/worst harm, and repeat spread separately.
2. **Prospective meta-policy data:** twenty fresh training topology groups and
   eight untouched test groups. Each uses one ten-minute prefix and two
   twenty-five-minute matched action tails: archive reset and role-prior rescue,
   after auditing the original rescue construction. This costs 28 scored
   GPU-hours. Freeze features before tails, use topology-disjoint splits, keep
   optimizer seeds separate, and never train on EXP-065/080 development rows.
   Test the existing EXP-067 zero-threshold rule prospectively. Fit at most a
   one-feature threshold/shrinkage selector only if training has twenty valid
   topology labels and at least five wins for each action. Select thresholds
   using training-only nested topology splits; seal the model before test tails.
   Report realized policy regret versus always-archive and always-rescue;
   oracle action selection is only an upper bound.
3. **Conditional meta-policy four-hour transfer:** two further fresh topology
   pairs, learned policy versus exact control, 16 scored GPU-hours, only after
   a frozen test gate succeeds. Freeze that gate before generating labels.
   A short-horizon classifier by itself is not evidence at four hours.

Total new science ceiling: **92 scored GPU-hours**; use at most **104 allocated
GPU-hours** including probes and warmup, at most **two concurrent A100 GPUs
including EXP-082 while it is live**. EXP-082's existing 48-hour allocation is
separate from this new allocation ceiling. Do not allocate all work at once:
finish and audit each stage before advancing, stop on infrastructure failure,
and do not retry automatically. These are research comparisons, not submission
promotion. A negative or near-zero mean is a goal to measure, not a promised result.

Remaining implementation work includes the reset runner/protocol, the original
rescue-action/data audit, topology split and learner, full-phase trace validation,
and concrete source-frozen ML Cloud adapters. The current checkpoint implements
only the EXP-082 offline checker; it does not claim those experiments launched.

## Four-pair interim checkpoint — September 5, 02:08 CEST

The first four completed short pairs (topologies 323–326, optimizer 82101,
replicate 0) have relay-minus-control deltas -0.10091872066288565,
-0.14422652119947132, +0.22267092800784827, and +0.31875621469605253.
Their mean is +0.07407047521038596: two wins and two harms. This is an
incomplete campaign, with no aggregate advantage and no promotion decision.

For topology 326, control reached 4.14619779165 and relay 4.464954006346052.
The relay improved the shared prefix incumbent, but control improved further.
The raw pair SHA256 is
`24f969b9c8b6a1c7952a976d70afd10584ec2e14e1e17fec803b2387551d505a`.
Remote and local hashes matched before independent `lab.analysis.exp082`
validation. Retained validation is `science-evidence/fourth_pair_validation.json`
below the exact EXP-082 local campaign root documented in STATUS.md.

## Fifth-pair checkpoint — September 5, 04:30 CEST

Topology 323 / optimizer 82102 completed with control 0.5604834862918053,
relay 0.5798618431859152, paired delta +0.019378356894109827. BFGS improved
the prefix archive but did not outperform the control tail. All remote/local
raw hashes matched; independent trace validation passed. Raw pair SHA256:
`191991cc27ecc0feebb16d8f5472b252bc2223cc76adbc4741faca236d180c39`.
The first five pairs have two relay wins and three harms, descriptive mean
+0.06313165198713073. They span four topologies with repeated seeds, not five
independent topology samples. The frozen campaign continues; no promotion.
