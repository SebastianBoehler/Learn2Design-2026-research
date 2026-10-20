# O2 photonics transfer testbed

Does archive → donor transfer → prior-ranked successive-halving audition → parallel Adam carry over
from UIFO to a pixel-based photonics family? Protocol (predeclared):
[docs/research/2026-10-20-o2-photonics-protocol.md](../../../docs/research/2026-10-20-o2-photonics-protocol.md).

Family: invrs-gym lightweight wavelength demultiplexer (ceviche FDFD, 80 × 80 design pixels), with
instances given by channel pair (λ1 → port 2, λ2 → port 3). Lock = binarised design meets the invrs spec.

| File | Role |
|---|---|
| `problem.py` | instance builder, θ → density (blur + projection + border pixels), evaluation, pack/mirror/upsample |
| `instances.py` | frozen archive (24) and test (8) channel pairs, pilot pair |
| `chains.py` | budgeted Adam chains, binary checks, successive-halving audition, curve tracking |
| `library.py` | archive loading, mirror augmentation, prior ranking, shuffled-donor control |
| `runner.py` | one run (arm × instance × seed) → `result.json` |
| `batch.py` | grid of runs in a spawn process pool (resumable) |
| `factory.py` | solves archive instances from cold start → JSONL shards (resumable) |
| `fidelity.py` | gradient vs finite differences, mirror symmetry, 20/10 nm re-simulation |
| `analyze.py` | lock rates, evaluations-to-lock, paired sign tests, predeclared verdict |
| `make_jobs.py` → `jobs.txt` | one command per Slurm job, with the compute estimate |
| `checks/` | pilot calibration (reserved instance) and fidelity on random designs |

Environment: `.venv-o2` (uv, Python 3.11, `requirements.txt`; jax 0.10.2), separate from `.venv`.
ceviche runs SciPy sparse LU on the CPU, so a GPU does not speed it up; throughput = worker processes.

```bash
.venv-o2/bin/python -m pytest -q lab/tests/test_o2_photonics.py
```

Outputs land in `archive/` (factory shards), `runs/main/<instance>_<arm>_s<seed>/result.json` and
`checks/`. Directory names avoid the repository's ignored `data/` and `results/` patterns.
