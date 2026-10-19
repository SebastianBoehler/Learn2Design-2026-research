"""GPU parity run: parity.py on the GPU with the full protocol.

Defaults: the 5 legacy seeds + 50 random topology seeds (2 random + 1 saturated point each)
and ALL real designs in designs/designs.jsonl (209 points, 60 topologies); impls
ref (differometor), refin (refined reference), fast (plain v2r, per point), fastr (the
default engine: v2r + carrier refine 3 + core refine 2), fastb (the default engine on all
of a topology's points in one vmap batch: the optimizer's path; on GPU the elementwise
level form), dense (v2d fallback).  Resumable (appends to --out, skips finished points);
``--shard i/n`` splits topologies across jobs.  Refuses to run on a non-GPU backend unless
--allow-cpu.

    XLA_PYTHON_CLIENT_PREALLOCATE=false python gpu_parity.py --out results_parity_gpu.jsonl
    # summary -> results_parity_gpu_summary.json ; exit code 1 if any fast/fastb point fails
"""
import os
import sys

os.environ.setdefault("XLA_PYTHON_CLIENT_PREALLOCATE", "false")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def main():
    argv = sys.argv[1:]
    allow_cpu = "--allow-cpu" in argv
    argv = [a for a in argv if a != "--allow-cpu"]
    import jax
    if jax.default_backend() != "gpu" and not allow_cpu:
        sys.exit(f"backend is {jax.default_backend()!r}, not gpu (pass --allow-cpu to override)")
    defaults = ["--random-seeds", "50", "--design-per-topo", "0", "--impls", "ref", "refin", "fast", "fastb", "fastr", "dense"]
    given = {a for a in argv if a.startswith("--")}
    merged, i = [], 0
    while i < len(defaults):  # keep a default only when the caller did not pass that flag
        j = i + 1
        while j < len(defaults) and not defaults[j].startswith("--"):
            j += 1
        if defaults[i] not in given:
            merged += defaults[i:j]
        i = j
    import parity
    s = parity.main(merged + argv, default_out="results_parity_gpu.jsonl")
    # pass = every default-engine point (fastr per point, fastb batched) within
    # max(1e-12 loss / 1e-9 grad, 10x the measured conditioning floor) of the refined reference
    # and equal feasibility everywhere.  Plain v2r (fast) is reported, not gated: it is expected
    # to exceed the floor on weak topologies such as 2140138500 (README).
    bad = s.get("fastr_vs_refin.failures_beyond_10x_floor") or [
        k for k, v in s.items() if k.endswith("feasible_equal.all") and not v and not k.startswith(("ref_vs", "fast_vs_ref."))]
    fb = s.get("fastb_vs_refin.failures_beyond_10x_floor") or []
    print("plain v2r beyond 10x floor (info):", s.get("fast_vs_refin.failures_beyond_10x_floor"), flush=True)
    print("PASS" if not (bad or fb or s.get("errors")) else f"FAIL {bad} {fb}", flush=True)
    sys.exit(1 if (bad or fb or s.get("errors")) else 0)


if __name__ == "__main__":
    main()
