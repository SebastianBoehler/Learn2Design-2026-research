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
| `FRESH-PANEL-001` | failed | [protocol](../../lab/fresh_panel/preregistration.md) · [record](../../docs/research/2026-09-26-fresh-panel-validation-failure.md) | `3af0ffbd50c7` | failed-job-raw-retained-independent-audit |
| `FRESH-PANEL-H-001` | failed | [protocol](../../lab/fresh_panel_h/preregistration.md) · [record](../../docs/research/2026-09-27-fresh-panel-h-results.md) | `fd2a77ee944c` | three-validated-pairs-one-provisional-curve-finalization-failure |
| `FRESH-PANEL-FU-001` | completed | [protocol](../../lab/fresh_panel_fu/preregistration.md) · [record](../../docs/research/2026-09-27-fresh-panel-fu-results.md) | `cc486a0a7f6a` | local-raw-retained-eight-validated-full-arms |
| `SUNDAY-POWER-001` | completed | [protocol](../../lab/sunday_power/preregistration.md) · [record](../../docs/research/2026-09-27-sunday-final-review.md) | `ffaf0930b9be` | all-fifteen-retained-eight-full-outcomes-six-local-valid-two-reconstruction-discrepancies |
| `NIGHT-REFINE-001` | completed | [protocol](../../lab/night_refine/preregistration.md) · [record](../../docs/research/2026-09-28-night-refine-final-results.md) | `eeae3efecbc5` | all-seventeen-retained-twelve-validated-full-endpoints |
| `DEADLINE-PANEL-20260928` | completed | [protocol](../../docs/research/2026-09-28-deadline-campaign.md) · [record](../../docs/research/2026-09-29-deadline-final-results.md) | `ecf18801de6f` | all-eighteen-retained-twelve-validated-full-endpoints-nomination-only |
| `ROUND3-REPEAT-20260930` | completed | [protocol](../../docs/research/evidence/2026-09-30-round3-repeat-plan.json) · [record](../../docs/research/2026-09-30-round3-repeat-final-results.md) | `4f9cb34cdaa0` | all-four-retained-frozen-validated-full-endpoints-and-exact-terminal-accounting |
| `FINAL-FOUR-20261001` | completed | [protocol](../../docs/research/final-round-20261001/schedule.md) · [record](../../docs/research/final-round-20261001/four-base-results.md) | `83d4bfdcf251` | nine-complete-science-arms-five-qualifications-frozen-validated-all-six-exact-jobs-terminal-451-files-retained-N-B-full-four-base-panel-SG-R2-failures-preserved |
| `FINAL-FOUR-SGR-20261001` | completed | [protocol](../../docs/research/final-round-20261001/replacement.md) · [record](../../docs/research/final-round-20261001/final-results.md) | `ce2b229ecad5` | all-seven-jobs-terminal-551-files-retained-twelve-full-science-six-separate-qualifications-frozen-validated-original-failures-preserved-common-J2-J3-J4-paired-and-seed-analysis-complete |
| `OCTOBER2-20261002` | completed | [protocol](../../docs/research/review-20261002/schedule.md) · [record](../../docs/research/review-20261002/final-results.md) | `4ce73d8b8c81` | nine-full-science-three-own-qualifications-frozen-validated-four-executed-source-bundles-retained-all-fifteen-jobs-terminal-selected-replication-separate-two-fresh-topologies |
| `OCTOBER3-20261003` | failed | [protocol](../../docs/research/review-20261003/schedule.md) · [record](../../docs/research/review-20261003/launch.md) | `1d484a5a6b10` | all-four-original-CPU-jobs-terminal-first-startup-failure-plus-three-approved-cancellations-zero-GPU-work-original-source-and-accounting-retained |
| `OCTOBER3B-20261003` | active | [protocol](../../docs/research/review-20261003/schedule.md) · [record](../../docs/research/review-20261003/auth-restored-results-20261006.md) | `2c174791328f` | SSH restored atOctober6 10:47Berlin; exact source/nonce/target/ownership/accounting pass. Original56/64; W4eight full arms and allfive qualifications EXACT isolated local replay. L1repeat N0.16240131661957008 beats SGR0.1671699578500521; two-seed means N0.16113900159180006/SGR0.2084474985363559. GADE3/9 remote validated, allraw hash-downloaded and endpoints exact; strictlocalbitwise method replay unvalidated. GADE-S3 1.4274570652033471 loses allthree W1L3anchors; S4 actualstarted10:42:23.042355. Allfive GPUlanes RUNNING; noallocation closure. Running raw/final accounting pending. Allprotected sources/N366 preserved; budgets/cutoffs/fullhorizons unchanged; heartbeat ACTIVE. |
| `FIFTH-20261003` | failed | [protocol](../../docs/research/review-20261003/fifth-lane.md) · [record](../../docs/research/review-20261003/fifth-lane.md) | `73902f65a16d` | All three ownjobs terminal,871GPU seconds,zero fullscience;600-second qualification optimizer returned with100trials8improvingfeasiblechildren4verifiedupdates; originalvalidator TypeError encoded-infinity; ownsource/raw68fileshashretained; repairedisolatedreplay validateswithoutnewObjectivecalls |
| `FIFTH2-20261003` | active | [protocol](../../docs/research/review-20261003/fifth-lane.md) · [record](../../docs/research/review-20261003/fifth-lane.md) | `804176af1943` | prepared-only-source804176af-authorization-FALSE-no-jobs-admission-window-expired-October4-0035-Berlin-specific-relaunch-question-unanswered-no-automatic-extension |
| `FIFTH3-20261004` | completed | [protocol](../../docs/research/review-20261003/fifth-lane-relaunch-20261004.md) · [record](../../docs/research/review-20261003/fifth-lane-results-20261004.md) | `7f0b72f0dc7c` | Three full14400-second science arms and600-second qualification own-frozen isolated replay exact;87 science files,29 qualification files,60 terminal allocation files with overlaps,90 source files. Nine complete curves exact endpoints;zero new Objective calls. All own jobs terminal, exact ownership/source/nonce/accounting/runtime/driver checks pass. H10 separate from selected matched historical contexts; original W3/W4 managers pending, heartbeat active. Full repository audit2149 passed,3 expected fixture warnings,154.22seconds;169 local document links and artifact/doctor/23-campaign graph/compile/diff/source/hash checks pass. |
| `PBS-20261004` | completed | [protocol](../../docs/research/review-20261003/block-basin-overnight.md) · [record](../../docs/research/review-20261003/block-basin-results-20261005.md) | `48ff85be6c85` | Both full science arms and qualification EXACT own-frozen local replay; all3 jobs COMPLETED0:0. Selected W2L3/W2L4 endpoints0.44493178357691315/0.5494785409535149 lose all3 respective anchors;8complete matched curves exact. 290unique result/allocation files plus92source preserved; exact runtime/terminal/driver/source/nonce/accounting verified,0newObjectivecalls. Actual29698GPU seconds within36240cap; closed before09Berlin. 32267/27302accepted merit moves,72replayed transitions each,0gradients/0renewals; renewal unexercised. Original W3 running and W4 pending; heartbeat ACTIVE. |
| `GHB-20261005` | failed | [protocol](../../docs/research/review-20261003/gradient-hop-pilot-20261005.md) · [record](../../docs/research/review-20261003/gradient-hop-pilot-20261005.md) | `654d46e45164` | All3own jobs terminal: manager2941250/GPU2941259FAILED1:0;infra2941252COMPLETED0:0. Actual209GPU seconds. Own95source and51failure files hash-preserved; own frozen terminal/runtime checks and expected qualification rejection replay with zeroObjective calls. Q partial1.689seconds is not valid endpoint;0fullscience arms. Local writable-array repair passes2177tests/3warnings; corrected isolated package prepared. GHB2 proposal FALSE/unsubmitted, cumulative ceiling53249below54000. Original40/64 independently active. The unapproved GHB2 latest-start window October5 16:30Berlin expired unsubmitted; prepared package and FALSE proposal preserved, no extension. |
| `GADE-20261005` | active | [protocol](../../docs/research/review-20261003/gradient-de-lane-20261005.md) · [record](../../docs/research/review-20261003/auth-restored-results-20261006.md) | `f7180248127f` | SSH restored atOctober6 10:47Berlin; exact source/nonce/target/ownership/accounting pass. Original56/64; W4eight full arms and allfive qualifications EXACT isolated local replay. L1repeat N0.16240131661957008 beats SGR0.1671699578500521; two-seed means N0.16113900159180006/SGR0.2084474985363559. GADE3/9 remote validated, allraw hash-downloaded and endpoints exact; strictlocalbitwise method replay unvalidated. GADE-S3 1.4274570652033471 loses allthree W1L3anchors; S4 actualstarted10:42:23.042355. Allfive GPUlanes RUNNING; noallocation closure. Running raw/final accounting pending. Allprotected sources/N366 preserved; budgets/cutoffs/fullhorizons unchanged; heartbeat ACTIVE. |
| `MTB-20261006` | active | [protocol](../../docs/research/review-20261006/sixth-lane-protocol.md) · [record](../../docs/research/review-20261006/sixth-lane-launch.md) | `ac1d86656534` | source-frozen-and-durable-manager/GPU-running; infrastructure-passed; optical-qualification-underway |

