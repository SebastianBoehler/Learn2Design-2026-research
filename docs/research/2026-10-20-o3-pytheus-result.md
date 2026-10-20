# O3 result: donor transfer does not help on PyTheus-type quantum-optics graphs (October 20, 2026)

Testbed and predeclared rule: [O3 protocol](2026-10-20-o3-pytheus-protocol.md). Code: `lab/transfer/o3_pytheus/`.
Raw: `lab/transfer/o3_pytheus/campaign/` (archive of 48 n = 8, d = 3 planted targets; 480 test runs = 24 targets ×
4 arms × 5 seeds at 100,000 evaluations; Galvani V100 nodes, CPU JAX, Oct 20).

| Arm | Lock rate (F ≥ 0.999) | Median evaluations to lock (censored at B) |
|---|---|---|
| cold start | 0.842 | 2,352 |
| donor library | 0.900 | 2,300 |
| shuffled donors | 0.917 | 2,448 |
| random restarts | 0.800 | 2,884 |

Paired sign tests on censored evaluations-to-lock (ties dropped): library vs cold 44 wins / 67 losses (p = 0.036, the
library is *slower* more often); shuffled vs cold 40 / 73 (p = 0.0025); library vs shuffled 61 / 49 (p = 0.29); library
vs restarts 91 / 21 (p = 1.4e-11).

**Reading by the predeclared rule: transfer is not supported.** (1) fails — the library's lock rate is +0.058 over cold
(< 0.15) and its median evaluations are not ≤ 0.5 × cold's; (2) the paired test is significant in the wrong direction;
(3) fails — shuffled donors do as well as real ones. Cold start already locks 84 % of runs, the near-single-basin
regime the protocol named as a risk; the pipeline's fixed prior and audition cost (≈ 1,650 evaluations) makes easy locks
later. The one positive: library beats plain random restarts strongly, i.e. the audition stage helps, the donors do not.

Not yet done: the pruned-design fidelity gate (per-run `inspection` is stored; pruned PyTheus fidelity per arm), and the
harder regime the protocol defers (larger n, named states such as GHZ/W/Dicke, archive-size curve) where cold start
locks less often and transfer could still show.
