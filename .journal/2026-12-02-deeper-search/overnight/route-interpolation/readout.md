# Full-route interpolation readout

December 3, 2026, 03:30 Berlin scheduled check. All three jobs finished
`COMPLETED 0:0` and reached all 350 matched updates per start. The CPU stock
evaluator found all 36 candidate endpoints and six unmodified parents feasible.
The best retained parent is also the best archived AN1 final on each topology.

| Case | Best retained parent | Other parent | Best control | Best interpolant | Interpolant minus retained | Interpolant minus control |
|---|---:|---:|---:|---:|---:|---:|
| c2 | −0.718528 | −0.708394 | −0.717014 | +0.448440 | +1.166968 | +1.165454 |
| c8 | −0.712611 | −0.698064 | −0.712102 | +0.202091 | +0.914702 | +0.914193 |
| c9 | −0.592934 | −0.419458 | −0.591570 | +0.574291 | +1.167224 | +1.165860 |

Lower loss is better. No candidate from either arm beat its best retained
parent. The paired gate passed on zero of three cases. Neither the panel gate
nor the single-design repeat condition triggered. This closes the tested
interpolation slate at 350 updates on these outcome-exposed topologies.
Four-hour behavior and transfer to new topologies remain unmeasured.

| Case | Slurm job | Started Berlin | Ended Berlin | Slurm elapsed | Device work |
|---|---|---|---|---|---|
| c2 Leonardo | 65988778 | 00:45:52 | 01:01:41 | 15m 49s | 14m 11s |
| c8 Galvani | 3191579 | 01:52:40 | 02:10:26 | 17m 46s | 17m 34s |
| c9 Ferranti | 529483 | 00:45:14 | 01:11:49 | 26m 35s | 26m 32s |

The three one-GPU allocations totaled 1h 00m 10s. The retained files agree with
exact Slurm accounting, frozen job identity, source and script hashes, and the
controller result hash. The runtime rows match the runtime fields embedded in
the results. All stderr logs are empty. The largest absolute stock-versus-GPU
candidate loss difference was 0.000001301.

The panel is closed with no pending interpolation work or retention blocker.
The existing 07:30 Berlin report can use this readout directly.

The repository audit reproduced the same four failures as the 02:15 audit,
with 2,864 passing and four skipped. Independent artifact, provenance,
campaign and compilation checks passed.
[Audit log](scheduled-audit-0330.log) · [Artifact checks](scheduled-artifact-0330.log)

[Frozen protocol](protocol.md) · [Stock scores and vectors](readout.json) ·
[Leonardo receipt](leonardo/verified-0330.json) ·
[Galvani receipt](galvani/verified-0330.json) ·
[Ferranti receipt](ferranti/verified-0330.json)
