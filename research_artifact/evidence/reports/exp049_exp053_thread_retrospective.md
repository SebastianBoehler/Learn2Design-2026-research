# EXP-049--053 thread retrospective and first-round closeout

Date: 2026-08-18

## Executive conclusion

The strongest completed submission-facing evidence is EXP-051. On ten fresh,
strict-clock, topology-paired 20-minute comparisons, the exact
`archive20/archive60` candidate reached mean loss `1.577190` versus `2.492913`
for plain clipped Adam 0.2. It won 6/10, improved the mean by 36.7%, and passed
its frozen gate with paired mean delta `-0.915723` and one-sided bootstrap upper
95% bound `-0.118168`.

This is not the ZIP currently uploaded to Codabench. Submission 42 is the earlier
`submission_candidate_prefix20_reset60.zip`, which restores at 20% and resets
moments at the current point at 60%. EXP-051 validated the byte-identical local
source in `submission_candidate_archive20_archive60.zip`, which reanchors at the
feasible archive and fully resets Adam at both 20% and 60%.

The causal EXP-052/053 fork then found additional reset headroom after a shared
10-minute plain-Adam prefix. A current-point full-state reset improved all four
tails by mean `0.175962`; archive reanchor plus reset improved 3/4 by mean
`0.338370`. The former has the more consistent sign and the latter the larger
single rescue. This is trajectory-level evidence, not a measurement of basin
boundaries, and four topologies do not justify fitting a conditional controller.

## Questions and experiments

### EXP-049: should the second archive reset move from 60% to 80%?

Hypothesis: EXP-048's wins at the 80% trigger/fallback meant a later fixed action
would preserve more uninterrupted refinement and outperform fixed 60%.

Design: five fresh paired topologies, identical first action at 20%, identical
archive-copy/full-Adam second action, only the second time changed from 60% to
80%, 600 scored seconds per arm.

Outcome: fixed 80% won 3/5. Its mean was `1.897877` versus `2.039536`, paired
mean delta `-0.141659`, and median delta `-0.156667`. The gate required 4/5 wins,
so it failed. Seed 128 regressed by `1.080063`, offsetting two useful rescues.

Conclusion: delaying to 80% has some positive mean evidence but is not broad
enough to replace fixed 60%. EXP-048 did not establish trigger intelligence;
EXP-049 rejected the simpler claim that fixed 80% is uniformly safer.

### Early-signal question: how soon can a candidate be screened?

Hypothesis: if final ordering stabilizes before 20 minutes, development gates can
use fewer GPU minutes without mistaking selected early minima for final outcomes.

Design: EXP-051 preserved candidate-control deltas at 10%, 25%, 50%, and 75% of
each 20-minute arm and compared their signs to the final sign. This was diagnostic
only; no arm was stopped early.

Outcome: sign agreement was 50% at two minutes, 70% at five minutes, and 100% at
ten and fifteen minutes on these ten pairs.

Conclusion: ten minutes is the first credible screening horizon in this sample.
It supports a funnel of 3--5 topologies at 10 minutes followed by breadth at 20
minutes. It does not prove universal rank stability or license early stopping in
the final confirmation.

### EXP-051: does the exact archive20/archive60 submission candidate beat Adam?

Hypothesis: the best evidence-aligned schedule should beat the relevant plain Adam
control across the full ten-topology public objective, not only in small gates or
against another reset policy.

Design: seeds 137--146, fixed optimizer seed 51101, paired bases, strict clock,
1,200 seconds per arm, counterbalanced order. Candidate source was the exact local
submission source. Raw JSON and source fingerprints were authoritative.

Outcome:

| Statistic | Adam | candidate | candidate - Adam |
|---|---:|---:|---:|
| mean | 2.492913 | 1.577190 | -0.915723 |
| median | 2.553721 | 1.126954 | -0.148931 paired median |
| wins | - | 6/10 | - |

The effect was concentrated where Adam struggled. On the six topologies with
Adam loss above two, candidate mean was `1.943944` versus `3.638903`, and it won
5/6. On the four with Adam loss at most two, candidate mean was `1.027059` versus
`0.773927`, and it won 1/4. The worst candidate regression was `+0.698210`; the
largest rescue was `-3.743329`.

Conclusion: archive resets behave as selective rescue insurance. The official
objective is a mean, so the rescue-heavy effect is valuable, but it is not
first-order dominance. A controller that can avoid disturbing already-strong
Adam trajectories is the remaining scientific opportunity.

### EXP-052/053: which single reset action creates the headroom?

Hypothesis: after Adam has established a 10-minute trajectory, resetting optimizer
state at the current point may provide a low-risk second descent, while archive
reanchoring may provide a larger but less uniform trajectory relocation.

Design: a shared 600-second plain-Adam prefix was serialized once per topology.
Three 600-second tails started from that exact state: continue full state,
current-point full-state reset, and archive-reanchor full-state reset. EXP-052 used
seeds 147--149; EXP-053 added untouched seed 150.

Outcome:

| tail action | mean loss | median loss | wins vs continue | mean delta |
|---|---:|---:|---:|---:|
| continue | 1.004765 | 0.887802 | - | - |
| current reset | 0.828803 | 0.873161 | 4/4 | -0.175962 |
| archive reset | 0.666395 | 0.594614 | 3/4 | -0.338370 |

Current reset's deltas were `[-0.650299, -0.025091, -0.004191, -0.024268]`.
Archive reset's were `[-1.334586, +0.005544, -0.011350, -0.013088]`.
The hindsight oracle choosing the better reset per topology would average
`0.655941`, but it is not an executable policy and must not be treated as a score.

