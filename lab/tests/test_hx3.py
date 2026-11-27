"""Narrow tests of the HX3 speed-ups (lab/hx3): eval-budget clock, low-fi charging, virtual time, brief, cache key,
rank statistics and plan lines. GPU behaviour is measured on Leonardo, not here."""
import importlib.util
import json
import shutil
import subprocess
import sys
import time
import types
from pathlib import Path

import numpy as np
import pytest

HX3 = Path(__file__).resolve().parents[1] / "hx3"
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hx1"))
sys.path.insert(0, str(HX3))
import budget as BG  # noqa: E402
import jaxcache  # noqa: E402
from lowfi_rank import compare, spearman, topk_recall  # noqa: E402

DIM, CHUNK = 5, 4


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def fake_ctx(clock):
    def vg(z):
        assert len(z) == CHUNK
        f = np.sum((z - 1.0) ** 2, axis=1)
        return f, 2 * (z - 1.0)

    def lowfi(nf):
        return lambda z: (np.sum((z - 1.0) ** 2, axis=1) + 0.01 * nf, 2 * (z - 1.0))
    lb, ub = np.full(DIM, -1.0), np.full(DIM, 1.0)
    return BG.Context3(vg, CHUNK, clock, [f"k{i}" for i in range(DIM)], ["tuning"] + ["mass"] * (DIM - 1),
                       [None] * DIM, lb, ub, "T", [], lambda *a: None, 3, lowfi, None,
                       lowfi_cost={5: 0.1, 10: 0.25, 25: 0.5})


def test_budget_clock_counts_equivalents():
    clock = BG.EvalBudgetClock(time.time(), eval_budget=20, ref_rate=2.0)
    ctx = fake_ctx(clock)
    assert clock.budget == 10.0 and ctx.remaining() == 10.0
    ctx.eval_z(np.zeros((8, DIM)))
    assert clock.equiv == 8 and ctx.elapsed() == 4.0
    ctx.eval_z_lowfi(np.zeros((8, DIM)), 10)  # 8 rows x 0.25
    assert clock.equiv == 10 and ctx.lowfi_by_nfreq == {"10": 8} and "10" in clock.first_lowfi_s
    with pytest.raises(BG.BudgetExhausted):
        ctx.eval_z(np.zeros((40, DIM)))
    assert 20 <= clock.equiv < 20 + CHUNK and clock.out()  # at most one chunk over, as the wall clock
    assert clock.trace[0][0] == 2.0  # virtual seconds after the first 4-row chunk that set the best
    assert clock.wall_trace and clock.first_eval_wall_s is not None


def test_lowfi_charge_stops_inside_a_large_call():
    clock = BG.EvalBudgetClock(time.time(), eval_budget=1.0, ref_rate=1.0)
    ctx = fake_ctx(clock)
    with pytest.raises(BG.BudgetExhausted):
        ctx.eval_z_lowfi(np.zeros((400, DIM)), 5)  # 0.4 per chunk: stops after 3 chunks, not 100
    assert ctx.lowfi_evals == 3 * CHUNK


def test_wall_mode_matches_hx1_scoring():
    from context import Clock
    clock = BG.WallClock(time.time(), 5.0)
    ref = Clock(time.time(), 5.0)
    ctx = fake_ctx(clock)
    Z = np.random.default_rng(0).normal(size=(8, DIM))
    m, _ = ctx.eval_z(Z)
    ref.see(m, Z)
    assert clock.best == ref.best and clock.evals == ref.evals and clock.equiv == 8
    assert not clock.out()


def test_virtual_time_patches_candidate_and_is_deterministic():
    src = ("import time\nfrom time import perf_counter\nimport numpy as np\n"
           "def search(ctx):\n"
           "    t0 = time.time(); z = np.zeros((4, ctx.dim))\n"
           "    while True:\n"
           "        time.sleep(0.001)\n"
           "        f, g = ctx.eval_z(z)\n"
           "        rate = 4 / max(time.time() - t0, 1e-9)\n"
           "        z = z - (0.05 if rate > 1.5 else 0.2) * g + 1e-3 * perf_counter() * 0\n")
    bests = []
    for _ in range(2):
        mod = types.ModuleType("cand")
        exec(compile(src, "cand", "exec"), mod.__dict__)
        clock = BG.EvalBudgetClock(time.time(), eval_budget=200, ref_rate=2.0)
        assert sorted(BG.virtualise_time(mod, clock)) == ["perf_counter", "time"]
        with pytest.raises(BG.BudgetExhausted):
            mod.search(fake_ctx(clock))
        bests.append((clock.best, clock.trace))
    assert bests[0] == bests[1]


