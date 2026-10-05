# October 7 planning review

Reviewed October 3, 2026, 20:51 Berlin. Working assumption: balance complete-policy
performance evidence with mechanism understanding. This review changes no frozen
source, submitted manager, method assignment, spending authority or submission.
Success check: identify what each remaining wave resolves, what it cannot resolve,
and whether a proposed addition fits both resource limits and scientific readiness.

**Recommendation: keep W2–W4, prepare one targeted mechanism study, and reassess
with the Round 3 release.** The existing campaign provides breadth and repeats;
it does not automatically discover new policies or identify component causality.
Full four-hour endpoints, rather than early rankings, remain the performance check.

## Competition dates and deployment

The official repository now states that Round 3 is complete and its updated
leaderboard and detailed evaluation data will be published **by October 7**.
The final submission deadline remains **October 15, 2026, Anywhere on Earth**.
October 7 is an evidence/review checkpoint, not the final submission deadline.
[Current organizer announcement and timeline](https://github.com/artificial-scientist-lab/Learn2Design-2026).

Final scoring uses ten new private topologies. The organizers deploy on one
H100 SXM5/80GB,16vCPUs/128GiB; our A100/four-CPU/32GiB research runs do not
qualify that transfer. The official scored horizon is14,400seconds, inside a
4h30 total participant-runtime limit. A final contender needs deployment checks.
[Official submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md).

## Current state and submitted timetable

The exact read-only observer verified unchanged W1 terminal accounting and
W2/W3/W4 PENDING BeginTime states at20:51:37 Berlin. No future GPU ID exists.
Current campaign GPU use is zero while those managers wait. CPU eligibility
is already submitted; GPU admission depends on resources, own infrastructure
qualification, previous-wave scientific/terminal closure and latest-start bounds.
[Live review receipt](../../../run_data/october3-20261003/observations/review-20261003T1852.json).

Four lanes per wave: N current submission, exact SGR candidate, NP no-probe
control, and separate paired N/SGR repeats. Each primary lane runs four new
topologies. The repeat lane runs both methods on the first two topologies with
new paired seeds. Each wave produces16 science arms, four topologies and two
repeat pairs, plus five qualifications. Method-slot mapping rotates each wave;
this does not guarantee randomized physical nodes or remove every runtime effect.

| Wave / exact CPU manager | Submitted eligibility, Berlin | Indicative completion if GPUs allocate promptly | Frozen validation finish bound, Berlin | Cumulative science/topologies/repeat pairs |
|---|---|---|---|---|
| W1 /2937158 | October3 02:00 | Actual manager finish October3 20:16:34 | October4 06:00 | 16 /4 /2 |
| W2 /2937159 | October4 00:00 | October4 late afternoon/evening | October5 10:00 | 32 /8 /4 |
| W3 /2937160 | October5 00:00 | October5 late afternoon/evening | October6 14:00 | 48 /12 /6 |
| W4 /2937161 | October6 00:00 | October6 late afternoon/evening | October7 23:14:59 | 64 /16 /8 |

Indicative times assume allocation near eligibility and approximately W1's pace:
primary allocations took16h32; repeats16h46. Frozen reservations are19h20/19h45,
plus infrastructure. Queues can delay starts; finish bounds deny late/full-horizon
admission and do not promise a completed wave. W1 now passes W2's predecessor gate.
The final45minutes are for retention; authority ends October7 23:59:59 Berlin.
[Frozen schedule and gates](schedule.md); [retained W1 closure](wave1-results.md).

At completion, the planned dataset is48 initial N/SGR/NP arms on16 unique
topologies plus16 repeat arms forming eight paired second-seed comparisons.
Average seeds within topology before equal topology weights; initial and repeat
cohorts stay explicit. This can test breadth, seed sensitivity and influential
cases. It cannot establish the hidden distribution, causal component effects,
official hardware transfer or a leaderboard forecast.

## What completed experiments teach

| Complete evidence | Supported lesson | Limit |
|---|---|---|
| W1 four-case means: N0.2627111392, SGR0.3159825185, NP0.2282958172 | NP leads this initial panel; omitting L2 changes winner to N | Four topologies; no NP repeats |
| W1 paired repeats: SGR wins L1/L2; seed-balanced subset means N0.1860492276, SGR0.1956598499 | Repeats materially narrow the observed N/SGR gap; initial/repeat order can differ | Repeated seeds are not new topologies or isolated seed effects |
| October2 fresh K2/K3: SGR0.0372242839, N0.0565244128, NP0.1179309155 | SGR's whole policy previously won both fresh cases | Different small cohort; do not compare raw means across cohorts as a trend |
| Complete N/B four-base mean: N0.2608297555, B0.3402858353 | Updating all32 saved chains worked mechanically but lost the measured mean | Breadth/protection/reset differences remain bundled |
| W1 six SGR science arms accepted zero proposals; earlier K2 trials were feasible but worsening despite predicted improvement | Model evaluation, physical trial, accepted insertion and subsequent update are separate facts | Favorable SGR endpoints cannot establish insertion benefit |
| Earlier two-topology EXP-080 crossed rescue/archive with reset/retained Adam state over240seconds | Rescue won under both state modes; optimizer history changed magnitude, not the action winner | Historical short selected-case diagnostic, not a four-hour policy ranking |

Sources: [W1](wave1-results.md), [October2 final results](../review-20261002/final-results.md),
[N/B full panel](../final-round-20261001/four-base-results.md),
[raw physics review](physics.md),
[EXP-080 report](../../../research_artifact/evidence/reports/exp080_state_retention_interaction_2026-09-03.md).

NP disables sparse probes and archive refresh while preserving SGR's native
fork/hooks. It is a bundled complete-policy control. All pairs can diverge before
the first probe; equal seeds do not reconstruct identical complete state.
Archive effects and changed wall-clock scheduling remain plausible contributors.
Evidence does not choose one as the cause. Current snapshots are not validated
resume checkpoints. Genuine causal branching needs points, moments, archives,
ages, RNG, selection/controller state and elapsed-clock restoration verified.
[Independent reconstruction and prerequisites](optimization.md).

## What the constraints cleanup enabled

The review separated official/API limits from old method settings and campaign
advancement gates. Public donors, public-context initialization, alternative
coordinates, penalties and sparse-call policies remain legal within the Objective
lifecycle and physical endpoint requirements. Batched-workload measurements are
not universal API caps. This broadens future method choices without proving gains.
[Restriction audit](../2026-09-28-self-imposed-constraints-audit.md);
[official resource/lifecycle rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md).

Already executed: new complete B/SGR/NP policies in their own wrappers; current
outcome-blind16-context sampling; W1 full runs on186–196parameter contexts.
The entire frozen panel spans174–197parameters, using actual public context.
The former1–8 source-power filter is absent from this sampler, but these16 draws
happen to contain3–8 source powers. They therefore do not test performance above
eight powers. The local fixed192-coordinate teaching view is not a competition cap.
No physical feasibility constraint was removed. The prepared distinct-proposal
Gdistinct correction is locally tested, not GPU-qualified or scored.

## Additions: scientific value, readiness and cost

| Candidate addition | Question / value | Readiness |
|---|---|---|
| Archive-only native-fork policy | Does archive refresh help without geometry/model costs? Highest priority complete-policy ablation | Proposed; implementation, source freeze and own qualification needed |
| Common-state native/archive/geometry branches | Which intervention changes a trajectory from the same actual state? Highest priority causal study | Full state/clock restoration must be implemented and verified first |
| Gdistinct plus finite-scale prediction diagnostics | Can legal distinct proposals predict real feasible gains? Fixes a measured duplicate loop | Six-line correction tested; no allocated qualification or endpoint evidence |
| Official H100 deployment qualification | Can the selected candidate fit and execute correctly on official resources? | Separate exact hardware access, budget and qualification required |

Stopping duplicate proposals saved1.821956seconds in one reviewed event. That is
real engineering progress but insufficient justification for a large new-method
campaign by itself. An archive-only full policy can answer a useful practical
comparison; claiming archive causality requires the stronger common-state study.
Short diagnostics qualify mechanics/prediction; they must not reject four-hour
families by prefix loss. [Physics findings](physics.md); [cross-review](cross-review.md).

W1 actual usage66.407778GPUh plus the remaining maximum reservations233.45GPUh
totals299.857778GPUh. The311.266667GPUh ceiling leaves **11.408889GPUh** beyond
those reservations. This is arithmetic headroom, not authorization for extra arms.
A one-method/four-case lane needs16scored science GPUh and a19h20 allocation;
with a separate240s infrastructure allowance, the illustrative envelope is19.4GPUh.
Adding that across all three remaining waves would reserve58.2GPUh for48new
science GPUh. A fifth concurrent GPU also exceeds the four-GPU authority.

Two bounded pilot options fit arithmetic headroom, subject to their own authority:

| Proposed pilot | Scientific scope | Conservative allocation envelope |
|---|---|---:|
| One new policy on two cases with reused exact controls | Two full candidate endpoints; allocation/selection limits remain | 8science GPUh;10.066667GPUh total |
| N plus one new policy on one previously unscored higher-source context | One fresh paired full-budget comparison in a deliberately selected source-count stratum | 8science GPUh;10.483333GPUh total, including two method qualifications |

The second option could test an area the restriction audit identified but this
16-case panel does not cover. Select public context before scored outcomes;
label that stratum explicitly. One case cannot establish broader superiority.
Neither option is a common-complete-state causal intervention merely because
seeds match. Full state/clock restoration still needs separate engineering.
Both exceed the approved64-arm plan and require a specific amendment, new source,
validated implementation and own qualification. No new performance is assumed.

A post-W4 pilot could avoid extra concurrency only after all scheduled GPU work
is terminal. To preserve the final45minutes, latest starts would be October7
13:10:59 Berlin for the two-case candidate pilot or12:45:59 for the matched pair.
W4 finishing in time is not guaranteed. These are proposed envelopes, not
submitted deadlines. No extra pilot, fifth lane, cancellation or amendment
was submitted.

The useful work before October7 is continued full-panel observation/retention,
event-level mechanism analysis and preparation of the diagnostic contracts.
After the official release, compare submission366's actual hidden cases and
runtime with local findings, then choose a focused final-round candidate and
hardware check. Preserve the present experiment's value rather than swapping
methods mid-panel based on four observed cases. Spending the ceiling is not
itself the objective; each addition should resolve a decision-changing question.
