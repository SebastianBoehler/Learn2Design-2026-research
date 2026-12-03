# December 3 closeout and clean-thread handoff

The completed work and its evidence are checkpointed on private main. Start a fresh Claude thread from that branch after usage returns. Use this file, the [repository operating guidance](../../AGENTS.md), and [current status](../../STATUS.md) as the initial context.

## Closed work

- **Leonardo replay 66035526.** Slurm completed with exit 0:0 at 10:54:44 Berlin. Four 250-update arms agreed exactly on the compared feasible traces. The stock scorer confirmed the strongest audition reject at +0.028489, 0.239 loss below both baselines. It ranked 39th at step 50. The frozen protected slate missed it and tied baseline. This is headroom on one development topology. [Replay, source, and receipts](../../.journal/2026-12-03-deep-search-followup/)
- **Local optical fit.** Independent stock rescoring verified all 18 winners. Zero of three nominal-power cases earned advancement. [Optical readout](../../.journal/2026-12-03-deep-search-followup/optical/readout.md)
- **Ferranti learned selector.** The three-job probe panel finished. Learned selection won against audition on one of three cases and did not advance under its original gate. [Readout and receipts](../../.journal/2026-12-02-ferranti-probe-selector/readout.md)
- **Leonardo queue.** At the owner's direction, Slurm canceled four pending DX1 jobs and the pending GM1 job before they started. [Exact accounting receipt](../../.journal/2026-12-03-deep-search-followup/leonardo/cancel-pending-20261203T110544+0100.log)
- **Overnight campaign.** The original replay failed repeatability. The alternate route and strong-parent interpolation screens did not advance. [Morning closeout](../../.journal/2026-12-02-deeper-search/overnight/morning.md)

## Resume from a clean thread

1. Ask Claude to identify one point where search discards a promising feasible branch and propose one causal selection or retention change. Use [the final-pass brief](../../.journal/2026-12-03-deep-search-followup/final-pass-brief.md) and [the independent test protocol](../../.journal/2026-12-03-deep-search-followup/protected-followup.md). The proposed rule and holdout identities still need to be frozen. Any compute launch needs campaign-specific authorization.
2. Keep HX6 separate. Block 2 round 2 remains open. All 36 main screen results and the remaining smoke are retained. The original arms must finish their own assessments and probes without coordinator or cross-arm information. The automatic resume from the archived thread was paused. [HX6 handoff](../../.journal/2026-12-02-deeper-search/overnight/hx6-handoff/handoff.md)
3. Continue the [report draft](../../technical_report/arxiv/main.tex) and [December 11 talk](../talk-20261211/README.md) using the [number registry and publication plan](../publications/README.md). The A1 print was already ordered. The public release follows the [embargo and packaging checklist](../../technical_report/arxiv/RELEASE.md).

The final Claude handoff from the archived thread was paused for the clean start. No new research compute was dispatched for this closeout.