def test_hx3_brief_extends_frozen_hx1_brief():
    hx1 = load("task_hx1_t", HX3.parent / "hx1" / "task.py")
    t3 = load("task_hx3_t", HX3 / "task.py")
    text = t3.task_text("ctl: -0.1", timing=dict(lowfi_cost={5: 0.11, 10: 0.22, 25: 0.55}, budget_min=10))
    assert "deep early" in text and "minute 10" in text and "circulator" in text and "0.22 of a full" in text
    assert "Lock transplants" in text and "Start deep" in text and "ctl: -0.1" in text
    assert t3.HX1_SCORE in hx1.TASK and t3.HX1_SCORE not in text
    assert text.index("## HX3 recommended") < text.index("## Related work") < text.index("## Interface")
    assert t3.parse is not None


def test_cache_key_tracks_code(tmp_path):
    (tmp_path / "a.py").write_text("x = 1\n")
    k1, ident = jaxcache.cache_key([tmp_path], "A100")
    assert k1 == jaxcache.cache_key([tmp_path], "A100")[0]
    assert k1 != jaxcache.cache_key([tmp_path], "H100")[0]
    (tmp_path / "a.py").write_text("x = 2\n")
    assert k1 != jaxcache.cache_key([tmp_path], "A100")[0]
    assert "jax" in ident["packages"]


def test_rank_statistics():
    a = np.arange(10.0)
    assert spearman(a, a ** 3) == pytest.approx(1.0) and spearman(a, -a) == pytest.approx(-1.0)
    assert topk_recall(a, a, 3, 5) == 1.0
    full = np.array([-0.5, -0.2, 1000.5, 0.1, -0.4])
    out = compare({5: full + 0.01, 10: full, 25: full, 50: full})
    assert out["10"]["n_feasible_full"] == 4 and out["10"]["spearman_feasible"] == pytest.approx(1.0)
    assert out["5"]["mean_diff"] == pytest.approx(0.01)


def test_plan_lines_parse():
    L = load("hx3_leonardo_t", HX3 / "leonardo.py")
    lines = (L.plan_cache() + L.plan_solo() + L.plan_pack() + L.plan_pack(gpu3="mps8") + L.plan_lowfi()
             + L.plan_det(90000, 180.0, {"5": 0.1, "10": 0.2, "25": 0.5}))
    for line in lines:
        gpu, wave, name, kill, script, *rest = line.split()
        assert gpu in "0123" and wave.isdigit() and kill.isdigit() and script.endswith(".py")
        assert "--out" not in rest
    assert sum(l.startswith("2 ") for l in L.plan_pack()) == 8
    det = [l for l in L.plan_det(1, 1.0, {"10": 0.2}) if "--lowfi-cost" in l][0]
    assert json.loads(det.split("--lowfi-cost ")[1].split()[0]) == {"10": 0.2}


@pytest.mark.skipif(shutil.which("bash") is None, reason="bash")
def test_pack_gpu_runs_waves(tmp_path):
    b = tmp_path / "bin"
    b.mkdir()
    (b / "nvidia-smi").write_text("#!/bin/bash\necho fake\n")
    (b / "python").write_text('#!/bin/bash\necho "N=$HX3_PACK_N slot=$HX3_PACK_SLOT frac=$XLA_PYTHON_CLIENT_MEM_FRACTION $*"\n')
    (b / "timeout").write_text('#!/bin/bash\nshift 2; exec "$@"\n')
    for f in b.iterdir():
        f.chmod(0o755)
    plan = tmp_path / "plan"
    plan.write_text("0 1 a 60 x.py --k 1\n0 1 b 60 x.py\n0 2 c 60 x.py --c {\"5\":0.1}\n1 1 d 60 x.py\n")
    env = {"PATH": f"{b}:/usr/bin:/bin", "H": str(tmp_path)}
    subprocess.run(["bash", str(HX3 / "pack_gpu.sh"), "0", str(plan), str(tmp_path / "o")], env=env, check=True,
                   timeout=60)
    o = tmp_path / "o"
    assert (o / "a.err").read_text().startswith("N=2 slot=0 frac=0.450")
    assert (o / "b.err").read_text().startswith("N=2 slot=1")
    assert '--c {"5":0.1} --out' in (o / "c.err").read_text() and "N=1" in (o / "c.err").read_text()
    assert not (o / "d.err").exists()