Conclusion: optimizer-state reset itself has a small consistent effect in this
fork. Reanchoring adds selective upside, dominated by seed 147. This narrows the
next question from “do resets work?” to “can a prospective relative signal choose
the high-upside rescue without harming good trajectories?”

## Hypotheses retained, qualified, or rejected

### Retained

- Maintain one global finite-feasible archive throughout the scored clock.
- Clipped Adam 0.2 remains the local refiner and comparison control.
- Reset effects are topology-dependent and can produce multi-unit rescues.
- A 10-minute, 3--5-topology gate is a useful economical screen; a submission
  decision still requires a fresh 10-topology or otherwise broad confirmation.
- Common-state suffix forks are the right tool for attributing a reset action.
- One bounded late state intervention has plausible incremental headroom.

### Qualified

- Archive reanchoring improves means, but its benefit is rescue-dominated and not
  uniform. It is insurance rather than a universally better local step.
- Fixed 80% timing has positive average evidence but failed breadth in EXP-049.
- Twenty-minute performance is encouraging relative to the external organizer
  four-hour AdamGD reference, but the topology sets and clocks are unpaired. It is
  not valid to claim that 20 minutes universally equals four hours.
- EXP-052/053 headroom cannot be arithmetically added to EXP-051 because the fork
  starts from plain Adam while the EXP-051 candidate already resets twice.

### Rejected for this phase

- The EXP-045 plateau/feasibility trigger: 0/3 wins as a timing-action bundle.
- A universal fixed 80% replacement for fixed 60%: EXP-049 failed 4/5 breadth.
- More reset actions by default: the earlier third-reset probe did not help.
- Sequentially executing current reset and archive reset: it confounds actions
  and spends the same tail twice.
- Adding basin hopping, donors, generators, surrogates, or portfolios before the
  Adam controller is finalized.

## Literature synthesis after the new evidence

No primary source establishes a universal “last 30%” reset rule. Adaptive restart
for accelerated gradients uses objective increase or a gradient/momentum geometry
test. SGDR restarts a learning-rate schedule while retaining parameters. Classical
basin hopping explicitly perturbs parameters, performs a local minimization, and
accepts or rejects the resulting basin. Universal Las Vegas restart schedules
assume independent randomized trials. These are materially different mechanisms.

The transferable lesson is structural: use observable evidence, keep restarts
bounded, and preserve enough budget for post-action refinement. It does not rescue
our failed event trigger. Any Learn2Design selector should use prospective,
trajectory-relative inputs such as recent best-loss improvement, persistent
feasibility, current-versus-archive loss, or harmful update geometry. Absolute
loss thresholds are risky because topology difficulty changes the scale.

## Operational errors and fixes

1. **Optional dependency blocked EXP-052 preflight.** Importing the example
   algorithm package pulled unused `cma`. The runner was narrowed to the canonical
   `OptimizationAlgorithm.prepare` path. No paid result existed before refreeze.
2. **Abstract constructor blocked corrected preflight.** The setup-only subclass
   needed an empty constructor. A regression test was added before paid scoring.
3. **Transient RunPod SSH drops interrupted follow-up orchestration.** Completed
   raw JSON was treated as authoritative, the network volume was inspected for
   only missing arms, and the launcher gained bounded SSH retry plus skip-existing
   behavior. No completed arm was duplicated.
4. **W&B appeared empty during live scoring.** This was partly intentional:
   telemetry runs only after the strict scored clock so it cannot affect results.
   An idempotent post-score publisher was added, exact run names were checked, and
   raw JSON remained authoritative.
5. **Long-lived pods could be idle between arms/recovery.** Exact-pod monitors and
   result-aware launchers eventually stopped only the scoped pod after completion.
   Future launchers should start with skip-existing discovery and stop in a
   `finally` path to avoid paying while local orchestration is blocked.
6. **The decision dashboard became stale.** It included EXP-052 seeds 147--149 but
   omitted the completed EXP-053 extension. The plot pipeline now reads both.
7. **Submission identity was easy to blur.** The uploaded ID 42 and the local
   archive20/archive60 candidate have different source semantics. Future reports
   must record filename, SHA-256, source hash, experiment fingerprint, and
   Codabench ID in one provenance table.

## Efficiency improvements

- Use a two-stage funnel: 3--5 fresh topologies at ten minutes, then expand only a
  passing method to ten topologies at 20 minutes.
- Prefer common-state forks for one action; use full independent arms only for the
  final executable policy estimate.
- Preflight once per frozen source, then run only missing result paths. Avoid
  reinstalling dependencies and rerunning the full suite before every arm.
- Make post-score W&B publication asynchronous and idempotent; never let telemetry
  determine gate completion.
- Keep one canonical result index with campaign, topology, optimizer seed, source
  fingerprint, clock convention, and submission provenance.
- Do not open a new mechanism branch after a single rescue. Require breadth or an
  explicitly labeled causal fork first.

## One final experiment and submission rule

Run five fresh 20-minute topologies through the exact incumbent state distribution:
apply its archive-preserving action at 20%, serialize one shared state immediately
before the 60% action, then fork two equal eight-minute tails. Tail A performs the
incumbent archive reanchor plus full Adam reset; tail B retains the current point
and fully resets Adam. Promote B only with at least 4/5 wins against A, negative
mean delta, and no regression above `0.05`. Otherwise make no further mechanism
change and submit `submission_candidate_archive20_archive60.zip`.

This is deliberately the last experiment of the August phase. It isolates the
only unresolved mechanism choice without changing its timing or prefix state,
caps spending, and leaves enough time to package, audit, and upload the exact
candidate selected by a written rule.
