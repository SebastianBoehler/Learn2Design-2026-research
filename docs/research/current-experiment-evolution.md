# Current experiment evolution

Generated from the historical experiment catalog and the current campaign records. The frozen EXP-076 narrative snapshot and its exploration tree remain unchanged.

Campaign summaries link to their preregistration and result/status record.

## Current campaign records

| Campaign | State | Protocol and result/status | Source | Reproduction scope |
|---|---|---|---|---|
| `FLIGHT-SEARCH-001` | completed | [protocol](../../lab/flight_search/preregistration.md) · [record](../../docs/research/2026-09-24-flight-final-results.md) | `e504ed0a68da` | local-raw-retention-partial |
| `OVERNIGHT-WAVE-001` | completed | [protocol](../../lab/overnight_wave/preregistration.md) · [record](../../docs/research/2026-09-25-overnight-wave-results.md) | `a367bd7c5afe` | local-raw-retained |
| `NEXT-SEARCH-001` | cancelled-before-scoring | [protocol](../../lab/next_search/preregistration.md) · [record](../../STATUS.md) | `aa57a390a4d1` | mechanics-pilot-only |
| `QUOTA-DEV-001` | completed | [protocol](../../lab/quota_dev/preregistration.md) · [record](../../docs/research/2026-09-24-q-development-results.md) | `3013e342b961` | result-report-and-local-deployment-record |
| `SECOND-WAVE-001` | completed | [protocol](../../lab/second_wave/preregistration.md) · [record](../../docs/research/2026-09-24-second-wave-results.md) | `b406a6f2cc72` | result-report-and-local-retention |
| `NEXT-WAVE-001` | completed | [protocol](../../lab/next_wave/preregistration.md) · [record](../../docs/research/2026-09-25-next-thread-handoff.md) | `eba9faa3c2d3` | local-raw-retained |
| `FOLLOWUP-WAVE-001` | completed | [protocol](../../lab/followup_wave/preregistration.md) · [record](../../docs/research/2026-09-26-followup-first-read.md) | `ee30d2efb734` | local-raw-retained |
| `FRESH-PAIR-001` | completed | [protocol](../../lab/fresh_pair/preregistration.md) · [record](../../docs/research/2026-09-26-followup-first-read.md) | `dd556160ea90` | local-raw-retained |
| `FRESH-PANEL-001` | active | [protocol](../../lab/fresh_panel/preregistration.md) · [record](../../STATUS.md) | `3af0ffbd50c7` | active-no-scored-endpoints |

Exact local retention paths and counts are listed in `catalog/current_campaigns.json`; some retained bytes are intentionally local and are not present in a clean clone.

