# Experiments

## E00 — official scoring contract

- **Verifies:** C01
- **Setup:** official `docs/scoring.md` and challenge README.
- **Procedure:** distinguish per-topology minimum feasible loss from the
  ten-topology arithmetic mean.
- **Expected outcome:** selected-seed records are diagnostic, not leaderboard
  estimates.
- **Evidence:** `source:docs/scoring.md`

## E041 — fixed reset schedule confirmation

- **Verifies:** C02
- **Setup:** topology seeds 101–103; paired bases; Adam 0.2; 1,200 seconds per arm.
- **Contrast:** fixed Adam versus identical Adam with full state resets at 20% and
  60%, preserving the feasible incumbent.
- **Gate:** three paired wins and negative mean delta with all clock/base/feasibility
  invariants valid.
- **Outcome:** passed; three wins; mean delta `-0.960`.
- **Evidence:** `archive:.weco/overnight_a100/exp041_042_balanced_campaign/results/final/gate_report.json`

## E043 — second-reset ablation

- **Verifies:** C03
- **Setup:** topology seeds 104–106; optimizer seed 43101; 1,800 seconds per arm.
- **Contrast:** fixed resets at 20%/60% versus an otherwise identical 20%-only arm.
- **Gate:** candidate wins at least two pairs and improves paired mean by at least
  0.05 with all frozen evidence invariants valid.
- **Outcome:** rejected; one win; candidate-control mean delta `+0.938469`.
- **Evidence:** `archive:.weco/overnight_a100/exp043_second_reset_ablation/results/gate_report.json`

## E044 — third fixed reset probe

- **Verifies:** C04
- **Setup:** reused topology seed 106; one exploratory 20%/60%/80% arm.
- **Contrast:** descriptive comparison against the observed E043 two-reset row.
- **Gate:** none; mechanism evidence only.
- **Outcome:** third-reset arm `+0.050760` worse with lower feasible density.
- **Evidence:** `archive:.weco/overnight_a100/exp044_three_reset_probe/results/seed106/arm-reset20-reset60-reset80.json`

## E045 — event-triggered moment-reset scheduler

- **Verifies:** C05
- **Setup:** topology seeds 107–109; optimizer seed 45101; 300 seconds per arm.
- **Contrast:** identical fixed 20% restore/reset; control resets moments at fixed
  60%, candidate performs at most one event-triggered moment reset while retaining
  current parameters.
- **Gate:** at least two candidate wins, mean delta at most `-0.05`, policy
  activation, and complete trigger/clock/archive replay.
- **Outcome:** rejected; zero wins; mean delta `+1.216818`.
- **Evidence:** `archive:.weco/overnight_a100/exp045_event_scheduler/results/gate_report.json`

## E046 — fixed archive reanchor mechanism screen

- **Verifies:** C06
- **Setup:** topology seeds 110–112; optimizer seed 46101; 300 seconds per arm.
- **Contrast:** both arms perform identical full state resets at 20% and 60%; the
  candidate alone copies the global finite-feasible archive at 60%.
- **Gate:** all mechanism invariants, at least two wins, and mean delta at most
  `-0.05`.
- **Outcome:** passed; two wins; mean delta `-0.178501`.
- **Evidence:** `archive:.weco/overnight_a100/exp046_archive_reanchor/results/gate_report.json`

## E047 — ten-topology fixed archive reanchor confirmation

- **Verifies:** C08
- **Setup:** topology seeds 113–122; optimizer seed 47101; 1,200 seconds per arm;
  paired bases and counterbalanced arm order.
- **Contrast:** both arms copy the finite-feasible archive and fully reset Adam at
  20%; at 60%, control resets at the current point while candidate first copies
  the same global finite-feasible archive and then performs the identical reset.
- **Gate:** all replay invariants, candidate moves on at least seven topologies,
  at least seven wins, mean delta at most `-0.05`, and bootstrap upper bound below
  zero.
- **Outcome:** rejected/mixed; all validity and mechanism conditions passed,
  candidate won 5/10, control mean `2.007119`, candidate mean `1.243757`, paired
  mean delta `-0.763362`, median delta `+0.000574`, and bootstrap upper 95% bound
  `-0.053179`. Only the seven-win condition failed.
- **Evidence:** `archive:.weco/overnight_a100/exp047_archive_reanchor_confirmation/results/gate_report.json`

## EATLAS — complete campaign atlas through its frozen build

- **Verifies:** C07
- **Setup:** deduplicate finite run-like artifacts by content hash and classify
  evidence scope, budget, method family, and gate status.
- **Procedure:** rebuild the catalog and derived tables from raw JSON; independently
  evaluate the supplied design corpus.
- **Expected outcome:** exact tables preserve heterogeneous clocks/scopes rather
  than collapsing all minima into one ranking.
- **Evidence:** `artifact:evidence/tables/run_catalog.csv`
- **Evidence:** `artifact:evidence/reports/campaign_atlas_report.md`

## E048 — logged-evidence archive-reset timing screen

- **Verifies:** C09
- **Setup:** topology seeds 123–125; optimizer seed 48101; 600 seconds per arm;
  paired bases and counterbalanced arm order.
- **Contrast:** both arms copy the global finite-feasible archive and fully reset
  Adam at 20% and once later. Control uses fixed 60%; candidate uses only logged
  plateau and current/recent feasibility evidence with an 80% fallback.
- **Gate:** all row/pair invariants, policy activation on at least two topologies,
  at least two wins, and paired mean delta at most `-0.05`.
