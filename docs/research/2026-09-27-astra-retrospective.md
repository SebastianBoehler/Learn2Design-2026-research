# September 27 retrospective and Round 3 decision

Review scope: Git history from the initial upstream repository and August research
fork through `aef20c8`, current uncommitted research work, historical inventories,
selected historical raw gates, and all 16 recent S/H/U/F curves. Four independent
GPT-6 Astra reviewers used ultra reasoning: [mathematics](2026-09-27-astra-mathematics-review.md),
[physics](2026-09-27-astra-physics-review.md), [ML](2026-09-27-astra-ml-review.md),
and [systems](2026-09-27-astra-harness-review.md). This is not a fresh replay of
every historical experiment. No cluster, training or submission action occurred.

## Decision in plain language

The work has produced real engineering progress and several valid local gains.
It has **not yet established a reliable replacement for submission 213** on the
current four-case panel. S remains the practical reference; U and F lose clearly
here. H is mixed, with two large gains, material harm and a failed finalization.
We should retain its cheap physical operator as a hypothesis while testing it
inside S's stronger complete policy.

More detailed logs have raised diagnostic accuracy, not demonstrated a high hit
rate for proposing winning methods. Much of our evidence is observational: we
know the path taken, but not what the rejected action would have achieved from
the same state. Promising geometry, early performance and mechanism activation
remain unreliable proxies for the final four-hour minimum.

User priority: improve Round 3, with a minority of effort on a distinct idea.
Top five/top three is the objective, not an evidence-backed rank forecast. The
field and hidden cases change. Official Round 2's top-five gap was .090266 and
top-three gap .195773 on its own panel; a .01 gain on our four cases cannot be
translated into either ranking.

## What the latest data says

![Actual admitted feasible curves](figures/2026-09-27-fresh-panel-review.png)

[PDF figure](figures/2026-09-27-fresh-panel-review.pdf) ·
[metrics, source paths and hashes](evidence/2026-09-27-fresh-panel-review.json) ·
[reproduction script](../../lab/analysis/fresh_panel_review.py).
Curves use only admitted timestamps at or below 14,400 seconds; H lane 1 remains
provisional. The figure clips the initial high-loss region for readability.

| Policy | Mean loss | Mean versus S | Interpretation |
|---|---:|---:|---|
| S: submission 213 policy | .159086 | — | Four complete, independently audited controls |
| U: fixed proposals | .239771 | +.080685 | 1/4 wins, one narrow; mean harm persists without worst case |
| F: donor portfolio | .237404 | +.078319 | 0/4 wins; mean harm persists without worst case |
| H: source-power policy | .150196* | −.008889* | 2/4 wins; aggregate depends on one large win |

\* Includes the almost-complete H lane-1 curve whose final result failed to
serialize. It is a sensitivity calculation, not a validated four-case score.
Dropping H's largest win gives mean harm +.101363. Dropping its failed arm gives
−.051239, but changes the panel. Neither omission settles the intended comparison.

U/F lose S's early lane-3 breakthrough and late lane-1 gain. Removing lane 3
still leaves mean harms **+.026443 / +.030313**. F's exact/perturbed donor events
ran correctly; donor descendants won F's internal search on two cases yet lost
to S. This distinguishes correct execution from useful incremental performance.

## The important corrections

1. **Our S/H initializer explanation was factually wrong.** All four initial
   population files are byte-identical. H's `native16` still uses rank4 donor
   screening. S/H differ in correction clocks, child insertions and subsequent
   timing/selection/restarts. We added a correction to the original
   [pre-F/U note](2026-09-27-pre-fu-retrospective.md) and updated current guidance.
2. **The historical best on each topology is not one runnable control.** It is a
   selected envelope across methods and repeats. Requiring every new method to
   beat it creates a moving target. Compare a frozen complete policy with S on
   one panel; keep the envelope as an attainable-value reference.
3. **Mean loss is the official target.** Worst harm and win count matter for risk,
   but the challenge does not impose our old +.02 harm veto. Historical EXP062
   even had a favorable mean while failing its own harm/win rule. Its short-run
   result remains limited and its original gate remains failed; neither warrants
   a permanent family ban.
4. **More diverse starts do not guarantee more useful search.** U/F spend roughly
   16–20 minutes before refinement versus around two for S. Quota Q activated
   origin diversity but changed nearly all selected starts and missed its
   historical reference gates. Selection quality must include continuation cost.
5. **Same seed is weaker than same trajectory.** P426 ranged .154376–.405114 on
   repeated conditions. Continuous elapsed-time LR changes, tiny numeric
   differences and later population decisions interact. A .005 advantage was
   too fragile to support strong expectations without replication.
6. **H's local operator and its overall policy are different claims.** Its
   accepted moves cost only 52–57 seconds on the three valid fresh arms. Similar
   immediate gains accompany opposite final effects. S's lane-3 breakthrough
   came from slot 11, which H did not power-replace; we cannot blame direct
   destruction of that slot or credit reset-age correction alone.