```mermaid
flowchart TD
  ARCHITECTURE_SEARCH_001["ARCHITECTURE-SEARCH-001: Batched quasi-Newton and persistent basin portfolio on two reused native controls\nbasin424-complete-summary-verified-raw-transfer-pending"]
  ARCHITECTURE_SEARCH_001R_BASIN["ARCHITECTURE-SEARCH-001R-BASIN: Prepared numerical guard replacement for queued BASIN423\nterminal-curve-state-replay-verified-raw-retention-pending"]
  ARCHITECTURE_SEARCH_001R_QN["ARCHITECTURE-SEARCH-001R-QN: QN-only numerical initialization validation repair\nboth-arms-terminal-curves-verified-raw-retention-pending"]
  CMA_POPULATION_001["CMA-POPULATION-001: Adaptive CMA proposal populations before complete native refinement\nfailed-wrapper-contract-validated-followups-skipped"]
  CMA_POPULATION_001R["CMA-POPULATION-001R: Preserved-fingerprint repair of adaptive CMA proposal comparison\ncompleted-validated-retained-gate-rejected"]
  EXP_041["EXP-041: Fixed 20 and 60 percent state resets\npassed"]
  EXP_043["EXP-043: Remove the second reset\nrejected"]
  EXP_044["EXP-044: Add a third reset\nrejected-probe"]
  EXP_045["EXP-045: Event-triggered current-point reset\nrejected"]
  EXP_046["EXP-046: Feasible-archive reanchor mechanism\npassed-screen"]
  EXP_047["EXP-047: Archive-reanchor breadth confirmation\nfailed-breadth"]
  EXP_048["EXP-048: Dynamic archive timing\npreliminary-pass"]
  EXP_049["EXP-049: Fixed 80 versus 60 percent archive timing\nrejected-breadth"]
  EXP_051["EXP-051: Exact archive20/archive60 candidate versus Adam\npassed"]
  EXP_052_053["EXP-052-053: Shared-prefix reset mechanism fork\nhypothesis-generating"]
  EXP_054["EXP-054: Incumbent second-action fork\nrejected-with-evidence-caveat"]
  EXP_055["EXP-055: Prospective archive-versus-continuation selector fork\ndescriptive-selector-rejected"]
  EXP_056["EXP-056: Typed-donor initialization downstream screen\nrejected"]
  EXP_057["EXP-057: Graph-role endpoint representation\nrejected-representation"]
  EXP_058["EXP-058: Topology residual over role prior\nrejected-representation"]
  EXP_059["EXP-059: Robust role-prior endpoint screen\npassed-endpoint-only"]
  EXP_060["EXP-060: Confidence-gated role-prior endpoint screen\npassed-endpoint-only"]
  EXP_061["EXP-061: Selector-label sufficiency audit\nrejected-data-sufficiency"]
  EXP_062["EXP-062: Confidence-gated role-prior downstream screen\nrejected"]
  EXP_063["EXP-063: Earlier-fingerprint action-label protocol audit\ncompleted-zero-evaluation-protocol-audit-earlier-fingerprint"]
  EXP_064["EXP-064: H100 compatibility preflight\ncompleted-compatibility-preflight"]
  EXP_065["EXP-065: Paired role-prior action labels\ncompleted-mixed-action-labels"]
  EXP_066["EXP-066: Conditional action-label extension\nunrun"]
  EXP_067["EXP-067: Posthoc action-policy hypothesis freeze\ncompleted-zero-evaluation"]
  EXP_075["EXP-075: Replicated fresh-topology parallel-8 gate\nrejected-frozen-gate"]
  EXP_076["EXP-076: Source-pinned public NAAdam and reset screen\nfailed-setup-zero-evaluation"]
  EXP_076R["EXP-076R: Public NAAdam infrastructure retry and Stage-A screen\nrejected-frozen-gate"]
  EXP_080["EXP-080: Optimizer-state and rescue-action interaction replay\ncompleted-no-action-ranking-flip"]
  EXP_081["EXP-081: Submission-48 ML Cloud repeat calibration\ncompleted-measurement-calibration"]
  EXP_082["EXP-082: Guarded archive-to-curvature relay\ncompleted-relay-loses-all-three-full-pairs-no-promotion"]
  EXP_083["EXP-083: First-gradient repeat divergence diagnostic\nclosed-partial-wrapper-timeout"]
  EXP_084["EXP-084: Matched random and corpus basin screen\nfailed-chain-count-validation-four-valid-rows"]
  EXP_085["EXP-085: Parallel population-depth profile\ncancelled-user-authorized-parent-memory-confound"]
  EXP_085R["EXP-085R: Isolated-probe parallel population-depth profile\ncompleted-eight-valid-rows-throughput-saturation"]
  EXP_086["EXP-086: Shared-prefix annealed branching\ncompleted-one-win-one-harm-no-promotion"]
  EXP_088["EXP-088: Single continuation versus shared-archive branching\ncompleted-one-diagnostic-win-no-promotion"]
  EXP_089["EXP-089: Fresh-topology archive branching replication\ncompleted-diagnostic-loss-no-promotion"]
  EXP_090["EXP-090: Adaptive branch-slot allocation versus fixed allocation\ncompleted-adaptive-loses-both-no-promotion"]
  EXP_091["EXP-091: Local branching versus independent wider exploration\ncompleted-wide-starts-loss-no-promotion"]
  EXP_092["EXP-092: Full public recipe reproduction against submission48\ntop377-complete-validated-top378-partial-failed"]
  EXP_093["EXP-093: Overnight fresh-topology complete public reference replication\ncompleted-validated-rank4-wins-both-topologies-cleaned"]
  EXP_094["EXP-094: Recover missing topology378 rank4 arm\ncompleted-validated-rank4-wins-cleaned"]
  EXP_095["EXP-095: Fresh development rank4 versus submission48 breadth check\ncompleted-validated-native-wins-both-topologies-cleaned"]
  EXP_096["EXP-096: Fixed versus decaying learning rate in rank4 on reused topologies\ncompleted-native-decay-wins-both-fixed-lr-rejected-cleaned"]
  EXP_097["EXP-097: Survivor forecast versus current archive merit in rank4\ncompleted-validated-cleaned-mixed-selection-effect"]
  EXP_098["EXP-098: Contemporary selection versus native paired repeats\ncompleted-validated-cleaned-native-retained"]
  EXP_099["EXP-099: Physical feature surrogate with whole-topology holdout\ncompleted-negative-pilot-cleaned"]
  EXP_100["EXP-100: Controlled bounded-scaling and physical-feature transfer follow-up\ncompleted-scaling-pass-physics-fail-cleaned"]
  EXP_101["EXP-101: Unweighted logit diversity versus native contemporary four-hour pairs\ncompleted-validated-cleaned-gate-failed"]
  EXP_102["EXP-102: Fresh native four-hour development baselines and continuation curves\ncompleted-validated-cleaned"]
  EXP_103["EXP-103: Initial donor joint structure under matched short native prefixes\nprepared-unrun-superseded-for-this-night"]
  EXP_104["EXP-104: Fresh geometry challenger full-horizon replication\n383-completed-validated-cleaned-384-unsubmitted"]
  EXP_105["EXP-105: Shared-runtime geometry replication383 and breadth384\ncompleted-validated-cleaned-advancement-gate-failed"]
  EXP_106["EXP-106: Reset-age mechanism diagnostics on reused383/384\ncompleted-validated-cleaned-mechanism-gate-passed"]
  EXP_107["EXP-107: Fresh four-hour reset-age development385/386\ncompleted-validated-cleaned-advancement-gate-failed"]
  EXP_109["EXP-109: Fresh four-hour fixed mixed-age population387/388\ncompleted-validated-cleaned-gate-passed"]
  EXP_110["EXP-110: Conditional fresh mixed-population replication389/390\ndeferred-by-submission-first-priority-unlaunched"]
  EXP_111["EXP-111: Conditional unchanged-survivor moment retention391/392\ndeferred-by-submission-first-priority-unlaunched"]
  EXP_112["EXP-112: Fixed mixed candidate versus submission48 on fresh393/394\ncompleted-validated-cleaned-qualification-passed"]
  EXP_113["EXP-113: Survivor-history retention on fresh395\ncompleted-validated-cleaned"]
  EXP_114["EXP-114: Native versus mixed two-hour prefix on fresh396\ncompleted-validated-cleaned"]
  EXP_116["EXP-116: Submission213 public-panel cache calibration\nfailed-zero-scoring-probe-retained-accounted"]
  EXP_116R["EXP-116R: Public-panel cache with backend-scoped diagnostic identities\nclosed-reviewed-full-prefixes-original-failure-retained-accounted"]
  EXP_117["EXP-117: Remaining public cases using established native phase validation\nsuperseded-unlaunched-by-24hour-EXP118"]
  EXP_118["EXP-118: Flight-window donor coverage and refinement with fresh full-budget comparisons\ncompleted-cluster-development-gate-passed-local-closure-pending"]
  EXP_119["EXP-119: Unlaunched calendar-cutoff removal preparation\nsuperseded-unlaunched-original-EXP118-already-running"]
  EXP_120["EXP-120: Refinement full public panel and depth versus breadth\ncompleted-cluster-validated-fourteen-runs-local-closure-pending"]
  EXP_121["EXP-121: Budget-neutral probe allocation with native and submission controls\ncompleted-reference-branch-calibration-failed-local-closure-pending"]
  EXP_122["EXP-122: Fixed refinement and native correction-clock interaction with repeat controls\ncompleted-development-gate-failed-local-closure-pending"]
  EXP_123["EXP-123: Conservative fixed refinement with numerical sensitivity gate and native repeats\ncompleted-development-gate-failed-local-closure-pending"]
  EXP_124["EXP-124: Correlated donor proposals before native refinement\ncompleted-validated-retained-gate-rejected"]
  FIXED_EXISTING_003["FIXED-EXISTING-003: Fixed proposals on420 using a verified historical native control\nrunning-scoring"]
  FIXED_REPLICATION_002["FIXED-REPLICATION-002: Two fresh matched fixed-proposal comparisons in a bounded second lane\nterminal-mixed-panel-harm-gate-failed-raw-retention-active"]
  FLIGHT_SEARCH_001["FLIGHT-SEARCH-001: Three complete search policies and reserved controls\ncompleted"]
  FOLLOWUP_WAVE_001["FOLLOWUP-WAVE-001: Matched donors and constrained power\ncompleted"]
  FRESH_PAIR_001["FRESH-PAIR-001: One fresh public-case U/N comparison\ncompleted"]
  FRESH_PANEL_001["FRESH-PANEL-001: Submission 213 versus H on new public topologies\nactive"]
  LANDSCAPE_SEARCH_002["LANDSCAPE-SEARCH-002: Post-relaxation basin transitions and persistent exploratory/quiet gradient exchange\nrunning-two-initial-arms-two-followups-queued"]
  MATURATION_SEARCH_004["MATURATION-SEARCH-004: Delayed admission of matured population offspring alongside continuing parents\nsubmitted-two-successor-arms-dependency-queued"]
  NEXT_SEARCH_001["NEXT-SEARCH-001: Proposed fixed-proposal comparison on reserved public cases\ncancelled-before-scoring"]
  NEXT_WAVE_001["NEXT-WAVE-001: Paired clock check and distinct-method screen\ncompleted"]
  OVERNIGHT_WAVE_001["OVERNIGHT-WAVE-001: Portfolio mechanism and breadth on measured cases\ncompleted"]
  POL_ADAM02["POL-ADAM02: Clipped Adam 0.2 control\nretained-control"]
  PROJECTED_SEARCH_003["PROJECTED-SEARCH-003: Normalized-coordinate spectral projected population search on native423/424 controls\nrunning-first-arm-followup-queued"]
  PROPOSAL_FOLLOWUP_001["PROPOSAL-FOLLOWUP-001: Fresh fixed-proposal replication and differential evolution hybrid\nterminal-raw-retained-de-replay-closure-pending"]
  QUOTA_DEV_001["QUOTA-DEV-001: Three measured-case Q arms\ncompleted"]
  SECOND_WAVE_001["SECOND-WAVE-001: Three complete methods on measured topology 426\ncompleted"]
  STALLED_CHAINS_001["STALLED-CHAINS-001: Main-search stalled-chain reallocation pilot\ncompleted-validated-retained"]
  STALLED_CHAINS_002["STALLED-CHAINS-002: Conditional overnight full-budget stalled-chain pair\ncompleted-validated-retained"]
  SUB_42["SUB-42: Prefix20 current reset60\nsuperseded"]
  SUB_48["SUB-48: Archive20 archive60\nevaluated-organizer-email-0.885837-rank-31-of-43"]
  ARCHITECTURE_SEARCH_001 -->|redirected_to| ARCHITECTURE_SEARCH_001R_BASIN
  ARCHITECTURE_SEARCH_001 -->|redirected_to| ARCHITECTURE_SEARCH_001R_QN
  EXP_041 -->|motivated| EXP_043
  EXP_041 -->|motivated| EXP_044
  EXP_041 -->|motivated| EXP_045
  EXP_045 -->|redirected_to| EXP_046
  EXP_046 -->|expanded_to| EXP_047
  EXP_047 -->|motivated| EXP_048
  EXP_048 -->|refined_by| EXP_049
  EXP_049 -->|retained_60_percent_for| EXP_051
  EXP_051 -->|motivated| EXP_052_053
  EXP_051 -->|motivated_initialization_screen| EXP_056
  EXP_051 -->|promoted_to| SUB_48
  EXP_051 -->|provided_submission_control_for| EXP_075
  EXP_051 -->|provided_submission_control_for| EXP_076
  EXP_051 -->|provided_submission_control_for| EXP_081
  EXP_051 -->|provided_submission_control_for| EXP_082
  EXP_052_053 -->|required_exact_prefix_test| EXP_054
  EXP_054 -->|motivated_selector_fork| EXP_055
  EXP_054 -->|retained| SUB_48
  EXP_055 -->|audited_by| EXP_061
  EXP_055 -->|retained| SUB_48
  EXP_056 -->|redirected_to_representation_test| EXP_057
  EXP_057 -->|refined_by| EXP_058
  EXP_058 -->|simplified_to| EXP_059
  EXP_059 -->|confidence_gated_by| EXP_060
  EXP_060 -->|evaluated_downstream_by| EXP_062
  EXP_062 -->|motivated_action_label_audit| EXP_063
  EXP_062 -->|retained| SUB_48
  EXP_063 -->|authorized_compatibility_preflight| EXP_064
  EXP_064 -->|cleared_paired_execution| EXP_065
  EXP_065 -->|conditional_extension_unrun| EXP_066
  EXP_065 -->|froze_posthoc_hypothesis| EXP_067
  EXP_065 -->|motivated_optimizer_state_interaction_replay| EXP_080
  EXP_065 -->|retained| SUB_48
  EXP_067 -->|left_unchanged| SUB_48
  EXP_075 -->|left_unchanged| SUB_48
  EXP_075 -->|motivated_baseline_decomposition| EXP_076
  EXP_076 -->|left_unchanged| SUB_48
  EXP_076 -->|retried_infrastructure_for| EXP_076R
  EXP_076R -->|left_unchanged| SUB_48
  EXP_081 -->|left_unchanged| SUB_48
  EXP_086 -->|motivated_scalar_comparator| EXP_088
  EXP_088 -->|motivated_replication| EXP_089
  EXP_089 -->|motivated_adaptive_allocation_test| EXP_090
  EXP_090 -->|complemented_by_starting_region_comparison| EXP_091
  EXP_090 -->|followed_by_full_public_reference_comparison| EXP_092
  EXP_092 -->|motivated| EXP_097
  EXP_092 -->|recovers_missing_rank4_arm| EXP_094
  EXP_092 -->|replicated_on_fresh_development_topologies| EXP_093
  EXP_093 -->|motivated_fresh_reference_breadth_check| EXP_095
  EXP_093 -->|motivated_learning_rate_ablation| EXP_096
  EXP_098 -->|motivated_contemporary_native_control| EXP_101
  EXP_099 -->|motivated_scaling_diagnostic| EXP_100
  EXP_101 -->|replicated_on_fresh_development_topologies| EXP_104
  EXP_102 -->|provides_native_baselines| EXP_104
  EXP_105 -->|motivated_distinct_reset_age_intervention| EXP_106
  EXP_106 -->|passed_mechanism_gate_for_full_fresh_comparison| EXP_107
  EXP_107 -->|opposite_topology_effects_motivate_fixed_mixed_population| EXP_109
  EXP_109 -->|alternative_only_if_valid_full_development_fails| EXP_111
  EXP_109 -->|conditional_on_full_development_gate| EXP_110
  EXP_109 -->|unchanged-candidate-new-old-submission-comparison| EXP_112
  EXP_112 -->|exact_qualified_submission_benchmark| EXP_116
  EXP_112 -->|produced-submitted-policy-tested-by| FRESH_PANEL_001
  EXP_112 -->|submitted-policy-reference-for| OVERNIGHT_WAVE_001
  EXP_112 -->|unchanged_submission_candidate_followup| EXP_113
  EXP_112 -->|unchanged_submission_candidate_followup| EXP_114
  EXP_116 -->|reviewed_cross_backend_identity_validator_repair| EXP_116R
  EXP_116R -->|remaining_cases_after_validated_calibration| EXP_117
  FIXED_REPLICATION_002 -->|motivated| ARCHITECTURE_SEARCH_001
  FOLLOWUP_WAVE_001 -->|provides-H-reference-for| FRESH_PANEL_001
  NEXT_SEARCH_001 -->|pivoted-to| QUOTA_DEV_001
  NEXT_WAVE_001 -->|motivated| FOLLOWUP_WAVE_001
  POL_ADAM02 -->|control_for| EXP_041
  PROPOSAL_FOLLOWUP_001 -->|motivated| FIXED_EXISTING_003
  QUOTA_DEV_001 -->|followed-by| SECOND_WAVE_001
  SECOND_WAVE_001 -->|motivated| NEXT_WAVE_001
  SUB_42 -->|superseded_by| SUB_48
```

Machine-readable current records: [`current_campaigns.json`](../../research_artifact/catalog/current_campaigns.json).
