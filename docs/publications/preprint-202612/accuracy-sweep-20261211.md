# Learn2Design accuracy sweep · 2026-12-11

79 change-log entries across 15 files, including three dated corrections. File references point to the revised lines. Ledger IDs refer to the [claim ledger](claim-ledger.md). The [preprint critique](critique.md) supplies the broader scoping checks.

## Changes

| File and line | Before → after | Evidence |
|---|---|---|
| [`.claude/skills/l2d-research/SKILL.md:3`](../../../.claude/skills/l2d-research/SKILL.md#L3) | Skill frontmatter rewarded early loss → align with official four-hour endpoint target. | [`docs/scoring.md`](../../scoring.md), [`lab/agentkit/project.json`](../../../lab/agentkit/project.json) |
| [`.claude/skills/l2d-research/SKILL.md:13`](../../../.claude/skills/l2d-research/SKILL.md#L13) | Global40 called best and family floor asserted → identify BASE and point to the current scoped readout. | [`lab/agentkit/project.json`](../../../lab/agentkit/project.json), Ledger F2, G8, G9 |
| [`.claude/skills/l2d-research/SKILL.md:27`](../../../.claude/skills/l2d-research/SKILL.md#L27) | Screen horizon, basin inference and null generalized → scope all three to their evidence. | [`lab/agentkit/gate.py`](../../../lab/agentkit/gate.py), [`lab/agentkit/score.py`](../../../lab/agentkit/score.py), Ledger D2 |
| [`.claude/skills/l2d-research/SKILL.md:30`](../../../.claude/skills/l2d-research/SKILL.md#L30) | Mandatory fixed draw count and pass-only confirm wording → choose a comparable schedule and describe the screen criterion. | [`lab/agentkit/gate.py`](../../../lab/agentkit/gate.py), [`lab/agentkit/confirm.py`](../../../lab/agentkit/confirm.py), Ledger F2 |
| [`.claude/skills/l2d-research/SKILL.md:34`](../../../.claude/skills/l2d-research/SKILL.md#L34) | Endpoint label presented as a mechanism → describe the diagnostic and evidence needed for attribution. | [`lab/agentkit/basins.py`](../../../lab/agentkit/basins.py), Ledger D2 |
| [`.claude/skills/l2d-research/SKILL.md:39`](../../../.claude/skills/l2d-research/SKILL.md#L39) | Fixed stale caps, universal r4 gate and automatic push → config, actual holdout gate and separate authority. | [`lab/agentkit/project.json`](../../../lab/agentkit/project.json), [`lab/agentkit/confirm.py`](../../../lab/agentkit/confirm.py), [`AGENTS.md`](../../../AGENTS.md), git remote -v |
| [`.claude/skills/l2d-research/references/commands.md:13`](../../../.claude/skills/l2d-research/references/commands.md#L13) | Missing stages/cluster and unscoped seed override → match the CLI. | [`lab/agentkit/__main__.py`](../../../lab/agentkit/__main__.py), [`lab/agentkit/project.json`](../../../lab/agentkit/project.json) |
| [`.claude/skills/l2d-research/references/commands.md:17`](../../../.claude/skills/l2d-research/references/commands.md#L17) | Command summary implied a 300-s filter for r4 → list stage-specific behavior. | [`lab/agentkit/project.json`](../../../lab/agentkit/project.json), [`lab/agentkit/gate.py`](../../../lab/agentkit/gate.py) |
| [`.claude/skills/l2d-research/references/commands.md:18`](../../../.claude/skills/l2d-research/references/commands.md#L18) | Auto criterion missing → list the default option. | [`lab/agentkit/__main__.py`](../../../lab/agentkit/__main__.py) |
| [`.claude/skills/l2d-research/references/commands.md:23`](../../../.claude/skills/l2d-research/references/commands.md#L23) | Checkpoint comparison unlabeled → state bounds. | Ledger A4, [`lab/agentkit/gap.py`](../../../lab/agentkit/gap.py) |
| [`AGENTS.md:13`](../../../AGENTS.md#L13) | Old report source → corrected arXiv draft. | [`technical_report/arxiv/main.tex`](../../../technical_report/arxiv/main.tex) |
| [`AGENTS.md:32`](../../../AGENTS.md#L32) | No central remote mapping → record the public research remote, read-only organizers' remote and push authority. | git remote -v, [Public research repository](https://github.com/SebastianBoehler/Learn2Design-2026-research) |
| [`README.md:13`](../../../README.md#L13) | One report named → identify the submitted report and the working draft by provenance. | [`technical_report/submission-20261104/report.pdf`](../../../technical_report/submission-20261104/report.pdf), [`technical_report/arxiv/main.tex`](../../../technical_report/arxiv/main.tex) |
| [`README.md:36`](../../../README.md#L36) | Claim that decision receipts are all tracked → describe selected public retention and local raw paths. | [`research_artifact/catalog/current_campaigns.json`](../../../research_artifact/catalog/current_campaigns.json), [`submissions/final-629/receipt-629.json`](../../../submissions/final-629/receipt-629.json) |
| [`README.md:77`](../../../README.md#L77) | Unqualified exact drop-in and installation under the old name → public difo source, legacy campaign dependency and PyPI availability. | [difo](https://github.com/SebastianBoehler/difo), [`pyproject.toml`](../../../pyproject.toml), [`docs/publications/numbers.yaml (difo.model_departures)`](../numbers.yaml), [PyPI metadata](https://pypi.org/pypi/differometor-fast/json) (HTTP 404 on December 11) |
| [`STATUS.md:1`](../../../STATUS.md#L1) | Header led directly into Dec 6 scheduler snapshot → add December 11 readout with final result, repeated development result and plan. | Ledger A1, B5, F2, [`docs/publications/preprint-202612/plan.md`](plan.md), Owner's December 11 embargo confirmation |
| [`docs/agents/research-approach.md:3`](../../agents/research-approach.md#L3) | October revision date → date the current evidence review. | [`docs/publications/preprint-202612/claim-ledger.md`](claim-ledger.md), [`docs/publications/preprint-202612/critique.md`](critique.md) |
| [`docs/agents/research-approach.md:206`](../../agents/research-approach.md#L206) | N/449 called current → distinguish final submission 629, the upload snapshot and the official result. | [`submissions/current/manifest.json`](../../../submissions/current/manifest.json), [`submissions/final-629/receipt-629.json`](../../../submissions/final-629/receipt-629.json), Ledger A1, B5 |
| [`docs/agents/research-approach.md:273`](../../agents/research-approach.md#L273) | Global40 named the sole four-hour gain → identify it as the reference used by later repeat batches. | [`lab/agentkit/project.json`](../../../lab/agentkit/project.json), Ledger F2 |
| [`docs/agents/research-approach.md:278`](../../agents/research-approach.md#L278) | Claim that no optimizer is described publicly → cite first place's VALLEY paper and scope what score-only data can tell us. | [VALLEY paper](https://arxiv.org/abs/2612.12932), Ledger U4 |
| [`docs/agents/research-approach.md:340`](../../agents/research-approach.md#L340) | Direct A100-to-H100 result transfer → retain the dated throughput observation and require matched hardware evidence. | [`docs/research/2026-10-11-handoff-fable.md`](../../research/2026-10-11-handoff-fable.md), [`docs/research/2026-11-01-leonardo-q5-result.md`](../../research/2026-11-01-leonardo-q5-result.md) |
| [`docs/agents/research-approach.md:345`](../../agents/research-approach.md#L345) | 22×, universal throughput ranking and single early-gap story → ≈24× for S2fT with separate leader trajectories. | Ledger A2–A4, C4, [`docs/publications/preprint-202612/critique.md`](critique.md) |
| [`docs/agents/research-approach.md:354`](../../agents/research-approach.md#L354) | Necessary conditions for generation asserted → tested short screen and untested alternatives. | Ledger E5, U2 |
| [`docs/agents/research-approach.md:370`](../../agents/research-approach.md#L370) | Full-grid checks said to only polish → report the observed early fade and distinguish endpoint routes from cut ancestry. | Ledger D2, D12, U3, [`docs/research/2026-12-05-approach-review.md`](../../research/2026-12-05-approach-review.md) |
| [`docs/agents/research-approach.md:386`](../../agents/research-approach.md#L386) | Retention declared the only lever → scope the observation to the recorded AN1 pipeline. | [`docs/research/2026-12-01-an1-patterns.md`](../../research/2026-12-01-an1-patterns.md) |
| [`docs/agents/research-approach.md:424`](../../agents/research-approach.md#L424) | December 3 gate and Adam plateau presented as general limits → scope to benchmarked panels and later four-hour reskeep256 evidence. | Ledger F2, G8, G9, [`docs/research/2026-11-30-pb1-result.md`](../../research/2026-11-30-pb1-result.md), [`docs/research/2026-12-05-approach-review.md`](../../research/2026-12-05-approach-review.md), [`docs/publications/preprint-202612/critique.md`](critique.md) |
| [`docs/agents/research-approach.md:446`](../../agents/research-approach.md#L446) | One endpoint named a ceiling → bound the claim to DM2's tested moves. | [`docs/research/2026-10-31-dm2-ts1-result.md`](../../research/2026-10-31-dm2-ts1-result.md) |
| [`docs/agents/research-approach.md:494`](../../agents/research-approach.md#L494) | Census called universal phase locking and Adam inability → name selected panel, component dependence and observed intervention. | Ledger E3, E4, G4 |
| [`docs/agents/research-approach.md:501`](../../agents/research-approach.md#L501) | Mandatory resonance for every library-free method → measured positive control. | Ledger E3 |
| [`docs/agents/research-approach.md:518`](../../agents/research-approach.md#L518) | Gap attributed only to main loop → distinguish H2H comparison from VALLEY's reported ablations. | [`docs/research/2026-11-05-h2h-result.md`](../../research/2026-11-05-h2h-result.md), [VALLEY paper](https://arxiv.org/abs/2612.12932), [`docs/publications/preprint-202612/critique.md`](critique.md) |
| [`docs/agents/research-approach.md:524`](../../agents/research-approach.md#L524) | Unqualified coarse rank agreement and tie with seament → scope the sample, note the deep-rank counterexample and upper bound. | Ledger A4, D1, D6, D12, [`docs/research/2026-11-26-hx1-result.md`](../../research/2026-11-26-hx1-result.md) |
| [`docs/publications/README.md:3`](../README.md#L3) | All outputs claimed to read shared inputs → describe the registry and verify embedded values. | [`docs/publications/check_numbers.py`](../check_numbers.py), [`docs/talk-20261211/workshop-presentation/slides.py`](../../talk-20261211/workshop-presentation/slides.py), [`technical_report/arxiv/main.tex`](../../../technical_report/arxiv/main.tex) |
| [`docs/publications/README.md:6`](../README.md#L6) | Embargo/current-target table → distinguish dated plans, embargo lift and current publication gate. | Owner's December 11 embargo confirmation, [`docs/publications/preprint-202612/plan.md`](plan.md) |
| [`docs/publications/README.md:15`](../README.md#L15) | Old simulator paths and pending public release → current public difo code and dated manuscript target. | [difo](https://github.com/SebastianBoehler/difo), [`docs/publications/numbers.yaml (difo)`](../numbers.yaml) |
| [`docs/publications/README.md:16`](../README.md#L16) | Draft described as free to release → reference the owner's current hold on manuscript work. | [`docs/publications/preprint-202612/plan.md`](plan.md) |
| [`docs/publications/README.md:18`](../README.md#L18) | Cross-family gain stated as contribution → label proposed research question. | [`docs/publications/preprint-202612/plan.md`](plan.md), Ledger U4 |
| [`docs/publications/README.md:24`](../README.md#L24) | Guaranteed locks, universal early gap and speed ranking, causal coarse-first and squeezing claims → scope each to its measured panel, clock and intervention. | Ledger A1–A4, C4, D3–D5, E3, E4, G4, G5, [`docs/publications/preprint-202612/critique.md`](critique.md) |
| [`docs/publications/README.md:32`](../README.md#L32) | 10-of-50 subset → independent grid over the same band. | Ledger D6 |
| [`docs/publications/README.md:35`](../README.md#L35) | 22× shorthand → distinguish the two evaluation-count ratios. | Ledger C4, C5 |
| [`docs/publications/README.md:36`](../README.md#L36) | Checker implied a semantic audit of all numbers → describe decimal string check. | [`docs/publications/check_numbers.py`](../check_numbers.py) |
| [`docs/publications/numbers.yaml:2`](../numbers.yaml#L2) | Challenge tags implied an active embargo → retain provenance tags and document the lift. | Owner's December 11 embargo confirmation, [`docs/publications/README.md`](../README.md) |
| [`docs/publications/numbers.yaml:6`](../numbers.yaml#L6) | Derived figure or dated-note references for rank, mean and top-three results → official release CSVs. | Ledger A1, A2 |
| [`docs/publications/numbers.yaml:14`](../numbers.yaml#L14) | Early leader story lacked scoped registry values → record official ten-case checkpoint upper bounds. | Ledger A3, A4, [`.journal/day-review-20261011/fused2/data/official-round4/checkpoint_summary.csv`](../../../.journal/day-review-20261011/fused2/data/official-round4/checkpoint_summary.csv) |
| [`docs/publications/numbers.yaml:23`](../numbers.yaml#L23) | Rerun row cited the note that carried 22× → cite retained evaluation counts directly, preserving the previous corrected number. | Ledger C4 |
| [`docs/publications/numbers.yaml:35`](../numbers.yaml#L35) | Rank-agreement sample listed without feasibility/timing → specify the shallow feasible comparison and cite raw, preserving the grid correction. | Ledger D1, D6, D12 |
| [`docs/publications/numbers.yaml:42`](../numbers.yaml#L42) | Universal squeezer claim → tested endpoints. | Ledger G5 |
| [`docs/publications/numbers.yaml:43`](../numbers.yaml#L43) | Hypothetical fifth-place finish → descriptive insertion interval and fixed charge. | Ledger F1, F2 |
| [`docs/publications/numbers.yaml:57`](../numbers.yaml#L57) | Timeless best-ever label → identify PB1 snapshot, separate from December census. | [`docs/research/2026-11-30-pb1-protocol.md`](../../research/2026-11-30-pb1-protocol.md), Ledger G8 |
| [`docs/publications/numbers.yaml:68`](../numbers.yaml#L68) | 0.105 fell outside literal 0.1 threshold → mark it approximate. | Ledger G1 |
| [`docs/publications/numbers.yaml:80`](../numbers.yaml#L80) | ST1 row sources pointed to dated summary lines → link frozen starts and readout, preserving the earlier panel correction. | Ledger G8, G9 |
| [`docs/publications/numbers.yaml:86`](../numbers.yaml#L86) | Deep-design mechanism without a panel limit → name the dissected family. | Ledger G5 |
| [`docs/publications/numbers.yaml:88`](../numbers.yaml#L88) | Universal four-arm limit → restrict the bound to the idealized coherent-input model. | Ledger G6 |
| [`docs/publications/numbers.yaml:98`](../numbers.yaml#L98) | Audition described as halving to 16 → identify fixed donor cuts, exempt starts and final admission. | Ledger B2, [`submissions/final-629/submission.py`](../../../submissions/final-629/submission.py) |
| [`docs/research/2026-10-30-final-round-gap.md:3`](../../research/2026-10-30-final-round-gap.md#L3) | Dated 22× and causal gap accounting → add correction for actual logged counts, bounds and attribution. | Ledger A4, C4, G8, U1 |
| [`docs/research/2026-11-05-h2h-result.md:3`](../../research/2026-11-05-h2h-result.md#L3) | Gap attributed only to main loop → add correction for unisolated factors and first-place evidence. | [`docs/publications/preprint-202612/critique.md`](critique.md), [VALLEY paper](https://arxiv.org/abs/2612.12932) |
| [`docs/research/2026-11-29-st1-result.md:3`](../../research/2026-11-29-st1-result.md#L3) | Unqualified deepest starts and family floor → add correction naming ST1 and tested optimizer. | Ledger G8, G9, [`docs/publications/preprint-202612/critique.md`](critique.md) |
| [`docs/talk-20261211/README.md:4`](../../talk-20261211/README.md#L4) | Instruction to send the deck → identify the dated workshop export with its scope in the following lines. | [`docs/talk-20261211/workshop-presentation/slides.py`](../../talk-20261211/workshop-presentation/slides.py), Ledger F2 |
| [`docs/talk-20261211/README.md:6`](../../talk-20261211/README.md#L6) | Conflicting slide numerals → name the two visuals to locate their evidence. | [`docs/talk-20261211/workshop-presentation/slides.py`](../../talk-20261211/workshop-presentation/slides.py), [`docs/publications/numbers.yaml`](../numbers.yaml) |
| [`docs/talk-20261211/README.md:7`](../../talk-20261211/README.md#L7) | Blanket deck verification claim → document the scope of its most consequential comparison. | Ledger F1, F2 |
| [`docs/talk-20261211/README.md:11`](../../talk-20261211/README.md#L11) | Pending-publication QR and unqualified print artifact → current link and printed split-caption correction. | [Public research repository](https://github.com/SebastianBoehler/Learn2Design-2026-research), Ledger F3 |
| [`lab/README.md:77`](../../../lab/README.md#L77) | Unqualified basin and null wording → identify the endpoint diagnostic and comparator coverage. | [`lab/agentkit/basins.py`](../../../lab/agentkit/basins.py), Ledger D2 |
| [`lab/README.md:95`](../../../lab/README.md#L95) | Manual audit command omitted two test suites → match the Makefile. | [`Makefile`](../../../Makefile) |
| [`lab/agentkit/README.md:27`](../../../lab/agentkit/README.md#L27) | Global40 as best, 0.24 gap and family floor → name BASE, reskeep256 repeated means, leaderboard scope and VALLEY source. | [`lab/agentkit/project.json`](../../../lab/agentkit/project.json), Ledger A2–A4, F2, G8, G9, [`lab/agentkit/gap.py`](../../../lab/agentkit/gap.py), [VALLEY paper](https://arxiv.org/abs/2612.12932) |
| [`lab/agentkit/README.md:50`](../../../lab/agentkit/README.md#L50) | Three stages on one Galvani/official clock → document donor-harvest stages, supported GPUs and local clock. | [`lab/agentkit/project.json`](../../../lab/agentkit/project.json), [`lab/agentkit/__main__.py`](../../../lab/agentkit/__main__.py), Ledger F1, F2 |
| [`lab/agentkit/README.md:59`](../../../lab/agentkit/README.md#L59) | Universal score/noise shorthand → document available pairs, recorder matching and the Galvani screen calibration. | [`lab/agentkit/score.py`](../../../lab/agentkit/score.py), [`lab/agentkit/recording.py`](../../../lab/agentkit/recording.py) |
| [`lab/agentkit/README.md:69`](../../../lab/agentkit/README.md#L69) | All stages described as showing a 300-s filter → list the configured secondary horizons. | [`lab/agentkit/project.json`](../../../lab/agentkit/project.json), [`lab/agentkit/gate.py`](../../../lab/agentkit/gate.py) |
| [`lab/agentkit/README.md:75`](../../../lab/agentkit/README.md#L75) | Label treated as route evidence → specify what the gate actually tests. | [`lab/agentkit/gate.py`](../../../lab/agentkit/gate.py), Ledger D2 |
| [`lab/agentkit/README.md:78`](../../../lab/agentkit/README.md#L78) | Default called share → show auto and the fallback. | [`lab/agentkit/__main__.py`](../../../lab/agentkit/__main__.py), [`lab/agentkit/basins.py`](../../../lab/agentkit/basins.py) |
| [`lab/agentkit/README.md:84`](../../../lab/agentkit/README.md#L84) | All splits implied the HX5 null and only one saved design → matched null availability and budget endpoint behavior. | [`lab/agentkit/basins.py`](../../../lab/agentkit/basins.py), [`lab/atlas/recorder.py`](../../../lab/atlas/recorder.py) |
| [`lab/agentkit/README.md:90`](../../../lab/agentkit/README.md#L90) | r4 post-confirm-only and universal noise thresholds → distinguish the stage, repeat seeds and new draws. | [`lab/agentkit/__main__.py`](../../../lab/agentkit/__main__.py), [`lab/agentkit/project.json`](../../../lab/agentkit/project.json), Ledger F2, G10 |
| [`lab/agentkit/README.md:97`](../../../lab/agentkit/README.md#L97) | Galvani lab share 16 → configured in-flight share 34. | [`lab/agentkit/project.json`](../../../lab/agentkit/project.json) |
| [`lab/agentkit/README.md:102`](../../../lab/agentkit/README.md#L102) | One Galvani submit script claimed for all jobs → name the two scripts and their backends. | [`lab/agentkit/project.json`](../../../lab/agentkit/project.json), [`lab/agentkit/galvani/submit.sh`](../../../lab/agentkit/galvani/submit.sh), [`lab/agentkit/slurm/submit.sh`](../../../lab/agentkit/slurm/submit.sh) |
| [`lab/agentkit/README.md:122`](../../../lab/agentkit/README.md#L122) | Embargo statement embedded in guardrails → point to task authority and separate submission approval. | [`AGENTS.md`](../../../AGENTS.md), [`docs/publications/README.md`](../README.md) |
| [`lab/agentkit/README.md:157`](../../../lab/agentkit/README.md#L157) | Advisory progression restated as a universal four-hour condition → scope to screened tracks. | [`lab/agentkit/__main__.py`](../../../lab/agentkit/__main__.py), [`lab/agentkit/confirm.py`](../../../lab/agentkit/confirm.py) |
| [`lab/agentkit/README.md:167`](../../../lab/agentkit/README.md#L167) | All methods start with a full screen and CLI example conflates seeds → choose stage and state where seed overrides apply. | [`lab/agentkit/__main__.py`](../../../lab/agentkit/__main__.py), [`AGENTS.md`](../../../AGENTS.md) |
| [`lab/agentkit/README.md:194`](../../../lab/agentkit/README.md#L194) | Automatic commits and pushes → toolkit decision records and authorized pushes only. | [`AGENTS.md`](../../../AGENTS.md), git remote -v |
| [`research_artifact/catalog/README.md:5`](../../../research_artifact/catalog/README.md#L5) | Status/catalog authority ambiguous → link the final result and scope the overlay to registered campaigns. | [`STATUS.md`](../../../STATUS.md), [`research_artifact/catalog/current_campaigns.json`](../../../research_artifact/catalog/current_campaigns.json) |
| [`research_artifact/catalog/README.md:39`](../../../research_artifact/catalog/README.md#L39) | Public availability implied by retained citations → explain local-only receipts and reproduction scope. | [`README.md`](../../../README.md), [`research_artifact/catalog/current_campaigns.json`](../../../research_artifact/catalog/current_campaigns.json) |
| [`research_artifact/catalog/README.md:45`](../../../research_artifact/catalog/README.md#L45) | October overview labeled updated → mark it historical. | [`docs/research/overview-20261008-full.md`](../../research/overview-20261008-full.md) |
## Prior edits verified

- The arXiv draft contains the ledger A4 checkpoint-bound correction, B2 transfer and audition details, B4 fixed commit
  checks, C4 logged count ratio and gap, D6 separate grid, D16 follow-up selection horizon, G4 qualified mirror phase
  and transfer wording, G6 idealized coherent-input bound, and G8 November 28 panel cutoff. These edits are in
  commit `e7ceba520`. Some surrounding claims and captions still need work, as listed below.
- The number registry retains the previously corrected 0.6046 displayed checkpoint difference, 23.75× count ratio,
  0.516 gap, independent coarse grid and frozen ST1 panel. It also retains the fixed commit checks through 0.58.
- Recomputed from ten retained Ferranti run receipts and the official leaderboard: 2,614,251.2 versus 110,061.9
  mean logged evaluations, giving 23.75255379×. The raw first-place gap is 0.51633182. [Ledger C4](claim-ledger.md)
- Recomputed the eight ten-case reskeep256 batch means from raw `result.json` curves. The means across batches are
  −0.741301 at objective second 14,400 and −0.724357 at second 13,800. All eight means at both cutoffs are between
  the official fourth and fifth scores. The earlier cutoff charges a fixed 600-second overhead for sensitivity.
  [Ledger F2](claim-ledger.md)
- Verified `origin` and the disabled push URL on `upstream` locally. GitHub serves the
  [research repository](https://github.com/SebastianBoehler/Learn2Design-2026-research) publicly. Its About text
  still calls it private. Changing GitHub metadata is outside this checkout task.
- Checked that the dated portion of `STATUS.md` is byte-identical to HEAD and that each edited dated result note differs
  by one added correction. The frozen submission, report and raw data have no changes from this sweep.

## Open items and why they remain

- **Working arXiv draft and upload bundle.** The current `technical_report/arxiv/main.tex` still has the old embargo
  banner and enabled “Newest results” placeholder. “The gap is set early,” “Speed is not the main lever,” and the claim
  that full-grid checks only polish remain overbroad. The transfer figure caption is stronger than its qualified body,
  and the discussion still omits first place's VALLEY paper. The [December plan](plan.md) holds manuscript rewrites and
  release decisions until the experimental checks. The numeric checker cannot settle those issues.
  [Ledger A3–A4, D2, G4, U4–U5](claim-ledger.md), [critique §§1 and 4](critique.md).
- **Printed and presented materials.** The printed poster contains the withdrawn split placement. The talk PDF and
  slides retain fifth-place phrasing for reskeep256, strong early-gap language and pre-lift release copy. Its README
  records the applicable score interval and print correction. Reissue either artifact only if the owner chooses a
  revised public edition. [Ledger F1–F3](claim-ledger.md).
- **Frozen records.** The submitted transfer sentence has an [erratum](../../../technical_report/submission-20261104/ERRATA.md)
  from the coordinating thread. The submission manifest still says evaluation was pending at upload (B5), and the ST1
  preregistration still says 22× about its prior fast-core inputs (C4). Those are preserved records. The current result
  is in `STATUS.md` and the corrected count is in the ledger.
- **Evidence still missing.** A rotation-parity receipt (B6), the matching October 17 fast run (C1), candidate ancestry
  and matched fidelity intervention (D2), and some matched submitted-method tests (E10) remain unverified. The first-hour
  mechanism (U1), proposed GM1 and fidelity variants (U2–U3), score-only inference about other leaders and a cheap INIT1
  oracle substitute (U4), and the placeholder (U5) have no new supporting outcome in this sweep.
- **Local campaign visibility.** The local b149 run ledger shows submissions and there are no retained b149 result files.
  The December 6 running observation remains dated. This sweep neither queried Slurm nor inferred a final state.
- **Simulator dependency.** The legacy `fast` extra in [pyproject.toml](../../../pyproject.toml) still declares
  `differometor-fast[dfbench]`. The public repository now points to [difo](https://github.com/SebastianBoehler/difo).
  Public PyPI metadata returned 404 for both package names during this check. Updating dependency pins or migrating
  frozen code is outside a documentation sweep.
- **Publication coordination.** The December plan's description of when to apply the ledger corrections predates the
  coordinating thread's arXiv commit. The owner can reconcile that sentence when updating the plan. The latest status
  of the ICLR blog and separate difo manuscript was outside the local evidence reviewed here.

## Verification

- `.venv/bin/python docs/publications/check_numbers.py technical_report/arxiv/main.tex` exited 0 with no unmatched decimals.
- The focused toolkit, release and artifact tests passed: 91 tests, with the duplicate-member fixture warning.
- `make artifact` passed the frozen artifact, repository doctor and campaign graph checks.
- Parsed `numbers.yaml` and ran `git diff --check`. Both passed.
- Full `make audit` stopped at its test step with 2,880 passed, four skipped and four failures:
  - [HX3](../../../lab/tests/test_hx3_campaign.py#L87): the suite's `campaign` import lacked `ev_line`. The test passed in isolation.
  - [HX4](../../../lab/tests/test_hx4.py#L125): the freshness assertion scans current data. Fresh-set seed 38574849 now appears
    in a [later confirm receipt](../../../.journal/day-review-20261011/fused2/data/lab/raw/b018-i000-confirm-leo/f4-c5-s1/result.json).
  - [HX6](../../../lab/tests/test_hx6_probes.py#L77): the fixture's probe uses a November 30 timestamp while the idea uses
    the current clock. The exact-history assertion also failed in isolation.
  - [Zero shot](../../../lab/tests/test_zero_shot.py#L62): `differometor_fast` is missing from this environment.
- The HX4, HX6 and zero-shot failures reproduced in isolation. Artifact checks passed separately, and Python byte-compilation passed for the three paths in `make audit`.
