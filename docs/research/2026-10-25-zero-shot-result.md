# Zero-shot (no-donor) pilot result (October 25, 2026)

Protocol (predeclared): [2026-10-23-zero-shot-protocol.md](2026-10-23-zero-shot-protocol.md).
Raw: `.journal/day-review-20261011/fused2/data/results/zs-pilot/` (139/140 runs; one Ferranti Z5 run outstanding).
Setup:
- 20 fresh topologies, broadband, 2 h, seed 2026102301, S2fTX on the Oct 17 fast core;
- 5 topologies on Ferranti H100 and 15 on Galvani A100, with an identical solver copy;
- all arms of a topology ran on the same hardware.

## Result: no no-donor arm closes any of the donor gap

| arm | mean loss | Δ vs B (95 % CI) | better than B | share of the A−B gap closed (95 % CI) |
|---|---|---|---|---|
| B no donors | +0.197 | – | – | 0 |
| **A donors (library v1)** | **−0.462** | −0.659 [−0.75, −0.56] | 20/20 | 1 |
| Z2 power homotopy | +0.197 | +0.001 [−0.14, +0.14] | 9/20 | −0.00 [−0.24, +0.19] |
| Z4 wide + MLSL dedup | +0.282 | +0.086 [−0.04, +0.20] | 6/20 | −0.13 [−0.35, +0.06] |
| Z5 deflation | +0.334 | +0.145 [+0.08, +0.23] | 3/19 | −0.22 [−0.40, −0.10] |
| Z1 structure prior | +0.371 | +0.175 [+0.10, +0.26] | 1/20 | −0.26 [−0.45, −0.14] |
| Z3 wide audition | +0.373 | +0.176 [+0.11, +0.26] | 0/20 | −0.27 [−0.45, −0.14] |

## Reading

- **Donors win every topology,** by about 0.66.
- **Power homotopy and MLSL dedup are level with plain cold starts.** Their CIs span 0, and the CIs of the gap they
  close include 0 and exclude any substantial share.
- **Structure prior, wide audition and deflation are worse than cold starts.** They spend budget on breadth, and in 2 h
  none of their runs finds a deep basin. No run in these arms reached a locked design by the commit checks, so the
  commit stage never fired. Starts sit near loss +5, and the deep basin is not reached by random or rule-built breadth.
- **The structure prior did not reproduce what the library carries.** The relational skeleton we could encode from the
  mechanism analysis is not enough.
- **Implication:** in this problem the donor library is not replaceable by generic breadth-first search at this budget.
  What makes donors work is a solved continuous operating point on top of the skeleton, not the skeleton alone.

## What would test it further (not run)

- A longer budget (8 h) for Z2/Z4, to see whether breadth pays off later.
- A self-bootstrapped library: run Z2/Z4 on many topologies, admit their best designs as donors, and repeat. This is
  an online version of how our library was built.
- Quality-diversity with mechanism descriptors.