7. **Our diagnostics had a sampling blind spot.** Every 100th gradient call
   repeatedly captured the second half of a two-chunk population. Improvement
   frames were selected by outcome. Future capture alternates parity; old frames
   retain their original interpretation. Auxiliary timestamps are post-call:
   an attractive S value after 14,400s is not its official-time endpoint.

## How the repository and thinking evolved

The initial May–June commits are upstream scaffold/data, not our experiments.
The research fork's substantive checkpoint history starts in August. Dates of
Git checkpoints can lag actual execution; evidence notes establish run dates.

| Period / evidence | Useful advance | What limited the inference |
|---|---|---|
| Early Weco and EXP001–040; August checkpoints | Explored schedules, update rules, constraints and donors; began charged-time comparisons | Proxy/short-run improvements often reversed; weak reference and incomplete persistence |
| EXP041–062; `d1d0788`, `4d2252e`, `1543c00` | Archive/restart policy won the ten-case 20-minute EXP051 panel; became submission 48 | Short-horizon evidence did not prove four-hour superiority; static prior prediction did not imply action value |
| EXP063–082; `423fe47`, `fdd8290`, `b5df9df` | State/action framing, trajectory retention, exact clocks and source identity improved | Clock-conservation/setup failures and static probes repeatedly limited inference; BFGS self-improvement lost comparative endpoints |
| EXP083–105; `1f9b9f5`–`6da4782` | Complete public recipe reproduced; EXP092–095 beat old submission on all six cases, means .275398 vs 1.358453 | Much of this large gain was inherited public work; diversity/surrogate mechanisms did not reliably beat it |
| EXP106–123; September history synthesis and manifest 213 | Mixed correction clocks earned two-case gains; EXP112 supplied a further panel and led to S213 | Small panels did not justify a top-five prediction; later tiny advantages and runtime differences were overinterpreted |
| September 20–22; `8165c46`, `a82f050`, `ac0d1c5`, `bb399ba` | Official Round 2 release, raw trajectory explorer, broader methods and corrected context | Conservative conventions had become apparent rules; short candidate screens were conflated with full reference horizons |
| September 23–27; `70b0be9`, `1afc205`, `aef20c8`, current F/U work | Full-budget architectures, near-complete raw retention, lineage/aux analysis, shared control bank | Many decisions still rested on a few reused cases, selected historical winners and activated mechanisms |

Detailed census: [EXP001–105](2026-09-09-all-experiment-retrospective.md),
[through EXP123](2026-09-19-all-history-synthesis.md),
[current graph](current-experiment-evolution.md). Experiment IDs are not counts
of independent successful tests: some IDs were reused, deferred or never scored.
Official rank changed **31/43 → 10/60**, but panels and entrants also changed.
The [Round 2 analysis](2026-09-20-round2-results-review.md) separates those facts.

## Where we should spend less time

- **Rediscovering the same horizon lesson.** Early ordering failures were already
  documented in August, then again in September. Keep short runs for mechanics
  and cost, and preserve full-budget decisions for policies that need them.
- **Expanding a family on a selected case win.** P's narrow 426 gain, U's best
  423/425 outcomes and H425's local success were credible leads. They were weaker
  evidence for broad superiority than our language sometimes implied. Run a
  fixed small panel or replication before another set of related refinements.
- **Explaining a loss with the method name.** “Native,” “donor,” “memory” and
  “power” do not identify what caused the winning lineage. Check actual arrays,
  state lifetimes and event timing before forming the story.
- **Building another campaign copy for each idea.** F/U copied eight runtime/
  method files exactly. Share the corrected observer now; avoid a pre-deadline
  framework rewrite. Future experiments should supply policy, cases and evidence
  requirements to shared lifecycle boundaries rather than copy their internals.
- **Repeating broad persona reviews without a decision.** This review ends in one
  main hypothesis, one conditional distinct hypothesis and explicit falsifiers.
  The next review should answer their decision questions from new evidence.

Strengths worth keeping: real feasible logging, attributable source bundles,
control reuse, full-horizon alternatives, failure retention, independent raw
checks, and willingness to revise interpretations. The weakness is predictive
and causal evidence, not a shortage of optimizer names or additional prose.

## Competition wording checked again

Official upstream HEAD still equals `53c672eca12dc36ef8e3ada91fed802ab4325bab`
on September 27. [Submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/53c672eca12dc36ef8e3ada91fed802ab4325bab/docs/submission.md)
and [scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/53c672eca12dc36ef8e3ada91fed802ab4325bab/docs/scoring.md)
were read live. The [overview](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/53c672eca12dc36ef8e3ada91fed802ab4325bab/docs/dfbench_overview.md)
confirms **size 3**; the hidden within-size sampling law is not established here.

Prelogging public-context initialization and supplied warmups are legal. Public
raw loops/custom compilation must be timed. Custom mappings, penalties and
pretrained models are allowed within their contracts; actual physical feasibility
still determines scoring. Batch examples are measured hardware limits, not fixed
allowed widths. No rule requires Adam, no requirement for only one changed knob,
and no ban on an architectural search. Static ZIP validation is documented;
it does not replace interface, runtime and numerical checks.

