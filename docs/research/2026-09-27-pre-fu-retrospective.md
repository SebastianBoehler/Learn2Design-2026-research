# Why the H signal did not transfer, and what to test next

**Correction added after the September 27 Astra raw audit:** the original
interpretation below incorrectly says S/H changed initialization. All four
selected-start files are byte-identical. H's `native16` already includes donor
screening; the differences are clocks and later interventions. See the
[raw mathematics audit](2026-09-27-astra-mathematics-review.md) and
[current synthesis](2026-09-27-astra-retrospective.md). The original pre-run
reasoning below is preserved so the decision and its error remain auditable.

September 27, 2026, before any FRESH-PANEL-FU-001 scoring. This is a joint
mathematics, search, physics and systems read of retained public A100 results.
The [current status](../../STATUS.md), frozen raw and source-bound receipts
outrank this interpretation. The new campaign uses four previously inspected
public topologies, so its results will be adaptive cross-topology evidence.

## The comparison error in choosing H

The initial H hypothesis was reasonable: feasible winners on older cases sat
near power limits, and H425's measured source-power moves produced seven
feasible improving children. H425 finished −0.010639 versus contemporary
native N425 0.183048 and U425 0.391519. That showed a working local operator
and a favorable **whole H policy** on that one run. H still missed an earlier
complete U425 result of −0.032796. We elevated a one-case, comparator-specific
signal into a hope of general improvement over submitted S, whose donor starts
and mixed optimizer ages differ substantially from H's native16 search.

The [fresh S/H result](2026-09-27-fresh-panel-h-results.md) now has H−S
−0.055695, +0.118159 provisional, −0.339644, +0.241623 by lane. Two
validated gains coexist with one large validated harm. If H3's near-complete
curve were included only as a sensitivity calculation, four-case mean is
−0.008889; it is **not** a validated four-case gate. No conclusion about
the hidden ten-topology mean follows.

H5 accepted 11/16 local power trials with summed immediate sensitivity gain
about 0.0268; H7 accepted 9/16 with about 0.0245. Yet H5 gained 0.3396
against S and H7 lost 0.2416. Full-curve feasible fractions on lane 3 were
about 81.5% for H and 77.4% for S, so the harm is not explained by H simply
being infeasible more often. S3 found a much better region around hour 1.2–1.6
while H7 remained near 0.43. H5 found a late low-loss region after hour 2.
Its final winning slot was not a directly inserted power-child slot; later
copying could connect them, but the retained snapshots do not prove ancestry.
The four cases have 5, 2, 6 and 7 public source-power coordinates. H gains
on the 5/6-coordinate cases and loses on the 7-coordinate case, with a
provisional loss on the 2-coordinate case. This tiny sample does not support
a monotone source-count rule.

Geometrically, the linearized H move tests one tangent direction inside local
power constraints. Passing a feasible, lower-sensitivity trial establishes an
immediate local improvement. It does not map the distant valleys reached after
selection, restart and thousands of charged gradient calls. The H/S pair also
changes initialization and optimizer policy, so these endpoints cannot isolate
the power operator as the cause of either breakthrough. The specific mistaken
step was treating local activation and a selected-case win as evidence that a
complete different policy would beat the submitted one across topologies.

## Evidence across the existing approaches

| Approach | Strongest retained observation | Supported lesson |
|---|---|---|
| S, submission 213 | Four complete fresh S controls: 0.177908, 0.107397, 0.181263, 0.169773; independent raw audit despite a post-score validator failure. | This is the current matched benchmark, not yet proven optimal. |
| H, power redistribution | Fresh H gains on lanes 0/2, harm on lane 3, H3 curve-only harm; local accepted moves in both gain and harm cases. | Physical local improvement is real but its search-level value is topology dependent. |
| U, fixed proposals | Strong older 423/425 reference; U427 0.305777 versus native N427 −0.003734. | Donor initialization can work and can fail to transfer; full fresh S comparison is missing. |
| F, alternating exact donor births | F423 −0.122714 beat contemporary P423 0.394510, but missed earlier P423 −0.253365; F426 0.279631 barely trailed contemporary N426 0.278762. Exact and perturbed births executed. | Donor geometry changed as intended; no broad endpoint superiority was shown. |
| P, protected proposal portfolio | Earlier P426 complete endpoints span 0.154376–0.405114 on repeated conditions; winning ancestry may be native or donor. | A donor-labelled policy does not imply a donor-caused win; run-level spread matters. |
| N, native search | Beat U427 by 0.309511 on one fresh public case; earlier N426 was a strong complete reference. | A simple native path remains a meaningful benchmark, but the user requested no new controls tonight. |
| C, L, R and Q | Cooling, lookahead and routing mechanisms activated in their recorded tests without beating the strongest complete controls; Q's validated quota missed its strongest-reference gates. | Mechanism execution alone did not establish a four-hour replacement. Preserve their exact tested horizons. |

The U/F endpoints and mechanisms above come from the [September 26 first
read](2026-09-26-followup-first-read.md) and [September 25 raw
synthesis](2026-09-25-followup-synthesis.md). Those reports link the exact
retention receipts. The fresh H/S claims come from the latest raw and terminal
receipts. Comparisons across different allocations and older source snapshots
are directional context, not matched causal effects.

## Why U and F tonight

The user asked for eight new four-hour arms with **no new controls** and four
serial lanes. U and F are existing, distinct donor strategies already tested
for mechanism and full horizon on other public cases. Running each unchanged
on all four same-seed/base cases lets us compare U−S and F−S equal-case means,
worst harm and full trajectories. It also tests whether earlier U/F lessons
survive these four topologies. An S-plus-H graft would better isolate the
power intervention, but it requires new state/slot semantics and prelaunch
proof; rushing it into tonight's eight runs would confound the comparison.

If either challenger has a credible mean gain without H7-like harm, freeze it
before an untouched public confirmation. If both lose, keep S and use the H5/H7
lineage evidence to design a single S-based mechanism test. No result from
this public A100 panel alone authorizes replacing submission 213.
