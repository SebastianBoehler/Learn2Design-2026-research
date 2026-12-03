# Blind cap-aware template search readout

The amended panel completed December 2 at 23:37 Berlin. The December 3 scheduled check independently rescored all six selected vectors and three retained finals with the stock evaluator on CPU. All nine were feasible and matched the saved readout exactly. Both frozen checksum manifests passed. Each arm used 176 charged stock probes. C8 used additional common setup calibration after its original one-step power projection violated the detector cap. The original complete-panel advancement gate cannot pass because c8 stopped before either arm.

| Case | Capped start | Guided | Stock-loss control | Guided minus control | Retained final | Best candidate minus retained |
|---|---:|---:|---:|---:|---:|---:|
| c2 | +1.176648 | +0.865654 | +0.871307 | −0.005652 | −0.718528 | +1.584182 |
| c8 recovery | +3.465192 | +3.430087 | +3.430087 | 0.000000 | −0.712611 | +4.142698 |
| c9 | +1.349474 | +1.322473 | +1.295627 | +0.026846 | −0.592934 | +1.888561 |
| Equal-topology mean | +1.997105 | +1.872738 | +1.865674 | +0.007065 | −0.674691 | +2.538480 |

The amended comparison cleared the 0.03 guided advantage on zero of three cases. The effect rule required two. All candidates lost to their same-topology retained final. Both arms selected their c2 and c9 winners during stock-loss polish. The c8 arms selected the same vector during discovery. C2 admitted all 88 proposals in each arm. C8 admitted 67 of 88 per arm. C9 admitted 79 guided and 85 control proposals out of 88 each.

| Case and arm | Winning proposal within phase | Detector max (W) | Hard max (W) | Soft max (W) | Signal norm | Mean log noise-to-transfer ratio |
|---|---|---:|---:|---:|---:|---:|
| c2 guided | Polish 10 | 0.00135222 | 985585 | 1115.19 | 7.7778e13 | −23.44005 |
| c2 control | Polish 5 | 0.00939998 | 459761 | 545.88 | 1.3613e14 | −23.28374 |
| c8 recovery, both | Discovery 38 | 0.00943630 | 17271 | 9.31 | 4.6178e12 | −21.01222 |
| c9 guided | Polish 14 | 0.00708675 | 2938871 | 1113.75 | 6.0335e13 | −23.12640 |
| c9 control | Polish 14 | 0.00856099 | 3033967 | 1267.68 | 6.4514e13 | −23.14301 |

This result applies to the tested chart and probe budget on three outcome-exposed development topologies. Endpoint loss and power measurements describe the final designs. A claim about dynamical attraction basins requires matched continuation or response evidence. No fresh-topology protocol was triggered for the 02:15 check.

[Protocol](protocol.md) · [C8 recovery](c8-recovery-protocol.md) · [Independent score receipts](readout-amended.json) · [c2 trace](result-c2.json) · [c8 recovery trace](result-c8-recovery.json) · [c9 trace](result-c9.json)
