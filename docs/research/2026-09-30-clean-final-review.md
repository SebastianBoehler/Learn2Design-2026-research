# Round 3: clean final review and final-round direction

September 30, 2026. Local review of retained evidence and a live portal read at
08:29 Berlin. The read-only review below preceded edits and cloud work. The user subsequently
authorized four F1/F3 N/R repeats with new optimizer seeds. Their separate
infrastructure gate is job2928369; science release is pending runtime qualification
and timely admission. No commit or push. Original campaign retention stays closed.

## Defect-first review (read-only phase)

**No findings.** Scope: new `lab/round3_campaign/` and `lab/round3_package/`
implementations, the small `experiment*` harness, relevant changed persistence,
auxiliary capture and context paths, with their tests and executed call paths.
The review was performed directly, without delegation or edits during that phase.
No concrete introduced regression was demonstrated in those reviewed paths.
This does not certify all historical campaign code or the official container.

Checked package construction/dependency isolation, fork identities, scoring and
feasibility, lifecycle markers, driver admission, controller/result-directory
ownership, time limits, failure retention and exact resource validation. The
complete local suite passed **1,812 tests, three warnings** in 141.29 seconds.
All eight science arms were revalidated against retained frozen source, including
trace-derived endpoints and exact package/source/runtime/seed identities.
[Concise raw readback](../../run_data/round3-preparation-20260929/analysis/final-panel-20260930/clean-review-raw.json).

Residual gaps: mocked scheduler paths cannot prove new live admission; retained
A100 execution does not establish H100/container success. The static validator
reports seven existing warnings (four private-metadata references and three
organizer-managed dependency declarations). These are deployment risks to check,
not newly introduced defects or grounds to silently rewrite the tested ZIP.

## Final candidate and submission

Keep exact **N**, submission **366**. Original F1/F2 equal-case means:
S **.0925832814**, N **−.0385251497**, R **.1634957406**.
N beats S on both cases; its mean advantage is **.1311084310**.
On the three common N/R cases, means are **−.0374963753 / .1598434760**;
N wins each case and every leave-one-case-out mean. F2's N/R gap is only .002567.

F3 was added after F1, uses one optimizer seed and has no S arm. It is additional
adaptive evidence, not an independent three-method confirmation panel. Original
lanes differ in node/CPU/time; F3 uses the same GPU/CPU affinity with N before R.
Do not pool absent cells or interpret compatibility fingerprints as elimination
of shared-load/order effects. [Separated final results](2026-09-30-round3-final-results.md).

The earlier selected deadline G1/G2 panel favored R; the new cases reverse that
ranking. Selection and topology sensitivity are sufficient reasons to update the
decision. Endpoints do not reveal the causal reason for the reversal. There is
no contradiction in selecting a provisional method and changing it when fresh
complete evidence favors its rival.

Live portal: account `s_boehler`, Public Round 3, **366 / N.zip / September 30
02:51 / Submitting / no score**. Deadline displayed **September 30 13:59 Berlin**.
[Live page receipt](../../run_data/round3-submission-N-20260930/portal-recheck-0830.txt).
The artifact is already received; an identical re-upload is unnecessary.

[Exact ZIP](../../run_data/round3-preparation-20260929/campaign-galvani-independent/packages/N.zip)
SHA256: `3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96`.
Current bytes match the submitted manifest. Static validation again returns VALID
with seven warnings. Receipt proves portal receipt, not organizer execution.
Embedded draft flags are historical identity metadata, not a live qualification
claim. Submission 213 and the upload receipt remain immutable.

## Intention versus executed behavior

- **“Native N” is already a substantial policy:** public donor initialization,
  1,024-point screening, diverse starts, 16-chain Adam, population selection and
  donor kicks. It is not plain independent Adam or an uninformed control.
- **The warmup path changed under memory pressure:** all eight retained phase
  logs report a screen warmup requesting 49.07–53.87 GiB, failing on the 40GB A100,
  then recovering through the inherited batch-8 path. Recorded phase checks
  explicitly accept this known recovery. These runs did not silently omit the
  screen or main policy. Preserve this behavior in the tested package; separately
  measure the path on 80GB H100 rather than claim runtime equivalence.