Round 3 closes September 29 AoE, approximately September 30 13:59 Berlin.
Plan packaging on Tuesday and avoid the final morning for algorithm invention.
The final prize round is October 15 AoE. [Official timeline](https://github.com/artificial-scientist-lab/Learn2Design-2026#timeline).

## Meta-learning: what we have and what is missing

The inner search chooses designs/actions within a topology. The outer problem
chooses or learns the search policy across public topologies. That framing fits
our work. H/U/F are currently hand-designed policies, not trained meta-optimizers.
The corpus supplies selected endpoints; profiling supplies observed trajectories.
Neither automatically supplies the return of an unchosen action from a state.

Next useful labels are decision-specific: complete parent/child state, optimizer
age/moments, charged cost and continuation gain under a defined intervention.
A learned router trained on which of four observed methods won each case would
mostly encode selection noise. A physics-informed branch can be tested now;
a general trained allocator needs a deliberately collected action dataset.

Seeing a case does not invalidate its measured performance, and increasing N is
valuable. Adaptive method selection can still bias the selected mean. Reuse S,
freeze the proposed policy before a later cohort, and audit representative 3×3
sampling. There is no need for a permanent dataset-style split or routine new
control bank after every idea. See the [sampling note](2026-09-27-control-reuse-and-sampling.md).

## Proposed Sunday plan: six main arms, two distinct arms

**Plan only.** No candidate implementation, GPU readiness or queue start is
claimed. All arms use existing S cases/controls and the full nominal 14,400-second
schedule. No early-loss stopping; mechanics failure prevents the affected launch.

**A — S plus a bounded power intervention.** Preserve S's acquisition, initial
population, mixed correction ages and ordinary population policy. At an existing
replacement opportunity, test H's feasible local power direction, retain the
parent/archive and admit a successful child only into a slot already chosen for
replacement. Specify and test that child's coordinate/moment/age semantics for
its S slot. A proposed 100-second total probe allowance is a research choice
informed by H's 52–57 seconds, not a demonstrated sufficient bound. Extra time
still changes S's elapsed-time schedule; do not claim an identical untouched path.

**B — S with a coupled constraint-tangent branch.** At a feasible near-boundary
incumbent, use sensitivity and a small active set of optical-power derivatives
to propose a joint feasible direction. This differs from H's source-only move
and past box-only SPG. There is no documented `auxJacobian()` API; derive continuous
aux outputs through the public callable after logging starts. Compilation, VJPs,
trials and recording consume the budget. Limit the branch provisionally to
120 scored seconds and retain the parent. Before four-hour arms, prove derivative
sanity, honest logging, finite state, true feasibility and bounded measured cost.
Full all-coordinate/all-constraint Jacobians are not assumed cheap.

| Lane | Wave 1: main comparison | Wave 2: replication / distinct idea |
|---|---|---|
| 1 | A on case 0 | A repeat on case 2 |
| 2 | A on case 1 | A repeat on case 3 |
| 3 | A on case 2 | B on case 2, conditional on readiness |
| 4 | A on case 3 | B on case 3, conditional on readiness |

Cases 2/3 are frozen now as H's historical benefit/harm extremes: B's pair is a
stress test, not a representative mean. The math reviewer preferred all eight
A arms; the minority B allocation follows the user's stated exploration priority.
If B is not ready before dispatch freeze, choose A repeats on cases 0/1 instead;
record that choice before any new full endpoint. Never swap methods after seeing
wave-1 losses. Eight full arms cost **32 science GPU-hours**, plus declared setup/
mechanics time; four lanes require approximately eight hours plus overhead.

At a hypothetical **12:00 Berlin actual start**, wave 1 should finish around
16:05–16:35 and wave 2 around20:10–21:10. These are planning estimates, not Slurm
reservations. Shift them with the actual start; instrumenting the new branch may
consume the preparation window. No cluster availability was inspected here.

If Sunday uses B, Monday's default two lanes finish A repeats on cases 0/1, giving
two complete four-case A panels. Average repeats within case, then cases equally.
Proposed practical advancement margin: mean delta at most −.01 and both complete
replicate-panel means favorable. That is a declared decision rule, not an official
requirement. Report all effects, influence and uncertainty; do not add a covert
per-case harm veto or select the better replicate. Challenger repeats do not
estimate S's own run variability.

If A loses, retain S; if repeats disagree, keep the uncertainty visible. If it
wins credibly, prioritize broader frozen-policy evidence and package/H100
compatibility before Tuesday's decision. Two selected B results do not earn a
submission promotion. No public A100 result alone establishes a hidden rank.

## Changes and verification

Implemented: compact current context with hash-preserved originals; corrected
S/H interpretation; shared versioned auxiliary capture; complete-raw retention
after allocation failure; reproducible all-method plot and provenance metrics.
Frozen runs and original gate decisions are preserved. See the
[systems review and checks](2026-09-27-astra-harness-review.md).

Scope limits: current raw supports several mechanisms and endpoints, not every
historical causal claim; no new GPU validation occurred. The submitted ZIP still
needs its future contract/package path checked before any replacement. Neither
new policy above has been implemented or performance-tested by this review.
