# Radius-calibrated response recovery

Completed and verified at 23:18 Berlin, December 2. Both local stock controls used the frozen feasible radius from the preceding audit and 1% less laser power. Source hashes matched the audit receipts. Each fitter used 64 stock probes per topology, including finite differences and rejected probes.

| Control | Starting relative response error | Joint lowest feasible qualifying error | Sequential lowest feasible qualifying error |
|---|---:|---:|---:|
| r3-c1-s2 | 0.102938 | 0.0000942 | 0.0001302 |
| r3-c3-s2 | 0.085258 | 0.0000762 | 0.0000604 |

Both fitters passed on both controls. In each column the same reported point was stock-feasible and within 0.01 loss of its scaled reference. Both methods recovered over 99.8% of the starting response error. The earlier failed positive control used offsets 200 and 20,000 times larger than these admitted radii on c1 and c3 respectively. This experiment validates local response recovery with radius calibration and caps. The results give no preference to the joint fitter over the sequential fitter at the tested work. A separate blind experiment must use a target derived without reference endpoint parameters.

[Protocol](adaptive-fit-protocol.md) · [c1 receipt](adaptive-fit-r3-c1-s2.json) · [c3 receipt](adaptive-fit-r3-c3-s2.json)
