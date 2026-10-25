# O6: QAOA MaxCut parameter transfer (transfer testbed)

Does the pipeline (archive → donor transfer → prior-ranked successive-halving audition → parallel Adam) add
anything beyond the literature's QAOA warm starts (INTERP, Zhou et al. 2020; fixed transferred angles, Galda et
al. 2021) on MaxCut for random 3-regular graphs? Protocol, written before campaign data:
[docs/research/2026-10-25-o6-qaoa-protocol.md](../../../docs/research/2026-10-25-o6-qaoa-protocol.md).

Environment: the main `.venv` (jax with float64, numpy; scipy only for the tests). No quantum SDK.

| File | Role |
|---|---|
| `qaoa.py` | exact statevector QAOA (JAX float64), adjoint gradients, angle wrap, family symmetries (`canonical`), layer shuffle, INTERP step |
| `instances.py` | random 3-regular graphs (`u3r:n=..:s=..`), brute-force MaxCut, archive (n 12–18) / test (n 12–16) seed ranges, isomorphism-fingerprint redraw |
| `optimize.py` | wrapped Adam in `lax.scan` chunks, depth-weighted evaluation tracker, successive halving |
| `landscape.py` | cold chains to convergence per graph and depth → p, histogram (go/no-go gate; also stage-A references) |
| `arms.py` | six arms at equal budget: cold, restarts, library, shuffled, interp, median |
| `factory.py`, `run.py`, `shard.py` | archive builder, one cell, resumable shard |
| `summarise.py` | reference best, locks, RMST, mean ratio, bootstrap CIs, sign tests (effect sizes only) |
| `make_jobs.py` → `jobs.txt` | Galvani command lines (stages A → B → C) and compute estimate; **not submitted** |

## Landscape gate (archive-range graphs, before any campaign run)

24 cold chains × 2,000 Adam steps (lr 0.01) per graph and depth; p = fraction of chains ending within
1.02·best + 1e-4 (loss) of the best found. Raw: `evidence/landscape/gate-p*.json` and `.log`.

| depth p | graph | p (lock 2 % + 1e-4) | p at 0.5 % + 1e-5 / 10 % + 1e-4 | best ratio | median chain ratio | distinct end ratios |
|---|---|---|---|---|---|---|
| 6 | u3r:n=12:s=0 | 0.12 | 0.08 / 0.12 | 0.9585 | 0.9384 | 20/24 |
| 6 | u3r:n=14:s=1 | 0.12 | 0.04 / 0.12 | 0.9364 | 0.9129 | 20/24 |
| 6 | u3r:n=12:s=4 | 0.04 | 0.04 / 0.04 | 0.9839 | 0.9651 | 22/24 |
| 6 | u3r:n=14:s=5 | 0.04 | 0.04 / 0.12 | 0.9506 | 0.9258 | 22/24 |
| 8 | u3r:n=12:s=0 | 0.08 | 0.08 / 0.12 | 0.9755 | 0.9626 | 23/24 |
| 8 | u3r:n=14:s=1 | 0.08 | 0.08 / 0.08 | 0.9600 | 0.9445 | 22/24 |
| 8 | u3r:n=12:s=4 | 0.04 | 0.04 / 0.04 | 0.9889 | 0.9815 | 22/24 |
| 8 | u3r:n=14:s=5 | 0.04 | 0.04 / 0.08 | 0.9713 | 0.9510 | 24/24 |
| 10 | u3r:n=12:s=0 | 0.04 | 0.04 / 0.08 | 0.9867 | 0.9694 | 24/24 |
| 10 | u3r:n=14:s=1 | 0.04 | 0.04 / 0.04 | 0.9761 | 0.9595 | 24/24 |
| 10 | u3r:n=12:s=4 | 0.04 | 0.04 / 0.04 | 0.9910 | 0.9839 | 23/24 |
| 10 | u3r:n=14:s=5 | 0.04 | 0.04 / 0.04 | 0.9842 | 0.9708 | 23/24 |

p = 6: median p 0.08, 4/4 graphs with p <= 0.3.
p = 8: median p 0.06, 4/4 graphs with p <= 0.3.
p = 10: median p 0.04, 4/4 graphs with p <= 0.3.

The gate passes at all three depths, so the campaign runs p = 6, 8 and 10. With 24 chains, p = 0.04 means only the best chain itself reached the best ratio, so the true cold-start rate there is lower still. At p = 10 the gate's best may also be short of the global basin: in the pilot, lr 0.003 × 4,000 steps found 0.9928 on graph s = 0, against 0.9867 here. The campaign reference pools all arms, so it is tighter. Chain endpoints spread over 20–24 distinct ratios out of 24, so the landscape is multi-basin like O4 and F2, unlike O3 (cold lock 84 %).

Speed (laptop, batch 8, value+gradient, under load from other sessions): 3–5 ms per evaluation at n = 12
(p 6–10), 9–23 ms at n = 14, 37–68 ms at n = 16, 150–245 ms at n = 18. Mixer applied as 16×16 blocks
(4 qubits per einsum), about 2× faster than one RX pass per qubit; rank-n tensors were 200× slower on XLA CPU.

Checks: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_o6_qaoa.py`
(dense `expm` reference, finite-difference gradients, symmetries, arm budgets). Smoke (mechanics only, not
evidence): `smoke/` with a 4-graph p = 6 archive, all six arms × 2 seeds on test index 1, reference and summary.

Notes: INTERP is near-deterministic (the depth-1 landscape funnels every start to one point), so its seeds
coincide. Ladder evaluations at depth q cost q/p budget units. Donors are canonicalised on load; this does not
change their value on any graph.