Exact local retention paths and counts are listed in `catalog/current_campaigns.json`; some retained bytes are intentionally local and are not present in a clean clone.

```mermaid
flowchart TD
  ARCHITECTURE_SEARCH_001["ARCHITECTURE-SEARCH-001: Batched quasi-Newton and persistent basin portfolio on two reused native controls\nbasin424-complete-summary-verified-raw-transfer-pending"]
  ARCHITECTURE_SEARCH_001R_BASIN["ARCHITECTURE-SEARCH-001R-BASIN: Prepared numerical guard replacement for queued BASIN423\nterminal-curve-state-replay-verified-raw-retention-pending"]
  ARCHITECTURE_SEARCH_001R_QN["ARCHITECTURE-SEARCH-001R-QN: QN-only numerical initialization validation repair\nboth-arms-terminal-curves-verified-raw-retention-pending"]
  CMA_POPULATION_001["CMA-POPULATION-001: Adaptive CMA proposal populations before complete native refinement\nfailed-wrapper-contract-validated-followups-skipped"]
  CMA_POPULATION_001R["CMA-POPULATION-001R: Preserved-fingerprint repair of adaptive CMA proposal comparison\ncompleted-validated-retained-gate-rejected"]
  DEADLINE_PANEL_20260928["DEADLINE-PANEL-20260928: Fresh S/N panel and full-budget initial-refinement comparison\ncompleted"]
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
  FIFTH_20261003["FIFTH-20261003: Additional overnight F5 feasible archive rescue pilot\nfailed"]
  FIFTH2_20261003["FIFTH2-20261003: Prepared F5 validator repair awaiting specific relaunch approval\nactive"]
  FIFTH3_20261004["FIFTH3-20261004: October 4 authorized repaired fifth-lane relaunch\ncompleted"]
  FINAL_FOUR_20261001["FINAL-FOUR-20261001: Four fresh bases and predeclared N/SG seed replication\ncompleted"]
  FINAL_FOUR_SGR_20261001["FINAL-FOUR-SGR-20261001: One repaired SG replacement on original J2/J3/J4\ncompleted"]
  FIXED_EXISTING_003["FIXED-EXISTING-003: Fixed proposals on420 using a verified historical native control\nrunning-scoring"]
  FIXED_REPLICATION_002["FIXED-REPLICATION-002: Two fresh matched fixed-proposal comparisons in a bounded second lane\nterminal-mixed-panel-harm-gate-failed-raw-retention-active"]
  FLIGHT_SEARCH_001["FLIGHT-SEARCH-001: Three complete search policies and reserved controls\ncompleted"]
  FOLLOWUP_WAVE_001["FOLLOWUP-WAVE-001: Matched donors and constrained power\ncompleted"]
  FRESH_PAIR_001["FRESH-PAIR-001: One fresh public-case U/N comparison\ncompleted"]
  FRESH_PANEL_001["FRESH-PANEL-001: Submission 213 versus H on new public topologies\nfailed"]
  FRESH_PANEL_FU_001["FRESH-PANEL-FU-001: Four public cases with unchanged U and F challengers against retained S\ncompleted"]
  FRESH_PANEL_H_001["FRESH-PANEL-H-001: Four H continuations matched to retained public controls\nfailed"]
  GADE_20261005["GADE-20261005: Independent gradient-assisted differential evolution on nine known contexts\nactive"]
  GHB_20261005["GHB-20261005: Independent gradient-guided basin-hopping three-arm pilot October5\nfailed"]
  LANDSCAPE_SEARCH_002["LANDSCAPE-SEARCH-002: Post-relaxation basin transitions and persistent exploratory/quiet gradient exchange\nrunning-two-initial-arms-two-followups-queued"]
  MATURATION_SEARCH_004["MATURATION-SEARCH-004: Delayed admission of matured population offspring alongside continuing parents\nsubmitted-two-successor-arms-dependency-queued"]
  MTB_20261006["MTB-20261006: Four complete contexts for measured batched L-BFGS basin recovery\nactive"]
  NEXT_SEARCH_001["NEXT-SEARCH-001: Proposed fixed-proposal comparison on reserved public cases\ncancelled-before-scoring"]
  NEXT_WAVE_001["NEXT-WAVE-001: Paired clock check and distinct-method screen\ncompleted"]
  NIGHT_REFINE_001["NIGHT-REFINE-001: Independent incumbent refinement with matched controls and fresh cases\ncompleted"]
  OCTOBER2_20261002["OCTOBER2-20261002: Three-method full-budget replication on selected J2 and fresh K2/K3\ncompleted"]
  OCTOBER3_20261003["OCTOBER3-20261003: Four-wave fresh-panel schedule through October 7\nfailed"]
  OCTOBER3B_20261003["OCTOBER3B-20261003: Corrected four-wave fresh-panel schedule through October 7\nactive"]
  OVERNIGHT_WAVE_001["OVERNIGHT-WAVE-001: Portfolio mechanism and breadth on measured cases\ncompleted"]
  PBS_20261004["PBS-20261004: Independent physical block basin search overnight October4–5\ncompleted"]
  POL_ADAM02["POL-ADAM02: Clipped Adam 0.2 control\nretained-control"]
  PROJECTED_SEARCH_003["PROJECTED-SEARCH-003: Normalized-coordinate spectral projected population search on native423/424 controls\nrunning-first-arm-followup-queued"]
  PROPOSAL_FOLLOWUP_001["PROPOSAL-FOLLOWUP-001: Fresh fixed-proposal replication and differential evolution hybrid\nterminal-raw-retained-de-replay-closure-pending"]
  QUOTA_DEV_001["QUOTA-DEV-001: Three measured-case Q arms\ncompleted"]
  ROUND3_REPEAT_20260930["ROUND3-REPEAT-20260930: Four second-seed N/R repeats on F1 and F3\ncompleted"]
  SECOND_WAVE_001["SECOND-WAVE-001: Three complete methods on measured topology 426\ncompleted"]
  STALLED_CHAINS_001["STALLED-CHAINS-001: Main-search stalled-chain reallocation pilot\ncompleted-validated-retained"]
  STALLED_CHAINS_002["STALLED-CHAINS-002: Conditional overnight full-budget stalled-chain pair\ncompleted-validated-retained"]
  SUB_42["SUB-42: Prefix20 current reset60\nsuperseded"]
  SUB_48["SUB-48: Archive20 archive60\nevaluated-organizer-email-0.885837-rank-31-of-43"]
  SUNDAY_POWER_001["SUNDAY-POWER-001: Submitted mixed-clock policy with bounded optical interventions\ncompleted"]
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
  FIFTH_20261003 -->|validator-repair-prepared-not-launched| FIFTH2_20261003
  FIFTH2_20261003 -->|expired-preparation-followed-by-new-human-authorized-relaunch| FIFTH3_20261004
  FIFTH3_20261004 -->|motivated-new-distinct-search| PBS_20261004
  FINAL_FOUR_20261001 -->|followed-by| FINAL_FOUR_SGR_20261001
  FINAL_FOUR_SGR_20261001 -->|motivated-replication| OCTOBER2_20261002
  FIXED_REPLICATION_002 -->|motivated| ARCHITECTURE_SEARCH_001
  FOLLOWUP_WAVE_001 -->|provides-H-reference-for| FRESH_PANEL_001
  FRESH_PANEL_001 -->|retained-controls-for| FRESH_PANEL_FU_001
  FRESH_PANEL_001 -->|retained-controls-for| FRESH_PANEL_H_001
  FRESH_PANEL_001 -->|retained-controls-for| SUNDAY_POWER_001
  FRESH_PANEL_H_001 -->|motivated| FRESH_PANEL_FU_001
  FRESH_PANEL_H_001 -->|motivated| SUNDAY_POWER_001
  GADE_20261005 -->|controller-lineage-and-finite-gradient-review-for-independent-policy| MTB_20261006
  NEXT_SEARCH_001 -->|pivoted-to| QUOTA_DEV_001
  NEXT_WAVE_001 -->|motivated| FOLLOWUP_WAVE_001
  OCTOBER2_20261002 -->|motivated-fresh-breadth-and-seed-replication| OCTOBER3_20261003
  OCTOBER3_20261003 -->|startup-corrected-with-new-approved-identities| OCTOBER3B_20261003
  OCTOBER3B_20261003 -->|retained-N-controls-and-raw-evidence-for-new-authorized-policy| GADE_20261005
  OCTOBER3B_20261003 -->|retained-historical-N-anchors-for-four-exposed-complete-contexts| MTB_20261006
  OCTOBER3B_20261003 -->|separate-authorized-follow-up-mechanism-pilot| FIFTH_20261003
  PBS_20261004 -->|mechanism-lessons-and-public-resource-helper-lineage| GADE_20261005
  PBS_20261004 -->|motivated-independent-gradient-hop-pilot| GHB_20261005
  POL_ADAM02 -->|control_for| EXP_041
  PROPOSAL_FOLLOWUP_001 -->|motivated| FIXED_EXISTING_003
  QUOTA_DEV_001 -->|followed-by| SECOND_WAVE_001
  SECOND_WAVE_001 -->|motivated| NEXT_WAVE_001
  SUB_42 -->|superseded_by| SUB_48
  SUNDAY_POWER_001 -->|motivated-independent-refinement| NIGHT_REFINE_001
```

Machine-readable current records: [`current_campaigns.json`](../../research_artifact/catalog/current_campaigns.json).
