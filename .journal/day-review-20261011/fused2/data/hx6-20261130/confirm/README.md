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
