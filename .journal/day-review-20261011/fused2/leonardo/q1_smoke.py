"""Leonardo 1675 Q1 smoke: GPU visible, objective parity on 64 lib-v4 donors of R4 c1 against INIT1's Galvani raw
merits, and the wall time of batched fused-objective calls (batch 1, 8, 16)."""
import json, sys, time
import numpy as np
import jax
jax.config.update('jax_enable_x64', True)
import differometor_fast as dff
import s2ft_base as B

print('devices', jax.devices(), flush=True)
s = json.load(open(sys.argv[1]))
obj = dff.make_fast_objective(s['topology_seed'], kind='root', max_time=1e9)
keys = [B.pair_key(p) for p in obj.optimization_pairs]
lb, ub = np.asarray(obj.bounds, dtype=np.float64)
lib = B.load_library('assets/lib-v4.json')
rows = s['rows'][:64]
X = np.array([B.transplant(lib[r['entry']]['kv'], keys, lb, ub) for r in rows])
f = jax.jit(jax.vmap(obj._problem.objective_function_aux))
loss, aux = f(X)
m = B.merit(np.asarray(loss), np.asarray(aux['is_feasible']), np.asarray(aux['penalty']))
d = np.abs(m - np.array([r['raw_merit'] for r in rows]))
print(f'parity vs Galvani raw merit (64 donors): max {d.max():.3e} median {np.median(d):.3e}', flush=True)
for b in (1, 8, 16):
    g = jax.jit(jax.vmap(obj._problem.objective_function_aux))
    jax.block_until_ready(g(X[:b]))
    t = time.perf_counter()
    for _ in range(20):
        jax.block_until_ready(g(X[:b]))
    print(f'batch {b}: {(time.perf_counter() - t) / 20:.4f} s per call', flush=True)
