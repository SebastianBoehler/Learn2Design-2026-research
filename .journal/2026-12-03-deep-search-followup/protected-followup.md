# Independent test of protected audition slots

Frozen December 3, 2026 after the Leonardo replay. This freezes the test and BASE evidence plan. Candidate code, exact panel membership, and allocation authorization remain prerequisites to dispatch.

## Why this test

The 250-update replay agreed exactly across the compared rows. On development topology 354802137, row 75 was 39th at step 50, then reached stock-feasible loss +0.028489 versus +0.267977 for both baseline slates. The frozen protected slate missed it. Its best challenger scored +0.526528. Row 75 is an exposed example for diagnosing the miss. Its rank and continuation cannot be used as evidence for promotion.

## Admission check

Before opening any new outcomes, freeze one causal admission rule that uses only features available at the time of selection. Preserve the feasible incumbent and the 12 protected BASE slots. Change only the selection of the other four slots. Freeze independent target topologies and donor orbits outside the rule's development set and check them against the canonical topology and donor ledgers. Record separate topology and optimizer seeds. No threshold or feature can change after the holdout is opened.

On the fixed holdouts, retain ordered repeats, reverse order and canonical full-pool continuation at the same 250-update horizon. Score only rows with matched feasibility and at most 0.001 loss discrepancy; fail the diagnostic if any compared row violates parity or has nonfinite gradients. Independently stock-score each nominated challenger, the best protected row and the winners of both frozen baseline slates. Require a nominated challenger to beat all three comparators by at least 0.03 on at least two distinct holdout topologies. Archive full-pool headroom separately. If the admission check fails, close this rule before the timed screen.

## Matched 1,200-second screen

Use a second, unopened 12-topology and donor-orbit holdout, disjoint from development and the admission check. On Leonardo A100, record the candidate, fresh matched BASE and a fresh BASE repeat for each topology. Pair topology and optimizer seeds across arms. Match evaluator source, grids, runtime and accelerator class, recorder, and the 1,200-second Objective clock. Charge selection, continuation and retention work to each policy's clock. This is 36 runs and 12 hours of scored Objective time in total. Slurm allocations require a separate, bounded startup and I/O allowance.

Record each selection and pruning event, branch ancestry and survival, and the best feasible endpoint. Verify source and artifact identity and independently stock-check final endpoints. The primary measure is mean paired candidate-minus-BASE feasible loss at 1,200 seconds with a topology bootstrap interval. Apply the existing lab gate. A level score can advance only if the valley component improves beyond the matched BASE-repeat null and matched continuation supports the branch interpretation. Record failures and censoring and retain the whole panel. A screen pass warrants a separately authorized independent four-hour trial. A failed or inconclusive screen closes this policy.

[Verified replay and stock scores](replay-readout.json) · [Frozen slate rule](../2026-12-02-deeper-search/overnight/protected-selection/protocol.md) · [Lab gate](../../lab/agentkit/gate.py)