- **Outcome:** passed; all six rows validated, candidate activated on two seeds,
  won 2/3, fixed mean `2.230409`, dynamic mean `1.406156`, and paired mean delta
  `-0.824254`. A paid seed-123 fixed arm under an earlier fingerprint was rerun
  after the final source freeze; substituting its loss yields mean delta
  `-0.161665` and still 2/3 wins. Seed 123 reached its final dynamic best before
  the 80% action, seed 124 won through fallback, and the 55% trigger on seed 125
  lost.
- **Evidence:** `archive:.weco/overnight_a100/exp048_dynamic_archive_timing/results/gate_report.json`

## E049 — fixed 80% versus fixed 60% archive timing

- **Verifies:** C10
- **Setup:** topology seeds 126--130; optimizer seed 49101; 600 seconds per arm;
  paired bases and identical first archive-copy/full reset at 20%.
- **Contrast:** identical second archive-copy/full reset at fixed 60% versus 80%.
- **Gate:** all validity conditions, at least four candidate wins, negative paired
  median, and paired mean delta at most `-0.05`.
- **Outcome:** failed; 3/5 wins, fixed-60 mean `2.039536`, fixed-80 mean
  `1.897877`, paired mean delta `-0.141659`. Only the four-win condition failed.
- **Evidence:** `archive:.weco/overnight_a100/exp049_fixed_archive_timing/results/gate_report.json`

## E051 — exact submission candidate versus Adam

- **Verifies:** C11
- **Setup:** topology seeds 137--146; optimizer seed 51101; strict clock; 1,200
  seconds per arm; paired bases and counterbalanced arm order.
- **Contrast:** clipped Adam 0.2 versus the exact archive20/archive60 candidate.
- **Gate:** complete valid ten-topology pairs, negative paired mean, and one-sided
  bootstrap upper 95% bound below zero. Win count is descriptive, not a veto.
- **Outcome:** passed; 6/10 wins, Adam mean `2.492913`, candidate mean `1.577190`,
  paired mean delta `-0.915723`, paired median `-0.148931`, bootstrap upper bound
  `-0.118168`.
- **Evidence:** `archive:.weco/overnight_a100/exp051_submission_vs_adam/results/gate_report.json`

## E052 — three-topology shared-prefix reset mechanism fork

- **Verifies:** C12
- **Setup:** topology seeds 147--149; optimizer seed 52101; one 600-second plain
  Adam prefix and three independent 600-second tails from the exact checkpoint.
- **Contrast:** continue full state, reset state at current point, or reanchor at
  finite-feasible archive and reset state.
- **Outcome:** current reset won 3/3 with mean delta `-0.226527`; archive reset won
  2/3 with mean delta `-0.446797` and was selected by the frozen gate.
- **Evidence:** `archive:.weco/overnight_a100/exp052_reset_mechanism_fork/results/gate_report.json`

## E053 — fresh extension of the mechanism fork

- **Verifies:** C12
- **Setup:** untouched topology seed 150; optimizer seed 53101; identical
  600-second prefix and tail protocol to E052.
- **Outcome:** continuation `0.470113`, current reset `0.445845`, archive reset
  `0.457025`; both reset actions improved the continuation, and current reset won.
- **Evidence:** `archive:.weco/overnight_a100/exp053_mechanism_extension/results/gate_report.json`

## E054 — incumbent second-action fork

- **Verifies:** C13
- **Setup:** topology seeds 151--155; optimizer seed 54101; 720-second exact
  incumbent prefix with its 20% archive action, followed by two 480-second tails.
- **Contrast:** archive reanchor plus full Adam reset versus retaining the current
  point plus full Adam reset at the same 60% boundary.
- **Gate:** promote current reset only with at least four wins, negative paired
  mean delta, maximum regression at most `0.05`, and complete identity/clock/source
  validation.
- **Outcome:** numerical promotion failed: 1/5 wins, paired mean delta `+0.407800`,
  median `+0.002593`, maximum regression `+1.787155`; retain archive reset.
- **Qualification:** the persisted gate did not mechanically validate the clock
  condition or full row identity, parameter generation preceded logging, and fork
  arrays were not synchronized locally. Preserve the numbers as descriptive
  failed-promotion evidence rather than a fully valid confirmatory gate.
- **Evidence:** `archive:.weco/overnight_a100/exp054_incumbent_second_action_fork/results/gate_report.json`

## E055 — prospective archive-versus-continuation selector fork

- **Verifies:** C14
- **Setup:** topology seeds 156--161; optimizer seed 55101; strict 720-second
  exact-incumbent prefix followed by independent 480-second archive-reanchor and
  continuation tails from one byte-verified fork checkpoint.
- **Contrast:** archive reanchor plus full Adam-state reset versus continuing the
  exact current point and full Adam state. A selector frozen from EXP-047 chose
  archive when descent alignment was missing or below `0.25`.
- **Outcome:** archive won 5/6; always-archive mean `1.257049`, always-continue
  mean `1.816131`, selector mean `1.313659`. The selector was correct 3/6 with
  mean regret `0.059818` and maximum regret `0.328033`. Seed 159 was a genuine
  continuation win (`0.562758` versus archive `0.582002`).
- **Qualification:** descriptive prospective evidence only; no promotion or
  submission mutation was authorized. The invalid first attempt was excluded and
  every accepted EXP-055R row was recomputed under fingerprint
  `6a0ec80214e58a2c929eb399e63e62ca56dbb80f1052c8d8bb33f6e9feb7f04d`.
- **Evidence:** `archive:.weco/overnight_a100/exp055_selector_fork/results/gate_report.json`
