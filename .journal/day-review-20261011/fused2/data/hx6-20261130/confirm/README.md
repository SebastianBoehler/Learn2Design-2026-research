# HX6 block 1 post-study confirmation (Leonardo, fresh set 4, seeds 1-2, 1,800 s)

Owner go: Dec 1, 2026. Byte copies of each arm's nominated method (sha256 equal to the arm's screened file),
registered in the main lab namespace and submitted with `lab confirm --cluster leonardo --force` (the screen gate
lives in the arm namespaces). BASE control: the existing Leonardo BASE confirm batches b018/b036 (shared per cluster).

| main node | arm nominee | method file | confirm batch |
|---|---|---|---|
| i048 | A1 i005 aligned | methods/hx6A1-i005-aligned.py (a2900c15) | b077-i048-confirm-leo |
| i049 | B1 i010 srnodeep | methods/hx6B1-i010-srnodeep.py (31a26bad) | b080-i049-confirm-leo |
| i050 | C1 i007 ffanneal | methods/hx6C1-i007-ffanneal_runner.py (4d3dda49) | b081-i050-confirm-leo |
| i051 | C1 alternative i006 earlywide | methods/hx6C1-i006-earlywide_runner.py (7239cc4d) | b082-i051-confirm-leo |

Deviation: the first `lab confirm` call for i050/i051 defaulted to `--kind search` and was refused by the sandbox
before any submit; it still logged one of the two confirm calls per node. Resubmitted with `--kind runner` (2/2 used).
Decision metric (owner rule, Dec 1): 1,200-1,800 s with a valley gate; 300 s is descriptive only.

## Result (read Dec 1, 2026, ~15:30 UTC)

All four batches 20/20 complete; 18/20 runs per batch paired on 9 topologies (f4-c3 has no BASE value in the recorded
Leonardo BASE confirm b036). Control: b036 (recorder on, like the nominee batches). Noise sigma 0.074 per pair
(transferred from the Leonardo screen null). Basins at the 1,800-s endpoints, criterion 'share'.

| node | arm nominee | d1800 [CI] | deeper | d1200 | polish | valley change [CI] | deeper/shallower valleys |
|---|---|---|---|---|---|---|---|
| i048 | A1 i005 aligned | -0.018 [-0.075, +0.026] | 5/9 | -0.013 | -0.001 | -0.028 [-0.074, +0.006] | 19/7 |
| i049 | B1 i010 srnodeep | +0.030 [-0.013, +0.071] | 3/9 | +0.019 | -0.005 | +0.024 [-0.007, +0.055] | 9/13 |
| i050 | C1 i007 ffanneal | +0.028 [+0.000, +0.058] | 2/9 | +0.036 | -0.009 | +0.025 [-0.002, +0.059] | 9/10 |
| i051 | C1 alt i006 earlywide | +0.023 [-0.002, +0.048] | 2/9 | +0.022 | +0.013 | -0.001 [-0.021, +0.020] | 8/6 |

Verdict: none confirmed. All four are level with BASE at 1,800 s (within noise) and none passes the valley gate (every
valley-change CI includes 0). The toolkit found no confirm-stage null with matching recorder setting (only b036 is
recorded); a descriptive null b036 vs b018 (mixed recorder) gives valley -0.008 [-0.041, +0.032]. The 300-s screen
gains of block 1 (-0.06 to -0.17) do not carry to 1,800 s on fresh topologies; A1's alignment ranking is the only
nominee leaning toward deeper valleys. Nodes i048-i051 closed as rejected with these numbers.
