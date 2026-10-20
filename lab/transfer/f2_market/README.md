# F2: synthetic market with a planted optimum (transfer testbed)

Question: does the pipeline "archive of solved instances -> donor transfer -> screened successive-halving
audition -> parallel Adam" transfer to strategy tuning in a market whose generative process is known?
Protocol (predeclared): [docs/research/2026-10-20-f2-market-protocol.md](../../../docs/research/2026-10-20-f2-market-protocol.md).
Plan context: F2 in [2026-10-19-transfer-testbeds.md](../../../docs/research/2026-10-19-transfer-testbeds.md).

| file | role |
|---|---|
| `market.py` | generative process (lead-lag signals with hidden delays, 2-state volatility regime, costs), strategy (84 parameters), JAX objective |
| `reference.py` | train / test / population path sets per instance; reference optimum = planted parameters refined on the population set |
| `optim.py` | batched Adam, evaluation accounting, curve, screen + successive-halving audition |
| `arms.py` | cold, restarts, donor, shuffled arms at equal evaluation budget |
| `runner.py` | one (instance, arm, seed) -> `result.json` |
| `factory.py` | cold-solves archive instances (seeds < 1000) -> JSONL |
| `summarise.py` | protocol metrics and paired contrasts (bootstrap over instances) |
| `jobs.txt` | Galvani job list (one command per line) |

Tests: `.venv/bin/python -m pytest -q lab/tests/test_f2_market.py` (about 40 s on CPU; fidelity checks plus
a smoke of every arm on a small family).

Units: one evaluation = one train-objective call (value or value+gradient) for one parameter vector.
Skill = J_test(best) / J_test(reference); 1 = in-class optimum, 0 = flat. Lock = skill >= 0.95 out of sample.
Only `.venv` packages are needed (jax, numpy); no extra venv.
