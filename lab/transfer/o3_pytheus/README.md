# O3: PyTheus-type quantum-optics graph design (transfer testbed)

Does the pipeline (archive → donor transfer → prior-ranked successive-halving audition →
parallel Adam) transfer to Krenn-lineage graph design? Protocol, written before results:
[docs/research/2026-10-20-o3-pytheus-protocol.md](../../../docs/research/2026-10-20-o3-pytheus-protocol.md).

Environment: `.venv-o3` (uv, Python 3.11, pytheusQ 1.2.21, jax 0.10.2), separate from `.venv`.

```bash
uv venv .venv-o3 --python 3.11 && uv pip install --python .venv-o3/bin/python pytheusQ==1.2.21 jax==0.10.2 numpy pytest
```

| File | Role |
|---|---|
| `objective.py` | complete-graph vocabulary (n, d), memoised perfect-matching state, batched loss/grad (target is a runtime argument; one compile per vocabulary) |
| `instances.py` | planted-graph targets (F = 1 reachable) and named states; disjoint archive/test seed ranges |
| `check_pytheus.py` | parity gate against PyTheus `lossfunctions.fidelity` and its finite differences → `evidence/parity.json` |
| `optimize.py` | projected Adam in `lax.scan` chunks, evaluation tracker, successive halving, same-type shuffle |
| `arms.py` | cold, restarts, library, shuffled at equal evaluation budget |
| `inspect_design.py` | support, dynamic range, saturation, pruned fidelity, 1 % noise, PyTheus' own pruned-graph fidelity |
| `factory.py` | archive builder (restarts arm, no donors) → JSONL with weights |
| `run.py`, `shard.py` | one cell → `result.json`; a resumable shard of cells in one process |
| `make_jobs.py` → `jobs.txt` | Galvani command lines and compute estimate |

Checks: `.venv-o3/bin/python -m lab.transfer.o3_pytheus.check_pytheus --out lab/transfer/o3_pytheus/evidence/parity.json`
and `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-o3/bin/python -m pytest -q -o addopts='' lab/tests/test_o3_pytheus.py`.

Notes: PyTheus 1.2.21 `Graph.getStateCatalog` fails on non-complete graphs (ragged tensor), so the
independent pruned-graph check calls `pytheus.theseus` directly. `vmap` over per-matching einsums was
100× slower than the explicit batched recursion at n = 8, d = 3.
