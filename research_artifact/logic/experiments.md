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

## E056 — typed-donor initialization downstream screen

- **Verifies:** C15
- **Setup:** seeds 162--166; optimizer seed 56101; paired safe-random bases; 600
  scored seconds per arm with archive resets at 20% and 60%.
- **Contrast:** unchanged safe base versus frozen typed donor transport.
- **Outcome:** rejected; 1/5 wins, paired mean delta `+0.341469`, maximum
  regression `+0.853868`.
- **Evidence:** `archive:.weco/overnight_a100/exp056_topology_initialization/results/gate_report.json`

## E057 — graph-role endpoint representation screen

- **Verifies:** C16
- **Setup:** 256 topology-disjoint training and 64 validation topologies; CPU only.
- **Contrast:** graph-role ridge versus role-only, typed donor, and midpoint.
- **Outcome:** rejected; graph mean MAE `0.319665` versus role-only `0.267573`,
  with only 2/64 graph wins.
- **Evidence:** `archive:.weco/overnight_a100/exp057_graph_initializer/results/local_probe_report.json`

## E058 — topology residual over role prior

- **Verifies:** C16
- **Setup:** 1,024 outer-training and 128 untouched validation topologies; CPU only.
- **Contrast:** regularized topology residual versus its role-only parent.
- **Outcome:** rejected; residual mean MAE `0.271146` versus role-only `0.271131`
  and 59/128 wins, below the required 65.
- **Evidence:** `archive:.weco/overnight_a100/exp058_topology_residual/results/local_probe_report.json`

## E059 — robust role-prior endpoint screen

- **Verifies:** C17
- **Setup:** five inner topology folds, 2,048 training topologies, and 256 untouched
  outer-validation topologies; CPU only.
- **Outcome:** passed endpoint gate; selected role-median MAE `0.217946` versus
  midpoint `0.397864` and nearest donor `0.364151`.
- **Evidence:** `archive:.weco/overnight_a100/exp059_role_prior_robustness/results/local_probe_report.json`

## E060 — confidence-gated role-prior endpoint screen

- **Verifies:** C17
- **Setup:** frozen EXP-059 model and the next disjoint 256 validation topologies;
  CPU only, no model selection on these rows.
- **Outcome:** passed endpoint gate; changed `42.41%` of coordinates and reached
  MAE `0.268288` versus midpoint `0.395929` and nearest donor `0.365214`.
- **Evidence:** `archive:.weco/overnight_a100/exp060_confident_role_prior/final/local_probe_report.json`

## E061 — selector-label sufficiency audit

- **Verifies:** C18
- **Setup:** six exact EXP-055 common-state pairs; nested leave-one-topology-out
  model selection with constant policies eligible.
- **Outcome:** rejected; 6 pairs rather than 20, only one continuation win, and
  nested selection exactly matched always archive rather than beating it.
- **Evidence:** `archive:.weco/overnight_a100/exp061_selector_label_audit/final/local_probe_report.json`

## E062 — confidence-gated role-prior downstream screen

- **Verifies:** C17
- **Setup:** seeds 167--171; optimizer seed 62101; shared safe-random base; 600
  strict scored seconds per arm with identical archive20/archive60 optimization.
- **Contrast:** safe base versus the frozen EXP-060 confidence-gated role prior.
- **Outcome:** rejected; 2/5 wins and paired mean delta `-0.236713`, but maximum
  regression `+3.361586` exceeded the frozen `+1.0` bound.
- **Evidence:** `archive:run_data/exp062_confident_role_prior/results/gate_report.json`

## E063 — earlier-fingerprint action-label protocol audit

- **Verifies:** C19 evidence readiness only
- **Setup:** offline audit of the action contrast, primary topology set, optimizer
  seed, fork-available features, identity bans, and promotion gates under source
  fingerprint `1e7020f1a785f2383b285073869833df89612e87190d75d335a341a1c66cd641`.
- **Outcome:** completed with zero Objective evaluations. This is an earlier-
  fingerprint protocol audit, not validation of the executed EXP-065 source
  fingerprint `32e139a817076c28667f7b741682ff6d32b0b785b27581ef7b4acc3947c64405`.
- **Evidence:** `archive:run_data/exp063_action_label_audit/preregistration.json`

## E064 — source-matched H100 compatibility preflight

- **Verifies:** C19 execution compatibility only
- **Setup:** topology 172, optimizer seed 64101, exact EXP-065 source fingerprint,
  public warmup followed by a 30-second scored Adam probe on the H100 runtime.
- **Outcome:** completed; zero pre-clock evaluations, strict clock valid, 102
  scored evaluations, finite execution, and matching H100/JAX environment. This
  is compatibility evidence, not action-value evidence.
- **Evidence:** `archive:run_data/exp064_h100_probe/attempts/jqqucgqowxxbbj/probe.json`

## E065 — paired role-prior action labels

- **Verifies:** C19, C20
- **Setup:** topology seeds 173--177; optimizer seed 65101; strict 360-second
  prefix followed by matched 240-second `archive-reset` and
  `role-prior-rescue` tails from one source- and fork-fingerprinted state.
- **Contrast:** fresh Adam from the inherited finite-feasible archive versus
  fresh Adam from current parameters with EXP-060-authorized role coordinates.