- **R really refined:** 64 candidates × 24 evaluated states = 1,536 points;
  scored cost was 169.48 / 169.88 / 165.30 seconds on F1/F2/F3. It passes each
  candidate's best visited point to selection. It does not carry refinement
  moments and full trajectory state into the main optimizer. Keeping a good
  point is different from continuing the trajectory that produced it.
- **Main search differed:** N took 8,122 / 8,158 / 8,323 main steps, R
  8,056 / 8,082 / 8,192. Each logged two selection events; donor-kick counts
  also vary. Time allocation and changed states provide routes to divergence,
  but those counts do not demonstrate which route caused the endpoint loss.
- **Earlier probe gains were often samples:** P/Q could improve the global
  scored archive without inserting a continuing child. The night experiment
  intentionally forbade live insertion; Q repeatedly rejected its large initial
  radii. A prose intention to exploit local improvement overstated what those
  complete policies actually coupled back into search. See the
  [raw mechanism profile](2026-09-28-night-mechanism-profile.md).

The engineering fix is to specify an action's complete semantics—point, moments,
age, random state, continuation and charged time—and check those in raw records.
Do not infer the unexecuted counterfactual from an attractive proposal or archive.

## Cleanup and legacy-context audit

Yes, historical context narrowed some experiments. The documented 1–8 source
filter, native-S wrappers, short advancement gates and throughput/harm vetoes
were stronger than official eligibility. The September 28 small harness removes
those from the general execution path. The current guide correctly scopes them.
There is no evidence that every disappointing result was caused by those limits.

| Surface | Decision | Dependency / retention boundary |
|---|---|---|
| Submitted ZIPs, raw, `.weco/`, completed source | Keep immutable | Needed to reconstruct claims and submissions; no deletion |
| Small public-context / method runner / endpoint scorer | Keep | General future path; method owns initialization and representation |
| Historical campaign workers and gates | Keep as named evidence; avoid as universal templates | Importers/tests and frozen bundles depend on them; moving requires dependency inventory |
| Old persona prompts and `research_artifact/PAPER.md` | Historical only | Living paper is `technical_report/main.tex`; do not load old prose as active advice |
| Existing interactive review's expired schedule | Fix now | Replaced with completed panels and a labeled future proposal; old dated reports preserved |
| Active STATUS and research guide | Keep concise and current | Link evidence; avoid copied chronology or stale launch authority |
| Duplicate derived figures or obsolete staging | Potential deletion only after inventory | Raw/source/submission identity and reproducibility must survive; no deletion in this review |
| Method private-metadata access and broad source rewriting | Prepare future surgical replacement | Freeze new artifact, verify public-API equivalence and full runtime; leave current ZIP intact |

Larger cleanup should inventory importers and source manifests first, then move
only unused live surfaces. Removing historical gates does not itself improve the
optimizer. Avoid building another registry, universal optimizer framework or
telemetry stack. Current bottlenecks are evidence coverage and deployment transfer.

Official submission/scoring/timeline were rechecked September 30. Public data,
pretrained models, alternate initializers, coordinate mappings and batched search
are legal within the supplied Objective contract. H100 batching figures are
measurements, not fixed eligibility caps. Only final feasible loss must satisfy
physical constraints; intermediate search may evaluate infeasible points.
[Official submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md),
[scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md).

## Step back against the actual challenge

The score rewards one executable policy's average best feasible outcome across
new hidden topologies. It does not reward novelty alone, proximity to donors,
feasible movement at every step, maximum evaluations, or a particular optimizer.
The benchmark examples illustrate implementations; they do not define the full
algorithmic design space. Intermediate monthly panels are development feedback;
the final hidden panel decides the final competition. Larger memory and CPU
allocation can change the useful policy, not merely speed up an A100 replay.

| Direction we may otherwise overlook | Official room to explore | What our evidence actually says |
|---|---|---|
| Offline learned initialization or surrogates | Public corpus and pretrained assets are encouraged | Donor transfer helped; no trained cross-topology action-value policy has been validated |
| Surrogate-heavy, sparse-call search | At least one feasible logged sample; no evaluation-volume prize | Historical minimum-call gates could exclude it; current runner does not |
| Coordinates and constraint strategy | Custom mappings, penalties, gradients and Hessians through Objective | Sigmoid saturation and local model errors are observed; current power policies do not settle all representations or full-space methods |
| Population/trajectory allocation | Batching and complete search-policy design | Native policy is strong; preserving points differs from preserving states; early ranks can reverse |
| Other complete optimizers | Examples include gradient, population and hybrid methods | Negative results concern executed policies/horizons, not permanent family bans |
| Hardware-aware design | Official H10080GB,16vCPU,128GiB,40GiBSSD | Our A10040GB/4CPU/32GiB lane is narrower; H100 warmup and memory path remain unmeasured |

