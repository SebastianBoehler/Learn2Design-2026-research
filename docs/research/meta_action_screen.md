# Prospective Round 2 action-label screen

Implementation review, September 5. This is a design checkpoint, not a frozen
campaign, allocation, or authorization to change the two running experiments.
The existing plan allows 14 science hours for 28 paired topology groups.

## Mechanism recovered from current source

`lab/experiments/exp067/policy.py` chooses rescue only when the raw
**gradient/update cosine is strictly positive** and rescue is available. Zero,
negative or nonfinite features select archive-reset. Positive raw cosine is
ascent-like; descent alignment is its negative. The five historical development
labels informed this threshold, so they are not validation samples.

`lab/active_trajectory/role_prior.py` implements rescue by blending eligible
role targets into the current point in normalized bounded coordinates. Eligibility
uses stored support and error limits. Only eligible coordinates are mapped back
to unbounded space; other coordinates retain their original bytes. Rescue starts
from the current fork point, while archive-reset starts from the feasible archive.
These are different parameter actions even when their Adam state is reset equally.

EXP-080's input reconstruction binds the exact historical role artifact
`c70390314829ec52095b29225038f9e3e193575d3325582b6e8f38ebb29679dc` and verifies
both action start hashes against historical tails. Its two-topology result does
not justify changing the artifact or treating retained optimizer state as the
necessary explanation for earlier rescue wins. Future runtime code must live in
the reusable harness, not import an experiment-specific replay runner.

## Proposed matched experiment

Use 20 new training topologies and eight separate test topologies. Freeze seeds,
source, artifact hash and order before launch. Do not reuse EXP-082/084 topology
seeds or final confirmation seeds. Each group has one six-minute prefix and two
12-minute tails: 30 science minutes, 14 hours total. Both tails inherit the same
prefix feasible archive and use newly reset Adam states with identical settings.
One tail reanchors to archive parameters; the other applies the unchanged rescue
to current fork parameters. Alternate tail order by topology. This changes the
historical four-minute tail horizon; report it as a new test, not a replication.

At the fork, record the last evaluated gradient and the update derived from that
same gradient/state, with their parameter/state hashes. Do not pair a gradient
at one point with a later update. Persist current parameters, feasible archive,
optimizer state, base identity, raw cosine and action reconstruction metadata.
Warmup is zero-evaluation; fork loading, feature computation, action construction
and scalar logging belong inside the appropriate scored budget. Do not grant
one action extra unmetered topology-dependent work.

## Checks needed before freezing code

- Reconstruct both action arrays and optimizer-state resets offline from a
  synthetic fork, then source-pinned real historical checkpoints without scoring.
- Distinguish eligible coordinates from changed coordinates. Historical EXP-067
  replay validation required equal counts for its recorded rows, but a fresh
  point may already equal a predicted target. New validation must verify actual
  arrays and require changed coordinates to be a subset of eligible coordinates;
  do not reject a valid fixed point merely because fewer values changed.
- Define rescue availability explicitly before collecting labels. Record no-op
  rescue cases; do not silently omit them or unfavorable topology groups.
- Check evaluation counts around every Objective call. A call made as the clock
  expires may record no new evaluation; do not manufacture an extra optimizer
  step or scientific event from that return value.
- Validate complete paired traces and inherited archives independently. A failed
  tail produces a failed group, not a selectively missing label.

## Selection and sealing

First evaluate the unchanged zero-threshold rule. Fit a one-feature threshold
only when all 20 training groups are valid and each action wins at least five.
Tie handling and threshold candidates must be fixed before labels are opened.
Model selection and topology-grouped validation use training groups only. Freeze
one rule and its bytes before opening the eight test groups. Compare against
archive-only, rescue-only and the unchanged zero rule, reporting all paired
regrets, signs and worst harm. Do not choose the preferred constant comparator
from test outcomes and then describe it as a preselected baseline.

Test-group outcomes cannot tune the threshold, rescue blend, artifact, or tail
budget. A positive short-horizon selector result still requires the untouched
four-hour confirmation lane. Neither current experiment has supplied evidence
for combining this selector with BFGS or corpus proposals.

September 5 local checks: `lab/tests/test_meta_action_contract.py` passes three
zero-evaluation cases against the unchanged rescue helper: eligible fixed point
with zero changed coordinates, bit-preserved ineligible saturated coordinate,
and insufficient-support no-op. The input array remains unchanged. These checks
validate rescue semantics; they do not constitute a new action-label campaign.

The prospective `lab/meta_actions.py` now constructs independent copies of both
starts and records their hashes. Rescue availability means at least one eligible
role, even when its current value is already at the target. No eligible roles
means unavailable for policy selection, while paired diagnostic records still
retain the case. Both tails must reset Adam; this helper does not implement the
clock or optimizer. Its raw cosine uses scale-normalized vectors to avoid
intermediate overflow, returns unavailable for a zero norm, and rejects malformed
or nonfinite geometry. Eight focused action/geometry tests pass. Campaign source,
seeds, fork persistence and sealed training/test execution remain to be built.
