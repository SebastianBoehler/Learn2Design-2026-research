# Priya Raman: independent endpoint and experimental-design review

October 10, 2026. Fictional statistics persona; the historical charter supplies
a disciplinary lens, not current campaign authority. No cloud action occurred.

**Decision-changing check:** compare MAL5 directly with MAL4 on matching
topology/optimizer seeds and full 14,400-second horizons. Separately test whether
new candidate coverage beats spending the same time refining existing candidates.
Neither a sensitive mean nor a failed old screen permanently excludes a family.

## Measured: complete local reconstruction

I independently read all 114 attempt-index rows and all 88 four-hour result
files. The analysis checks result and controller hashes against retained snapshots,
identity/source/script fields, separate seeds, terminal or separate observer
closure, finite monotone feasible curves, in-budget best times and curve minima.
It checks all 14 registered replacements against their failed parent identities,
uses each once, and verifies five local MAL3/MAL4/MAL5 build manifests' module,
requirements and library bytes. Large dataset assets were not rehashed here.

Reproduce without Objective calls:

```sh
.venv/bin/python .journal/day-review-20261010/priya/analyze_raw.py
```

[Script](../../../.journal/day-review-20261010/priya/analyze_raw.py),
[derived per-arm data and curves](../../../.journal/day-review-20261010/priya/derived.json),
[receipt index](../../../.journal/day-review-20261010/receipts.csv),
[original snapshot](../../../.journal/claude-continuation-20261009/snapshot-20261010T060335100218Z.json),
[recovery snapshot](../../../.journal/claude-continuation-20261009/recovery/snapshot-20261010T060331Z.json).

The 88 endpoints comprise 24 exact449, eight MAL3, eight MAL3-v4, eight MAL4,
24 MAL4-v4 and 16 MAL5 arms. They cover **24 distinct topologies**, each with
**one optimizer seed**. Policy arms on a topology are paired observations;
they do not turn 24 topology draws into 88 independent draws. There is no new
within-topology seed replication in x13–x15.

| Candidate − control | Contexts | Mean | Median | Paired SD | Better |
|---|---:|---:|---:|---:|---:|
| MAL3-v4 − MAL3, panel7 | 8 | −0.054601 | −0.046554 | 0.181725 | 5/8 |
| MAL4-v4 − MAL3-v4, panel7 | 8 | −0.116153 | −0.038086 | 0.260723 | 4/8 |
| MAL4-v4 − MAL4, panel8 | 8 | +0.098213 | +0.010741 | 0.285857 | 4/8 |
| MAL5 − MAL4-v4, panel8 | 8 | −0.118878 | −0.043101 | 0.153537 | 8/8 |
| MAL5 − MAL4-v4, panel9 | 8 | −0.006888 | −0.017554 | 0.085964 | 4/8 |
| MAL5 − MAL4-v4, combined | 16 | −0.062883 | −0.032984 | 0.133394 | 12/16 |
| **MAL5 − MAL4, panel8** | **8** | **−0.020665** | **−0.034127** | **0.191930** | **6/8** |
| MAL5 − exact449, combined | 16 | −0.269617 | −0.180499 | 0.305446 | 14/16 |
| MAL4-v4 − exact449, combined | 16 | −0.206735 | −0.149354 | 0.342819 | 12/16 |

MAL4-v4 versus MAL3-v4 changes both the audition schedule and the library:
166 versus 101 admitted library candidates. Its improvement cannot isolate the
three-rung schedule. MAL4 versus MAL4-v4 uses identical module bytes but different
libraries, with 145 versus 166 library candidates. The resulting whole policy
also changes selection, timing and subsequent optimization.
An exact `(topology, kv)` comparison finds95 shared donors,50 old-only and71
v4-only donors. V4 replaces donors; it is not a nested enlargement. A216-entry
union restores missing old donors, but its extra audition cost still needs testing.

Measured source hashes: MAL3 `923fabd3…`, MAL4 `5377ee6f…`, MAL5 `c9ed5fc8…`,
exact449 `f9838fc7…`. MAL4/v3c4 library is `23dc8097…`; MAL4-v4 and MAL5 use
`5636975e…`. Full hashes and paths are in derived JSON and build manifests.

