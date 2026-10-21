# O4: esQueranto heralded non-Gaussian state preparation (transfer testbed)

Does the pipeline (archive → donor transfer → prior-ranked successive-halving audition → parallel Adam)
transfer to continuous-variable quantum-optics design on esQueranto (Krenn lab, MIT, arXiv 2610.00750)?
Protocol, written before campaign results:
[docs/research/2026-10-21-o4-esqueranto-protocol.md](../../../docs/research/2026-10-21-o4-esqueranto-protocol.md).

Environment: `.venv-o4` (uv, Python 3.12, esQueranto 0.1.0, jax 0.7.2), separate from `.venv`.

```bash
uv venv .venv-o4 --python 3.12 && uv pip install --python .venv-o4/bin/python esQueranto==0.1.0 jax==0.7.2 jaxlib==0.7.2 numpy scipy pytest
```

| File | Role |
|---|---|
| `objective.py` | fixed template (laser + squeezer per mode, beam-splitter mesh, output phase, PNR herald), batched penalised loss/grad; target is a runtime argument (one compile per template and herald pattern) |
| `instances.py` | cat / GKP / ON targets, family "mix", disjoint archive/test seed ranges |
| `reference.py` | independent dense NumPy/SciPy simulation of the template (no esQueranto code) |
| `inspect_design.py` | fidelity gate: cutoff + 8, reference, detector efficiency 0.95, 1 % noise, saturation |
| `optimize.py` | clipped/wrapped Adam in `lax.scan` chunks, exact evaluation tracker, successive halving, same-type shuffle |
| `landscape.py` | cold chains to convergence per instance → p, histogram (go/no-go gate; also the stage-A references) |
| `headstart.py` | donor transplanted to a neighbour vs shuffled vs random vs cross-kind |
| `arms.py`, `factory.py`, `run.py`, `shard.py` | four arms at equal evaluations, archive builder, one cell, resumable shard |
| `summarise.py` | reference best, locks, RMST, bootstrap CIs, sign tests, predeclared reading |
| `make_jobs.py` → `jobs.txt` | Galvani command lines (stages A → B → C) and compute estimate |

## Landscape gate (archive-range instances, before any campaign run)

40 cold chains × 3,000 Adam steps per instance at the campaign template (cutoff 24, leak penalty); p = fraction of
single chains ending within 1.1·best + 1e-4 of the best found. Raw: `evidence/landscape/m3c24-*.json` (3 per kind,
with per-chain losses, histograms and best designs) and `m3c24-*-run1-killed.log` (4 per kind, first 3 identical).

| kind | p per instance | best 1 − F |
|---|---|---|
| cat | 0.17, 0.23, 0.05, 0.15 | 1e-6 – 1e-3 |
| GKP | 0.12, 0.07, 0.03, 0.05 | 0.017 – 0.16 |
| ON | 0.12, 0.23, 0.10, 0.05 | ≈ 0 |

12/12 instances have p ≤ 0.3 (cutoff-16 probe: 18/18, `evidence/landscape/probe-c16/`): multi-basin, unlike O3
(cold lock 84 %). The gate passes.

Head start (`evidence/headstart-c24-*.json`, 9 pairs = 3 per kind; neighbour = same kind, α/a + 0.05 or δ + 0.02;
16 chains × 1,000 steps from each start; lock = the neighbour's own best basin from 24 cold chains × 2,000 steps):

| start | lock (mean of 9) | median initial loss |
|---|---|---|
| transplant (solved neighbour + N(0, 0.02)) | 0.89 | 0.020 |
| cross-kind donor | 0.46 | 0.87 |
| shuffled donor (same-type keys permuted) | 0.35 | 0.84 |
| random | 0.10 | 0.84 |

The one transplant miss (GKP δ 0.415 → 0.435) had a donor stuck in a worse basin (1 − F 0.10 vs the neighbour's
0.05). Shuffled and cross-kind donors beat random: donor value statistics and generic good regions carry signal, so
the shuffled control and the per-kind reading matter for the campaign.

Checks: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-o4/bin/python -m pytest -q -o addopts='' lab/tests/test_o4_esqueranto.py`
(skips without esQueranto). Evidence: `evidence/landscape/` (gate), `evidence/headstart-*.json`, `smoke/` (CPU smoke).

Notes: esQueranto's displacement/squeezing kernels are truncated non-unitarily, so `out.probability` exposes the
cutoff leak; the objective penalises it. Inefficient PNR returns a conditional state on the full cutoff, so
the target is zero-padded there. Compile at cutoff 24 takes ~50 s per batch shape and herald pattern; shards
keep one process per test instance to reuse it.
