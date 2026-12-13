# Review: `--allocation branch` (lab/valley/branch.py, runner wiring), Dec 14

**Verdict: PASS WITH FIXES.** Fix F1 before the cluster runs. The other findings are low severity or notes for the readout.

## Findings

**F1 (important): the family cap can be exceeded.** `lab/valley/branch.py:62-77`. `counts` leaves out every lane in the
untruncated `retire = order[:kill]`. `retire` is then cut to `len(parents)`. A lane that was counted as leaving
but survives the cut keeps its slot, and its family has already used the freed count to gain a copy. This is
reproduced on CPU (seed 872225868, 24 lanes, slots 12, every 20, kill 4, cap 3, 1,200 rows). In round 3 only 3 of 4
parents qualified, and the run ended with family 20 holding **4** slots (lanes 20, 24, 28, 32). This happens in
steady state with cap 3 and 24 slots, once most families are full and few parents qualify. Fix: choose victims and
parents together. Start `counts` from all active lanes. For each candidate in `top`, take `victim = order[len(parents)]`
and accept the candidate only if `counts[fam(cand)] - (fam(victim) == fam(cand)) < cap`. On acceptance, decrement
`counts[fam(victim)]` and increment `counts[fam(cand)]`. Add a regression test with two retirees from the same family.

**F2 (low): the newest lane gates every round.** `branch.py:49`. A recycle substitute, or a copy, resets the wait,
so all 24 slots wait for it to make `every` queries. In b204 (768 lanes) the replacements land on the ~2,000-query
mark grid, so the drift is only tens of queries per round. A burst of off-grid collapses would postpone rounds.
Also, a copy whose start is invalid is dropped by `RecyclingAllocation.advance` (`lanes.py:206`). Its slot is never
refilled, which leaves an uneven 23/12 chunk split. Fix, optional: trigger on rows since the last round, and leave
lanes with fewer than `every` queries out of the retire and parent sets. Alternatively, refill a dropped slot from
the reserve.

**F3 (low): the defaults against the time left.** b177 (same flags, recycle) cuts at 10,700-12,650 s. After the cut
each slot gets 10k-26k queries, so a branch run gets about 5-12 rounds and 40-100 copies. Copies from the last round
get fewer than 2,000 queries. Each round kills a third of the slots, so after about 3 rounds the original non-top
finalists are gone. The defaults are workable. The readout should report how many queries the copies received.

**F4 (note): the method differs from §4 part 3.** The doc's split copies the point, the SR1 model and the radius,
with 1e-9 jitter. The code restarts at the parent's best feasible design with fresh curvature, a fresh radius and
1e-5 chart jitter (y in [0, 10]). That matches the brief, but the readout should call it "restart at best" and not
the K3 sibling test.

**F5 (nit).** `lane.family` is not written to `result.json`. It can be recovered by following `source` back to the
root. `--branch-cap 1` makes branch almost inert, so validation could require cap >= 2. Tests are missing for a
substitute entering mid-round and for an end-to-end kill-0 = recycle check.

## Checked and correct

- `--branch-kill 0` is bitwise identical to `--allocation recycle`: the CPU query logs match on all 1,200 rows
  (query, lane, phase, loss, feasible).
- With kill 4, the prefix is identical up to the first round (the logs diverge at row 727).
- The runner's recycle path is unchanged in behaviour against b177's runner (d3f290704). The only changes are the
  `add_lane` refactor and the fidelity guard. lanes.py and starts.py changed only by additions, so pairing (A) with
  b177 holds up to the cut, assuming the GPU evaluator is deterministic.
- `len(lanes) > --lanes` is safe: the run ended with 35 of 24 lanes, `finish` accounting matched (status success),
  and nothing reads `MAX_LANES` or `a.lanes` after setup.
- RNG streams are unique: the key includes the global copy counter, and the entropy differs from the
  `SeedSequence.spawn` starts.
- `Chart.inverse` clips u to [0, 1], so designs at the bounds give finite y. Copy starts reproduce the parent's best
  loss to within about 1e-5.
- Lanes with infinite or infeasible best loss rank last and never become parents. `kill <= n-1` and every retiree is
  replaced, so `active` never empties.
- Rounds are triggered by query counts, so they are deterministic. All 300 batches were full.

Runs: /private/tmp/claude-501/review-branch/{recycle,kill0,kill4}. Tests: 24 passed.