## Measured: sensitivity and different cohorts

T981693574 contributes −0.400071 to MAL3-v4's eight-case sum: about 92% of its
net gain. Removing that case leaves −0.005248. Every single-case omission still
favors v4, but the remaining effect is small.

MAL4-v4's panel8 omission means are +0.042007 to +0.149598: the mean regression
survives removing any one topology. MAL5-v4's combined omission means are
−0.077705 to −0.039010. These describe these panels; they are not confidence
intervals, universal admission gates or proof about hidden topologies.

Direct MAL5-MAL4 omission means span −0.074405 to +0.015637. Removing
T1733771593, whose difference is −0.274777, reverses the mean. MAL5's two losses
are T321114008 (+0.103239) and T1171731913 (+0.355518). They must remain visible.
On the same panel, +0.098213 library regression −0.118878 MAL5-v4 gain equals
−0.020665 net improvement over MAL4. The decomposition is arithmetic, not a
causal decomposition into independent components.

There is no MAL4/v3c4 arm on panel9. Therefore the 16-case MAL5-v4 result cannot
identify MAL5-MAL4 on 16 cases. Panel8 and panel9 also use different optimizer
seeds, 20261014 and 20261015. Their effect-size difference confounds topology
distribution with optimizer seed. MAL5's absolute means are similar across them
(−0.144868 and −0.149717); v4 differs (−0.025990 and −0.142830).

Recommendation is provisional: MAL4 has the stronger retained direct control
position, while MAL5 merits confirmation. A sufficiently favorable new direct
paired panel can change this recommendation. No omission-sign rule is imposed.

## Measured: full horizons matter

| MAL5 − v4 checkpoint | Panel8 | Panel9 | Combined |
|---|---:|---:|---:|
| 30 minutes | −0.028069 | −0.010573 | −0.019321 |
| 60 minutes | +0.000797 | +0.164477 | +0.082637 |
| 120 minutes | −0.114151 | −0.007031 | −0.060591 |
| 180 minutes | −0.107548 | +0.030447 | −0.038550 |
| 240 minutes | −0.118878 | −0.006888 | −0.062883 |

At one hour the combined ordering is opposite to the four-hour ordering.
Fifteen of 16 MAL5 best times exceed 235 minutes; median is 238.74 minutes.
All eight MAL4 best times exceed 235 minutes. Thus a short prefix can diagnose
selection and runtime, but cannot reject the four-hour policy here.

## Measured versus inferred: MAL5's mechanism is not isolated

Six MAL5-v4 pairs execute **zero extra batches**, yet their mean difference is
−0.028427, with 5/6 better. Their admitted slots and rounded merits differ.
T1760850142 has the same reported audition time (1687 seconds), but merit
0.015 versus 0.241 and seven versus nine admitted natives. T1562310386 completes
90 MAL5 steps while v4 stops at 49 steps at its cap. Matching seeds do not imply
identical realized states under separate runs with wall-clock decisions.

Ten pairs execute extra batches: mean −0.083556, 7/10 better, with mean extra
audition cost 1779.8 seconds. That split is selected by each realized run's
difficulty; comparing its mean with the zero-extra mean is not a treatment effect.
Prefix differences, selection, changed continuation time and clock-sensitive
optimization remain alternatives to a pure candidate-coverage explanation.

The original Claude transcript at 2026-10-09 11:14:57 UTC claimed that 22/22 hits
below merit 0.35 ended deep, and inferred breadth rather than refinement was the
bottleneck. I reopened the 98 referenced raw endpoint rows: the 22/22 count
reproduces, but eight rows are retired Round3, not fresh draws.
[Original cohort reconstruction](../../../.journal/claude-continuation-20261009/threshold-fit-reconstruction.json).
Deep meant final loss <0. New x13 contains counterexamples: MAL3 T1310678489 has
merit0.308 and endpoint+0.241977; T1515647314 has merit0.225 and endpoint+0.104649.
Both MAL3-v4 counterparts also remain positive. The threshold is a fallible
predictor. Its predictive association does not prove changing search breadth is
better than refining the same state for the same charged time.

