"""Static op census of the jitted objectives: a GPU cost proxy that needs no GPU.

From the jaxpr (after autodiff), for each impl x mode:
* scatters by element type; for scatters wider than 64 bits (c128) the number of
  scatter index tuples, i.e. the serial while-loop trips XLA:GPU's scatter expander
  generates for them (``c128_scatter_trips``);
from the lowered HLO: gathers, while loops, custom calls (LAPACK here; cuSOLVER/cuBLAS on GPU) and dots;
from the CPU-optimised HLO: the number of entry-level kernels (fusions + unfused ops +
custom calls).  XLA:GPU fuses similarly, so this approximates GPU launches per call
outside loops.
Usage: python hlo_census.py [SEED] [IMPL ...]   -> results_hlo_census_SEED.json"""
import collections, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(1, os.path.dirname(HERE))
os.environ.setdefault("MPLCONFIGDIR", os.path.join(os.path.dirname(HERE), ".mpl"))
import numpy as np, jax, jax.numpy as jnp
import jax.extend.core  # noqa: F401
from dfbench.problems.uifo.uifo_problem import UIFOProblem
import objective2 as O

SKIP = ("parameter", "constant", "get-tuple-element", "tuple", "bitcast")


def _subjaxprs(params):
    for v in params.values():
        for x in (v if isinstance(v, (tuple, list)) else (v,)):
            if isinstance(x, jax.extend.core.ClosedJaxpr):
                yield x.jaxpr
            elif isinstance(x, jax.extend.core.Jaxpr):
                yield x


def _jaxpr_scatters(jaxpr, acc):
    """Scatter eqns by dtype, and index tuples (= serial trips) of the >64-bit ones."""
    for e in jaxpr.eqns:
        if e.primitive.name.startswith("scatter"):
            dt = str(e.invars[0].aval.dtype)
            acc["by_type"][dt] += 1
            if np.dtype(dt).itemsize > 8:
                ish = e.invars[1].aval.shape
                acc["trips"] += int(np.prod(ish[:-1])) if len(ish) > 1 else 1
                acc["count"] += 1
        for sub in _subjaxprs(e.params):
            _jaxpr_scatters(sub, acc)
    return acc


def census(fn, z):
    acc = _jaxpr_scatters(jax.make_jaxpr(fn)(z).jaxpr, dict(by_type=collections.Counter(), trips=0, count=0))
    scat, trips = dict(acc["by_type"]), acc["trips"]
    low = jax.jit(fn).lower(z)
    hlo = low.as_text(dialect="hlo")
    ops = collections.Counter(re.findall(r" = [^ ]+ ([a-z\-]+)\(", hlo))
    targets = collections.Counter(re.findall(r'custom_call_target="([^"]+)"', hlo))
    opt = low.compile().as_text()
    entry = opt[opt.index("ENTRY"):]
    entry = entry[: entry.index("\n}")]
    kinds = collections.Counter(m.group(1) for m in re.finditer(r" = [^ ]+ ([a-z\-]+)\(", entry))
    return dict(scatter_by_type=scat, c128_scatter_trips=trips, gather=ops.get("gather", 0), while_=ops.get("while", 0),
                custom_call=ops.get("custom-call", 0), custom_targets=dict(targets), dot=ops.get("dot", 0),
                hlo_ops=sum(ops.values()),
                cpu_entry_kernels=sum(v for k, v in kinds.items() if k not in SKIP),
                cpu_entry_top=dict(kinds.most_common(6)))


def main():
    seed = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 1491006541
    names = [a for a in sys.argv[1:] if not a.isdigit()] or list(O.IMPLS)
    prob = UIFOProblem(size=3, topology_seed=seed)
    z = jnp.zeros(prob.n_params)
    path = os.path.join(HERE, f"results_hlo_census_{seed}.json")
    res = json.load(open(path)) if os.path.exists(path) else {}
    for name in names:
        f = O.IMPLS[name](prob)
        for mode, g in (("value", f), ("value_and_grad", jax.value_and_grad(f, has_aux=True))):
            res[f"{name}.{mode}"] = r = census(g, z)
            print(name, mode, json.dumps(r), flush=True)
            json.dump(res, open(path, "w"), indent=1)


if __name__ == "__main__":
    main()