None of these legal directions is automatically a good next investment. Choose a
measured bottleneck and a falsifiable complete-policy comparison. Bound each
experiment, but do not convert that bound into a universal challenge restriction.

## What brought progress, and what to repeat frequently

The largest clean gain in the selected retained history came from reproducing
and adopting the attributed public donor/native recipe: six complete four-hour
wins over submission48, mean .275398 versus1.358453. The archive/restart idea
improved a ten-case20-minute mean from2.492913 to1.577190; that study alone did
not establish a four-hour gain. Mixed correction ages helped two development
pairs by .030880 mean, then later panels changed sign. These are different
studies, not additive gains. [Evidence index](2026-09-28-method-evidence-review.md)
links their raw receipts and official Round2 outcome.

The most useful reframings were: measure the whole charged policy; preserve
feasible samples even when an operator rejects its proposed child; distinguish
points from trajectories; keep N as a serious comparator; let fresh complete
results overturn selected-panel advice; and reread official contracts when a
wrapper refuses a valid method or context.

Use a short reset before major method choices and after a surprising result:

1. Restate the official target and the actual resource/lifecycle bounds.
2. Inspect the strongest executable comparator and a few raw execution receipts.
3. Classify each proposed restriction as official, authority, sampling or method.
4. State the intended state transition and check its executed point/state/time semantics.
5. Name one result that would change the next decision; retain complete horizon.
6. Look for selection, repeatability, runtime and missing-case limitations.
7. Replace contradicted active advice with supported lessons; keep frozen history.

This is a reasoning practice, not a new approval framework or compulsory method
filter. Stop to perform it when the explanation becomes repetitive, the code
cannot express a legal idea, or a mechanism success conflicts with full endpoints.

## Lean strategy for October 15 AoE

1. **Close deployment uncertainty first.** Qualify the exact N ZIP on the
   official H100/CPU/memory profile, checking startup, warmup path, package
   compatibility, feasible logging and the 4h30 container cap. A mechanics
   success proves wiring; full matched runs measure transfer/performance.
2. **Measure variability before adding complexity.** Use N as current control,
   with S as a bridge where useful. Freeze outcome-blind topology draws and
   separate optimizer seeds; average repeats within topology, then topologies.
   Reused F1/F3 repeats answer repeatability, not new-topology generalization.
3. **Test one decision-changing mechanism.** A full-state continuation policy
   is motivated by R's actual point-transfer semantics. Compare it with N at
   the complete horizon. Common-state branches can isolate a selection decision
   if moments, age, RNG and all charged continuation work are retained. This is
   a hypothesis, not an established cause or the only legal direction.
4. **Keep broader ideas available.** Public-data learned initialization or a
   different optimizer is legitimate when it targets a measured bottleneck.
   Reproduce a strong relevant baseline first. Existing observational donor
   endpoints do not supply labels for unchosen action values.
5. **Freeze before confirmation.** If development changes the candidate,
   reserve new cases for final comparison. Allocate mechanics separately from
   four-hour performance; do not shrink a slow-starting policy after an early loss.

Illustrative proposal: two methods × four fresh topologies × two optimizer seeds
= **64 scored GPU-hours**, plus explicitly bounded qualification/setup/retention.
Four concurrent lanes take at least 16 scored wall hours plus overhead and queues.
A common-state causal branch study has a separate budget. No expenditure is
authorized by this strategy. Final upload should leave a practical recovery
buffer before **October 16, 13:59 Berlin** (October 15 AoE).

Realistic expectation: a credible competitive entry with local upside over S,
and substantial uncertainty. The old Round 2 result was 10/60 with S; it is not
N's current rank or a calibrated final forecast. Negative fresh-panel means
cannot be exported to a different hidden sampling law. We have no defensible
numeric final score, top-10 probability or prize prediction. The next useful
increase in confidence comes from representative repeats and H100 execution,
not another explanation of the same eight endpoints.