All 88 retained scientific phase logs contain exactly the last 80 entries.
`lab/submission_clean/arm.py` preserves selected key phases but truncates the
remaining history. Candidate origins can sometimes be inferred from admission
slot offsets; final best coordinates are saved. Full candidate batches, all rung
merits/survivors, exact pruning decisions and endpoint ancestry are absent.
No retrospective analysis can recover those missing counterfactuals.
Numerical cross-review confirms nominal first-rung loops agree before MAL5's
adaptive decision; T176's divergence needs returned-batch/state evidence rather
than a conjectured cause. T1649665822 runs five extra batches but admits no slot
from their index range, yet gains−0.058200 versus v4. Broader admitted starts do
not explain that gain directly; timing and altered selection remain alternatives.

## Measured: failures and replacement lineage

Original index:77 completed allocations (74 science, three validators),14 worker
failures and four long workers active at the snapshot. Recovery index:14 completed
science replacements, one CUDA gate, one CPU manager, two cancelled managers and
one failed submission without a numeric job ID. This totals114 indexed attempts.

All14 failed worker stderr files record `CUDA_ERROR_NO_DEVICE`, CPU fallback and
a memory kill. No scientific result is available. Eleven failures affect v4 and
three affect exact449. Dropping failed controls would bias the available-pair
summary through scheduler placement. The 14 fixed replacements restore the
planned contexts without selecting the best of multiple scientific outcomes.
[Registered parent/replacement map](../../../.journal/claude-continuation-20261009/recovery/registered-replacements.json).

Nineteen controller wait timeouts are separate:17 x15 plus two x16.
The17 completed x15 workers retain failed controller outcomes and distinct
observer accounting closures. Their validated endpoints are usable; their
controller outcomes do not become successes. Four long workers remain outside
this analysis. Eight/twelve-hour endpoints and horizon-adjusted four-hour prefixes
must not enter the four-hour table.

## Proposed: direct confirmation before selecting a submission

**Primary choice experiment:** unchanged MAL4/v3c4 versus MAL5/v4c4. Draws from
`numpy.random.default_rng(20261010).integers(0, 2**31, size=8)` begin with topology
seeds460626202 and1873008750. No matches were found in the October8 recent,
historical, early or official Round2/3 seed tables. Check all current campaign
registries and topology-string/library overlaps before freezing them as fresh.
Use optimizer seeds2026101001 and2026101002, shared between policies and kept
separate from topology seeds. Each arm charges14400 seconds, including search
and trace writing. Eight arms cost32 scored GPU-hours; four lanes need two blocks.

This measures whether MAL5's net policy gain extends beyond the exposed panel8
and whether optimizer repeats agree. Expect a favorable equal-topology mean if
the gain transfers. Alternative: its observed lead is seed or cohort variation.
Falsifier: new direct differences favor MAL4, or repetition reveals frequent
reversal. A near tie leaves the choice uncertain; it does not ban MAL5.
Average seeds within topology before averaging topologies. Two topologies with
two seeds are still two topology draws. Inspect failures and all case losses.

If only one daytime block fits, run both policies on both topologies with
optimizer2026101001:four arms,16 scored GPU-hours. Schedule seed2026101002 as a
separate proposed block after the evening review. No automatic launch is implied.
Source plan: retain both existing module/library packages; add complete trace
retention through a future-only driver, freeze its bytes and qualify serialization.
Match GPU model, CPU allocation and package/runtime versions; record remaining
node/date differences. Admission/setup/retention time is additional to scored time.

**Missing-control option:** run MAL4/v3c4 on all eight panel9 topology seeds:
22491953,426142796,453644889,945456998,1032896791,1760850142,1768802637,1963535913,
with optimizer20261015. Eight four-hour arms cost32 scored GPU-hours. The exact
retained MAL5 endpoints provide controls; no control is selected after new
outcomes. This closes a direct development-panel question efficiently, but
separate hardware/date and outcome exposure prevent fresh-confirmation claims.
It could change the provisional MAL4 recommendation if direct gains extend to
this cohort. Do not substitute its exposed inference for the fresh experiment.

## Proposed: isolate breadth against productive refinement

