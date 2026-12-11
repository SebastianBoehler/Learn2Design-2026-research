# N plateau vs case-6 basin (2026-10-07)

**Correction (2026-12-11).** The 1.02 mid-band difference compares eleven selected diagnostic arms with one case-6 endpoint. The 10 dB estimate applies to an ideal shot-noise case. These measurements do not identify a basin boundary or the effect of coupled optical retuning. [Coupled squeezing check](../2026-12-01-dx1-result.md)

Measured at tip `402217f3` from retained Round 3 diagnostics
(`run_data/r3diag-20261006/`, `diagnostics.log10_ratio_by_frequency`).

**mid190 (190 Hz–5 kHz):** typical N plateau **≈ +0.45** (measured **+0.447**,
n=11 arms with loss > 0.35) vs case-6 **≈ −0.57** (measured **−0.569**, overall
loss **−0.3046**). Gap **≈ 1.02**.

A perfect 10 dB squeezer shifts shot-noise-limited bands by at most
`log10(√10) ≈ 0.5`, so this gap is a different basin, not late polish.
N366 is unchanged.

## Read

- [Deep dive](learn2design-basin-deep-dive.md) — verdict, mechanism, and ranked bets
- [Plain-language band explanation](learn2design-band-basin-explain.md) — band definitions and the measured series

Related handoff: [design-space geometry](../2026-10-07-handoff-geometry.md).

## Figures

![Measured band profiles](learn2design-band-profiles-measured.png)

![Measured score gap](learn2design-score-gap-bar-measured.png)

![Schematic basin gap](learn2design-basin-gap.png)

![Measured curves and schematic dual wells](learn2design-basin-3d.png)

- [Interactive Plotly](learn2design-basin-3d.html)
- [Frequency-sweep animation](learn2design-band-profiles-anim.gif)
- [Rank-1 roadmap](learn2design-rank1-roadmap.png)
