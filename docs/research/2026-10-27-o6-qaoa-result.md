# O6 QAOA MaxCut transfer: result (October 27, 2026)

**Correction (2026-12-11).** The 24-graph comparison reuses each of five optimiser seeds across graphs. Its INTERP and layer-shuffle comparisons describe those shared draws and do not establish that donor ordering carries no information in general. [Executed arm seeding](../../lab/transfer/o6_qaoa/arms.py#L95)

Protocol: [2026-10-25-o6-qaoa-protocol.md](2026-10-25-o6-qaoa-protocol.md), written before any campaign run.
Campaign: Galvani jobs 3002651–3002859 (209 jobs, all COMPLETED), code a297065a + 351680c2.
Raw: `lab/transfer/o6_qaoa/campaign/` (runs, reference chains, archive, Slurm logs, `submitted.txt`).
Summaries: `campaign/summary-p{6,8,10}.json` from `python -m lab.transfer.o6_qaoa.summarise`
(predeclared readouts, instance-bootstrap 95 % CIs over 24 test graphs, paired sign tests).
All 2,160 runs are present (720 per depth). Confidential (embargo).

## Verdict

**Our pipeline does not add anything beyond the literature's INTERP warm start.** The library pipeline beats
cold starts, random restarts and the fixed-median baseline, and it reaches a slightly higher mean approximation
ratio than every arm except INTERP. But INTERP finds the best basin at every depth. At depths 8 and 10, library runs
end in a basin about 0.002 below INTERP's best approximation ratio, so they almost never meet the predeclared lock.
The layer-shuffled control matches or beats the library on locks. The ordering of the donors' layers therefore
carries no information beyond their value statistics. This matches the reading guide's negative outcome for "library vs interp".

## Readouts

Lock rate (pooled over 120 graph–seed pairs) and mean best approximation ratio:

| depth | cold | restarts | library | shuffled | interp | median |
|---|---|---|---|---|---|---|
| 6 lock | 0.00 | 0.05 | 0.68 | **0.97** | 0.93 | 0.00 |
| 8 lock | 0.00 | 0.00 | 0.01 | 0.02 | **0.78** | 0.00 |
| 10 lock | 0.00 | 0.00 | 0.00 | 0.00 | **0.80** | 0.00 |
| 6 ratio | 0.9511 | 0.9582 | 0.9651 | 0.9658 | 0.9654 | 0.9577 |
| 8 ratio | 0.9696 | 0.9735 | 0.9799 | 0.9763 | **0.9816** | 0.9677 |
| 10 ratio | 0.9821 | 0.9828 | 0.9886 | 0.9860 | **0.9905** | 0.9822 |

Contrasts in mean best ratio, per-graph, 95 % CI:

- **Library vs interp:**
  - depth 6: the CI spans zero, [−0.0010, +0.0004].
  - depth 8: library is lower, [−0.0023, −0.0009].
  - depth 10: library is lower, [−0.0026, −0.0011].
- **Library vs cold:** library is higher by +0.014, +0.010 and +0.007 at depths 6, 8 and 10.
- **Library vs median:** library is higher by +0.007, +0.012 and +0.006.

At depth 6, library locks faster than cold (78 of 78 untied pairs) and restarts (78 of 80). Against shuffled and
interp, library is faster on 78 of 120 untied pairs, but it fails to lock more often. As a result, its RMST is higher, by
3,700 evaluations against shuffled and by 1,600 against interp.

## Checks on the reading

- **Who sets the reference best.** INTERP sets it on 67 of 72 graph-depths: 20, 23 and 24 at depths 6, 8 and 10. The
  rest are library (3) and shuffled (2). The best library run of the five seeds sits a mean 0.0023 below the reference
  at depths 8 and 10. At losses of about 0.01–0.02 the 2 % + 1e-4 tolerance is roughly 0.0003–0.0005 in ratio. The lock
  readout therefore separates "INTERP's basin" from "a nearby basin". It is not convergence noise. The continuous ratio contrasts above
  carry the same sign without that threshold.
- **INTERP seed 2.** INTERP locks on every graph for seeds 0, 1, 3 and 4 at depth 10, and on none for seed 2. At depth 8
  seed 2 locks on 1 of 24 graphs, and at depth 6 on 19 of 24. As the protocol anticipated, INTERP is nearly
  deterministic per seed. Its 0.8 lock rate is "one seed's depth-1 starts funnel elsewhere", not graph-level variation.
- **Median baseline is weak here.** The unrefined element-wise median of canonicalised donors gives ratios of only 0.59 to
  0.70, far below the literature's fixed angles for 3-regular graphs. An element-wise median across basins is
  not a good fixed-angle vector. Library vs median therefore overstates library's advantage over a proper
  fixed-angle baseline, such as published Wurtz–Lykov angles. This baseline was not run.
- The protocol's tolerance sensitivity (0.5 %, 10 %) is not computed by `summarise.py`. It is not reported here.

## What this means for the transfer story

O6 was designed as a family where structure is known to transfer, and it does: every donor-based or ladder arm beats
cold. But a domain-specific, nearly free warm start (INTERP's depth ladder) is stronger than our archive pipeline. This
sharpens the paper claim. Libraries pay off when **no cheap structural continuation is available**. In UIFO detectors
and esQueranto, no INTERP analogue exists. In QAOA it does, and it wins. Strong domain baselines must be part of
every testbed comparison, as the EuroHPC handoff asks.

Follow-ups, if wanted (not run):

- an INTERP-seeded library, with donors at depth p−1 interpolated up;
- published fixed angles as the median baseline;
- the tolerance sensitivity in `summarise.py`.