**Cheaper factorial completion:** the root prepared MAL5 with the old145-entry
library. Run it on the complete panel8 list321114008,375474331,1034181845,
1171731913,1454940269,1562310386,1649665822,1733771593, optimizer20261014.
Eight arms cost32 scored GPU-hours. Existing MAL4-old/MAL4-v4/MAL5-v4 endpoints
then complete the library×adaptive-search square. Compare the two within-library
policy effects and their difference. If MAL5-old beats MAL5-v4 and MAL4-old,
the missing old donors are a credible explanation worth fresh confirmation.
If it does not, retaining old donors alone is insufficient. Existing-arm node/date
differences remain; this is development evidence, not isolated clock-free causality.
Freeze the prepared exact package hash before any run. A selected four-case
subset costs16GPU-hours but cannot claim the complete eight-case interaction.

On exposed T375474331 andT1963535913, use optimizer2026101003 for both actions.
The first case shows a large MAL5-v4 gain and one extra batch; the second shows
a loss despite six-fold extra corpus coverage and identical rounded merit0.467.
Selection is deliberate; this is a mechanism experiment, not a population panel.

Freeze one auditable common audition prefix and its candidate IDs, best points,
Adam moments, counters and clock. Fork from exactly that state. ActionA auditions
previously unused candidates for1800 charged seconds; ActionB spends1800 charged
seconds refining the original survivors. Both then apply the same continuation
policy for their remaining time. Each conditional arm has14400 seconds including
the recorded common prefix cost. Four arms cost at most16 scored GPU-hours;
actual shared-prefix/fork compute must be reported separately and fully accounted.
This research fork needs a new qualified wrapper; it is not a submitted algorithm.

Expect ActionA to produce newly admitted lineages and better endpoints if breadth
is the bottleneck. Alternative: old survivors have sufficient coverage and need
refinement; or mere continuation-clock changes explain the old difference.
Falsifier: refinement wins under the matched prefix/window, or newly admitted
lineages never improve the feasible incumbent. A partial window or prefix mismatch
invalidates attribution; it must remain an explicit failed diagnostic.

Retain append-only batch records: candidate ID and origin, transformed coordinate
hash, merit/loss/feasibility, rung survivors, state/counter lineage, elapsed charged
time and endpoint lineage. Freeze actions before endpoints are observed. Use
identical continuation seeds and record the action-specific random stream.
The result changes whether to invest in new candidate coverage or stronger
refinement. It does not choose a submission by itself.

## Cross-review position

**Strongest supported insight:** source/library changes interact with selection
and full-horizon refinement. MAL5 has a measured mean gain against v4, and
short-horizon rejection would have hidden it. Its mean gain over MAL4 is smaller.

**Strongest objection:** matching topology and optimizer seed does not isolate
extra search. Zero-extra pairs already differ, and absent candidate ancestry
prevents causal reconstruction. New tests must compare matched state and charged
opportunity cost, while fresh direct policy tests address deployment choice.

The root's [current upstream verification](../../../.journal/day-review-20261010/official/verification.json)
binds official rules and Round3 files to HEAD`1dc4d6e7…` on October10.
Its rank-one loss−0.540301 is an observed target on a different official cohort,
not an upper bound, physical limit or guaranteed achievable score here.

## Cross-review response and frozen portfolio

Nadia's strongest objection survives:56 complete runs inside the donor/audition/
Adam recipe identify performance choices, but cannot repair missing action ancestry.
I support the primary fresh packet and missing development cells. I would change
my causal view after an identical recorded audition followed by different admission
decisions produces a productive extra descendant, with all search samples charged
and counted in both minima. Fresh direct performance can change the MAL4 choice
without proving that mechanism. These are separate decisions.

[Frozen56-arm portfolio](../../../.journal/day-review-20261010/preparation/portfolio.json)
records exact PCG64 bounds, separate seeds, packages, budgets and execution order.
[Exposure check](../../../.journal/day-review-20261010/preparation/exposure-check.json)
records the inspected local metadata hashes, scope limitations and canonical local
topology descriptors. No seed or library-topology overlap is used to reject a
legal draw. Setup construction and encoding used zero Objective/simulation calls.
