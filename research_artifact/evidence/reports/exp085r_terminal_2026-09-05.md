# EXP-085R completed parallel profile

Exact Galvani job2847791 (gfh527/gehler) completed September5 at13:18:17CEST,
exit0:0,5085seconds on one A10040GB:1.4125GPUh including setup. All eight rows
independently reconstructed;36 profile files plus source/observer hashes verified.
Parent/probe GPU-context absence gates pass. No failed cells or promotion.

Source: `93441757c26defd4375226751c7c17be276f2f6a52aeca1b448c473514e9e41b`.
Evidence: `run_data/exp085/exp085-profile-20260905-115302-93441757/complete-validation.json`,
`terminal-remote-sha256.txt`, `outer-remote-sha256.txt`, `accounting.txt`, `cleanup.json`.

| Topology | Chains | Evaluations | Per chain | Best feasible loss |
|---|---:|---:|---:|---:|
| 350 | 1 | 1320 | 1320 | 0.923848 |
| 350 | 2 | 2102 | 1051 | 3.895571 |
| 350 | 4 | 2964 | 741 | 4.303625 |
| 350 | 8 | 2992 | 374 | 4.081799 |
| 351 | 1 | 1397 | 1397 | 2.020323 |
| 351 | 2 | 2218 | 1109 | 0.744149 |
| 351 | 4 | 2956 | 739 | 4.127285 |
| 351 | 8 | 2968 | 371 | 4.070626 |

Both topologies show saturation beyond four chains: eight adds0.9%/0.4% total
evaluations while almost halving per-chain depth. Four/eight run successfully
after probe isolation. Two chains win one topology and lose the other; four/eight
lose both versus n1 at eight minutes. This is short-budget runtime evidence, not
a four-hour ranking. n1 uses portfolio arithmetic, not exact submission48 bytes.

Retain the prospective four-hour control/n4/n8 diagnostic to test whether longer
refinement changes this tradeoff. Run sequentially after EXP082; no additional
second-GPU run or automatic launch. Keep reset20/60 unchanged and reserve the
untouched confirmation window. Full campaign packaging and preflight remain required.
