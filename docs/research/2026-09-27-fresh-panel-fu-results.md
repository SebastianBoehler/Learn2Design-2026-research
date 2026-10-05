# F/U public panel: neither challenger beats submitted S

Observed September 27, 2026 after all 16 registered Galvani jobs became
terminal. This is an adaptive, four-case public 3×3 A100 comparison. The
[frozen protocol](../../lab/fresh_panel_fu/preregistration.md) fixes unchanged
U and F policies, four-hour scored horizons, and the already retained S213
controls. These methods were chosen after seeing S/H on these cases; this
panel measures their behavior here, not an untouched Round 3 or H100 score.

## Source-bound outcomes

All eight smoke jobs and eight full jobs in the exact
[deployment](../../run_data/fresh-panel-fu/deployment.json) ended
`COMPLETED 0:0` under `galvani` / `gfh527` / `gehler`. Each full arm logged at
least 14,401 scored seconds. The eight
[retention receipts](../../run_data/fresh-panel-fu/retention-arm-0.json)
(`retention-arm-{0..7}.json`) bind the frozen source
`cc486a0a7f6a42bcd4752bb477a6a331ba9a896c0aa826912a7a695f6c7113a1`,
assignment, base, raw-file hashes and exact terminal accounting. All eight
complete raw directories and their smoke/full stage logs are retained under
`run_data/fresh-panel-fu/retained-20260927/`. The F/U validators passed for
every arm. The four older S controls have their independent
[raw audit](../../run_data/fresh-panel/failure-retention-20260926.json): their
scored curves are complete, although their historical post-run validator failed.

| Lane | S loss | U loss | U−S | F loss | F−S | F−U |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0.177908 | 0.185916 | +0.008008 | 0.216353 | +0.038445 | +0.030437 |
| 1 | 0.107397 | 0.181417 | +0.074020 | 0.157300 | +0.049902 | −0.024117 |
| 2 | 0.181263 | 0.178566 | −0.002697 | 0.183856 | +0.002592 | +0.005290 |
| 3 | 0.169773 | 0.413184 | +0.243411 | 0.392108 | +0.222335 | −0.021076 |
| Equal-case mean | **0.159086** | **0.239771** | **+0.080685** | **0.237404** | **+0.078319** | **−0.002367** |

Lower feasible loss is better. U wins 1/4 against S, by only 0.002697; F
wins 0/4. Worst harm is +0.243411 for U and +0.222335 for F. F's tiny mean
advantage over U is not a win against the submitted policy. No challenger
passes a four-case replacement gate. The older H continuation had two
validated gains, one validated large harm and one failed-finalization prefix;
it likewise has no validated four-case promotion result.

## Curves and mechanism

The following are best logged physically feasible losses at each scored-time
cutoff, recomputed from the retained `curve.json` rows. Final values match
each validated result. Each cell is S / U / F.

| Lane | 1 h | 2 h | 3 h | 4 h |
|---:|---|---|---|---|
| 0 | .318708 / .423003 / .318133 | .219999 / .416240 / .295040 | .196759 / .213194 / .273821 | .177908 / .185916 / .216353 |
| 1 | .414899 / .417693 / .414481 | .182630 / .216683 / .172782 | .165072 / .198056 / .163121 | .107397 / .181417 / .157300 |
| 2 | .264853 / .313183 / .320339 | .208771 / .205513 / .257627 | .193866 / .189047 / .198060 | .181263 / .178566 / .183856 |
| 3 | .431933 / .433295 / .434357 | .191494 / .423452 / .420459 | .179454 / .416299 / .416221 | .169773 / .413184 / .392108 |

On lane 1, F leads S at hours 2 and 3, but S has a late improvement to
0.107397 that F does not match. On lane 3, S reaches 0.191494 by hour 2;
both donor policies remain above 0.42 then. Their weak endpoints are not
explained by a missing final few minutes. Lane 2 is the sole U win and is
smaller than plausible cross-run sensitivity; repeat evidence would be needed
before treating that margin as robust.

F's protected portfolio and donor continuation did execute. Its four arms
record 21, 15, 15 and 21 donor births, alternating exact and perturbed:
11/10, 8/7, 8/7 and 11/10 respectively. Every birth has a feasible observed
return within its recorded 256-step window. The final winning lineages on
lanes 1 and 3 descend from **perturbed** donor births (ticket ordinals 7 and
19); lanes 0 and 2 descend from initial starts through selections. This
proves donor lineage can survive to an incumbent, but does not isolate the
effect of exact versus perturbed birth. Both donor-descended final endpoints
still lose to S. The initial donor-window best feasible losses are also above
the final F losses, so continuation matters. U's fixed proposals gave one
tiny lane-2 advantage but did not reproduce its earlier large wins here.

## Decision

Keep submitted S213 as the strongest **validated four-case policy** in this
panel. Do not promote U or F based on donor activation, a transient lead, or
F's narrow U-relative mean. This does not reject all proposal or donor ideas:
it rejects these two unchanged complete policies as current replacements on
these four inspected cases. The next method choice needs a falsifiable change
that addresses the lane-3 failure and preserves S's late gains, followed by a
frozen full-budget comparison. Round 2 released cases can serve as a historical
control bank, but an A100 challenger versus official H100 scores requires a
runtime transfer check before a counterfactual rank claim. No new run or
Codabench submission follows automatically from this result.
