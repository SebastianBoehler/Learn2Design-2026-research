"""Offline physics of endpoints on CPU (float64, the reference dfbench UIFOProblem = the official objective):
per-frequency loss on the 50-point competition grid (20-5000 Hz, log-spaced), sensitivity loss, penalty, feasibility,
and ST1's power diagnostics (lab/st1/diagnose.py, the power-route basin assignment). Per topology: the topology
string, parameter count and bounds.

Per-frequency loss l_f = log10(S_f / S_Voyager,f); the sensitivity loss is mean_f l_f, so band contributions add up.
Costs about 1 s (sensitivity) + 3 s (power diagnostics) per endpoint plus about 20 s per topology on one CPU core.

    .venv/bin/python -m lab.atlas.physics worker IN.jsonl > OUT.jsonl    (rows {design, topology_seed, x})
Results are cached append-only in <atlas>/physics.jsonl and <atlas>/topologies.jsonl (tracked; small).
"""
import contextlib
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
PY = str(ROOT / ".venv/bin/python")
STATS = dict(jit=0, eager=0)


def _worker(path):
    import jax
    jax.config.update("jax_enable_x64", True)
    import jax.numpy as jnp
    import numpy as np
    sys.path[:0] = [str(F2), str(ROOT / "lab/st1")]
    from dfbench.problems import UIFOProblem
    import diagnose
    from pf0_power_census import tracer as make_tracer
    from s2ft_base import pair_key
    rows = [json.loads(l) for l in Path(path).read_text().splitlines() if l.strip()]
    cur = None
    for r in rows:
        t = int(r["topology_seed"])
        if cur is None or cur[0] != t:
            _restore_simulate()
            with contextlib.redirect_stdout(sys.stderr):
                p = UIFOProblem(size=3, topology_seed=t)
            info = p.structure_info
            info = info() if callable(info) else info
            target = np.asarray(p._target_sensitivities, float).ravel()
            _jit_simulate(p)
            sens = jax.jit(p.calculate_sensitivity)
            aux = jax.jit(p.objective_function_aux)
            cur = (t, p, make_tracer(p), [pair_key(q) for q in p.optimization_pairs], target, sens, aux)
            print(json.dumps(dict(kind="topology", topology_seed=t, topology=info.get("topology_string"),
                                  n_params=int(info.get("n_params")), keys=cur[3],
                                  frequencies=np.asarray(p.frequencies, float).tolist(),
                                  bounds=np.asarray(p.bounds, float).tolist())), flush=True)
        _, p, tr, keys, target, sens, aux = cur
        x = jnp.asarray(np.asarray(r["x"], float))
        try:
            lf = np.log10(np.asarray(sens(x), float).ravel() / target)
            loss, a = aux(x)
            d = diagnose.diagnose(p, tr, keys, r["x"])
            out = dict(kind="design", design=r["design"], topology_seed=t, loss=float(loss),
                       sensitivity_loss=float(a["sensitivity_loss"]), penalty=float(a["penalty"]),
                       feasible=bool(a["is_feasible"]), lf=[round(float(v), 7) for v in lf],
                       diag={k: d[k] for k in ("n_hard_at_limit", "legs_gt3MW", "legs_gt1MW", "series3", "top_legs",
                                               "top_leg_MW", "lock_frac", "max_hard_MW", "n_gt_1MW")})
        except Exception as e:  # noqa: BLE001  (recorded; the design gets no physics row)
            out = dict(kind="design", design=r["design"], topology_seed=t, error=f"{type(e).__name__}: {e}"[:300])
        print(json.dumps(out), flush=True)


def _jit_simulate(p):
    """ST1's diagnostics (prune.power_report, pf0 tracer) call differometor's simulate eagerly on the topology's
    carrier arrays; route those calls through one jitted function per topology (same math, ~100x faster on CPU)."""
    import importlib
    import jax
    import prune
    DS = importlib.import_module("differometor.simulate")
    DS = sys.modules.get("differometor.simulate", DS)
    orig = getattr(DS, "_atlas_orig", DS.simulate)
    DS._atlas_orig = orig
    arrays = p._q_arrays
    fast = jax.jit(lambda x: orig(**{**arrays, "optimized_parameters": x}))

    import functools

    @functools.wraps(orig)  # differometor's build step inspects simulate's signature
    def simulate(**kw):
        if kw.keys() == {*arrays, "optimized_parameters"} and all(kw[k] is arrays[k] for k in arrays
                                                                    if k != "optimized_parameters"):
            STATS["jit"] += 1
            return fast(kw["optimized_parameters"])
        STATS["eager"] += 1
        return orig(**kw)
    DS.simulate = prune.simulate = simulate


def _restore_simulate():
    import prune
    DS = sys.modules.get("differometor.simulate")
    if DS is not None and hasattr(DS, "_atlas_orig"):
        DS.simulate = prune.simulate = DS._atlas_orig


def read_cache(atlas_dir):
    d = Path(atlas_dir)
    designs, topos = {}, {}
    for name, store in (("physics.jsonl", designs), ("topologies.jsonl", topos)):
        p = d / name
        if p.exists():
            for line in p.read_text().splitlines():
                if line.strip():
                    r = json.loads(line)
                    store[r["design"] if name == "physics.jsonl" else r["topology_seed"]] = r
    return designs, topos


def compute(atlas_dir, todo, workers=None, log=print):
    """todo: [{design, topology_seed, x}] not yet cached -> appended to the caches. Parallel by topology."""
    atlas_dir = Path(atlas_dir)
    atlas_dir.mkdir(parents=True, exist_ok=True)
    by = {}
    for r in todo:
        by.setdefault(int(r["topology_seed"]), []).append(r)
    if not by:
        return 0
    workers = workers or max(1, min(len(by), (os.cpu_count() or 2) - 2))
    groups = [[] for _ in range(workers)]
    for i, (_, rs) in enumerate(sorted(by.items(), key=lambda kv: -len(kv[1]))):
        min(groups, key=len).extend(rs) if i >= workers else groups[i].extend(rs)
    have_topos = read_cache(atlas_dir)[1]
    env = dict(os.environ, JAX_PLATFORMS="cpu", XLA_FLAGS="--xla_cpu_multi_thread_eigen=false intra_op_parallelism_threads=1",
               OMP_NUM_THREADS="1", PYTHONPATH=str(ROOT))

    def one(g):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
            fh.write("".join(json.dumps(r) + "\n" for r in g))
        proc = subprocess.Popen([PY, "-m", "lab.atlas.physics", "worker", fh.name], stdout=subprocess.PIPE,
                                stderr=subprocess.DEVNULL, text=True, cwd=ROOT, env=env)
        n = 0
        for line in proc.stdout:
            if not line.startswith("{"):
                continue
            r = json.loads(line)
            if r["kind"] == "topology":
                if r["topology_seed"] not in have_topos:
                    _append(atlas_dir / "topologies.jsonl", r)
                    have_topos[r["topology_seed"]] = r
            else:
                _append(atlas_dir / "physics.jsonl", r)
                n += 1
        proc.wait()
        os.unlink(fh.name)
        return n

    log(f"physics: {len(todo)} designs on {len(by)} topologies, {workers} CPU workers")
    with ThreadPoolExecutor(workers) as ex:
        done = sum(ex.map(one, [g for g in groups if g]))
    return done


def _append(p, rec):
    sys.path.insert(0, str(ROOT))
    from lab.agentkit.paths import append_jsonl
    append_jsonl(p, rec)


if __name__ == "__main__":
    if sys.argv[1:2] == ["worker"]:
        _worker(sys.argv[2])