- **Outcome:** two rescue wins, two archive wins, one tie; rescue-minus-archive
  mean delta `-0.275701`; maximum rescue regression `+2.166648`. The uniform lane
  closed, the selector-data lane opened, and no controller was trained.
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/campaign.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/campaign-progress.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/wave_a_summary.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101/prefix.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101/tail-archive-reset.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology173/optimizer65101/tail-role-prior-rescue.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology174/optimizer65101/prefix.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology174/optimizer65101/tail-archive-reset.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology174/optimizer65101/tail-role-prior-rescue.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology175/optimizer65101/prefix.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology175/optimizer65101/tail-archive-reset.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology175/optimizer65101/tail-role-prior-rescue.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology176/optimizer65101/prefix.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology176/optimizer65101/tail-archive-reset.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology176/optimizer65101/tail-role-prior-rescue.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology177/optimizer65101/prefix.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology177/optimizer65101/tail-archive-reset.json`
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/results/topology177/optimizer65101/tail-role-prior-rescue.json`

## E066 — conditional action-label extension

- **Verifies:** C21 scope boundary
- **Setup:** two additional topologies were conditionally eligible only after an
  EXP-065 lane opened and a separate resource decision authorized execution.
- **Outcome:** unrun; the frozen campaign records `ran_extension: false`, so no
  EXP-066 row, evaluation, or scientific claim exists.
- **Evidence:** `archive:run_data/exp065_role_prior_action_labels/campaign.json`

## E067 — posthoc action-policy hypothesis freeze

- **Verifies:** C20, C21
- **Setup:** pure deterministic replay of validated EXP-065 rows; topology remains
  the generalization unit and only historical raw cosine is an allowed feature.
- **Rule:** choose rescue only when raw cosine is finite and strictly positive;
  otherwise fall back to archive. Raw positive cosine is ascent-like;
  `descent_alignment = -raw_cosine`; geometry is the last evaluated
  gradient/update leading into the fork.
- **Outcome:** completed with zero Objective evaluations. The zero threshold is
  posthoc, unvalidated on fresh topologies, and carries no promotion authority;
  submission 48 is unchanged.
- **Evidence:** `archive:run_data/exp067_policy_hypothesis/preregistration.json`

## E075 — replicated fresh-topology parallel-8 gate

- **Verifies:** C22
- **Setup:** untouched topologies 320--322; optimizer seeds 75101/75102;
  600 scored seconds per arm; six counterbalanced submission-48/parallel-8
  primary pairs plus one reversed exact same-state repeat.
- **Gate:** at least 4/6 primary wins, median delta at most `-0.20`, at least 2/3
  negative topology means, maximum harm at most `+0.75`, every throughput ratio
  at least `1.8x`, and consistent repeat sign/effect/within-arm spreads.
- **Outcome:** robustness and throughput passed; worst harm was `+1.539675` and
  the repeat delta reversed from `-2.346304` to `+1.803951`. Bounded harm and
  repeat consistency failed; stop the parallel-8 family.
- **Evidence:** `archive:run_data/exp075_replicated_parallel8/campaign.json`
- **Evidence:** `archive:run_data/exp075_replicated_parallel8/gate_summary.json`
- **Evidence:** `artifact:evidence/reports/exp075_terminal_result_2026-09-01.md`

## E076 — source-pinned public NAAdam and reset screen

- **Verifies:** C23
- **Setup:** submission 48, public-recipe NAAdam, and NAAdam plus archive20/archive60; conditional p2/p4/p8 only after a Stage-A pass.
- **Outcome:** terminal setup failure with zero Objective evaluations and no scientific rows; Python-version incompatibility is leading but not uniquely proven.
- **Evidence:** `archive:run_data/exp076_public_naadam/authority_audit.json`
- **Evidence:** `archive:run_data/exp076_public_naadam/campaign.json`
- **Evidence:** `archive:run_data/exp076_public_naadam/infrastructure/setup.json`
- **Evidence:** `artifact:evidence/reports/exp076_terminal_setup_failure_2026-09-01.md`

## E076R — infrastructure retry and replicated Stage-A screen

- **Verifies:** C24
- **Setup:** unchanged EXP-076 scientific source; Python 3.11 target environment;
  exact H100/runtime/evaluator binding; submission 48, official NAAdam, and
  reset-NAAdam over topologies 328/329 plus one exact topology-328 repeat.
- **Gate:** official NAAdam requires robust improvement and repeat consistency;
  reset-NAAdam independently requires incremental improvement and consistency.
  Population p2/p4/p8 is conditional on a Stage-A pass.
- **Outcome:** official NAAdam primary mean delta was `-0.092104` with a
  contradictory `+3.247406` exact-repeat delta. Reset-NAAdam harmed both primary
  states. Both gates failed; stop the family without Stage B or submission action.
- **Evidence:** `archive:run_data/exp076r_public_naadam/authority_audit.json`
- **Evidence:** `archive:run_data/exp076r_public_naadam/campaign.json`
- **Evidence:** `archive:run_data/exp076r_public_naadam/stage_a_gate.json`
- **Evidence:** `archive:run_data/exp076r_public_naadam/infrastructure/setup.json`
- **Evidence:** `archive:run_data/exp076r_public_naadam/infrastructure/runtime_probe.json`
- **Evidence:** `artifact:evidence/reports/exp076r_terminal_result_2026-09-01.md`
