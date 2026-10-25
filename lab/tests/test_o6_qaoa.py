"""O6 QAOA MaxCut transfer testbed: simulator exactness, symmetries, instances and arm budgets."""

from __future__ import annotations

import json

import numpy as np
import pytest

jax = pytest.importorskip("jax")

from lab.transfer.o6_qaoa import qaoa  # noqa: E402
from lab.transfer.o6_qaoa.arms import ARMS, PipelineConfig, load_library, run_arm  # noqa: E402
from lab.transfer.o6_qaoa.instances import (  # noqa: E402
    archive_specs, graph_key, instance, random_regular)
from lab.transfer.o6_qaoa.instances import test_specs as make_test_specs  # noqa: E402
from lab.transfer.o6_qaoa.landscape import lock_threshold, summarise  # noqa: E402
from lab.transfer.o6_qaoa.summarise import sign_test  # noqa: E402

qaoa.use_float64()


def dense_loss(edges, n: int, x: np.ndarray, p: int) -> float:
    """Independent dense reference: full 2^n matrices and scipy expm (no shared kernel code)."""
    from scipy.linalg import expm
    z = np.array([[(k >> (n - 1 - j)) & 1 for j in range(n)] for k in range(2**n)])
    c = np.array([sum(z[k, a] != z[k, b] for a, b in edges) for k in range(2**n)], float)
    sx = np.array([[0, 1], [1, 0]])
    bsum = sum(np.kron(np.kron(np.eye(2**j), sx), np.eye(2 ** (n - j - 1))) for j in range(n))
    psi = np.ones(2**n, complex) / 2 ** (n / 2)
    for k in range(p):
        psi = expm(-1j * x[p + k] * bsum) @ (np.exp(-1j * x[k] * c) * psi)
    return 1 - float(np.sum(c * np.abs(psi) ** 2)) / c.max()


@pytest.fixture(scope="module")
def small():
    return instance("u3r:n=8:s=5")


def _loss(inst, x, p):
    v, _ = qaoa.kernels(inst["n"], p)
    return np.asarray(v(jax.numpy.asarray(np.atleast_2d(x)), jax.numpy.asarray(inst["cut"]), inst["maxcut"]))


def test_graphs_are_simple_connected_cubic():
    for n, s in ((12, 0), (18, 3)):
        edges = random_regular(n, 3, s)
        deg = np.bincount(np.array(edges).ravel(), minlength=n)
        assert len(edges) == 3 * n // 2 and np.all(deg == 3) and len(set(edges)) == len(edges)
    assert random_regular(12, 3, 7) == random_regular(12, 3, 7)


def test_value_matches_dense_reference(small):
    p = 3
    x = qaoa.random_angles(np.random.default_rng(0), 1, p)[0]
    assert abs(_loss(small, x, p)[0] - dense_loss(small["edges"], small["n"], x, p)) < 1e-12


def test_odd_block_count_matches_reference():
    inst = instance("u3r:n=10:s=2")   # 10 qubits = blocks 4, 4, 2
    x = qaoa.random_angles(np.random.default_rng(3), 1, 2)[0]
    assert abs(_loss(inst, x, 2)[0] - dense_loss(inst["edges"], 10, x, 2)) < 1e-12


def test_adjoint_gradient_matches_finite_differences(small):
    p = 4
    v, vg = qaoa.kernels(small["n"], p)
    c = jax.numpy.asarray(small["cut"])
    x = qaoa.random_angles(np.random.default_rng(1), 2, p)
    loss, grad = vg(jax.numpy.asarray(x), c, small["maxcut"])
    eps = 1e-6
    for i in range(2 * p):
        e = np.zeros_like(x)
        e[:, i] = eps
        fd = (np.asarray(v(jax.numpy.asarray(x + e), c, small["maxcut"]))
              - np.asarray(v(jax.numpy.asarray(x - e), c, small["maxcut"]))) / (2 * eps)
        assert np.allclose(np.asarray(grad)[:, i], fd, atol=1e-8)
    assert np.allclose(np.asarray(loss), np.asarray(v(jax.numpy.asarray(x), c, small["maxcut"])))


def test_family_symmetries_preserve_value(small):
    p = 4
    x = qaoa.random_angles(np.random.default_rng(2), 1, p)[0]
    base = _loss(small, x, p)[0]
    shifted = x.copy()
    shifted[2] += np.pi           # gamma_3 + pi with beta_3.. sign flip (odd degree)
    shifted[p + 2:] *= -1
    variants = [qaoa.canonical(x, p), -x, x + np.r_[np.zeros(p), np.full(p, np.pi / 2)], shifted, qaoa.wrap(x + 7, p)]
    for y in variants[:4]:
        assert abs(_loss(small, y, p)[0] - base) < 1e-12
    c = qaoa.canonical(x, p)
    assert np.all((c[:p] >= 0) & (c[:p] < np.pi)) and np.all(np.abs(c[p:]) <= np.pi / 4 + 1e-12)


def test_interp_and_shuffle_shapes():
    x = np.array([0.1, 0.2, 0.5, 0.4])  # p = 2: gammas, betas
    up = qaoa.interp_up(x, 2)
    assert up.shape == (6,)
    assert np.allclose(up[:3], [0.1, 0.5 * 0.1 + 0.5 * 0.2, 0.2])  # endpoints kept, middle interpolated
    sh = qaoa.shuffle_layers(np.arange(8.0), 4, np.random.default_rng(0))
    assert sorted(sh[:4]) == [0, 1, 2, 3] and sorted(sh[4:]) == [4, 5, 6, 7]


def test_specs_disjoint_and_sizes():
    arch, test = archive_specs(48), make_test_specs(24)
    assert not set(arch) & set(test)
    assert not {graph_key(s) for s in test[:6]} & {graph_key(s) for s in arch[:8]}
    assert {instance(s)["n"] for s in arch[:4]} == {12, 14, 16, 18}


def test_lock_and_gate_summary():
    best = np.array([0.05, 0.0505, 0.08, 0.1])
    s = summarise(best)
    assert s["threshold"] == pytest.approx(lock_threshold(0.05)) and s["p"] == 0.5
    assert sign_test(10, 0) < 0.01 and sign_test(3, 3) == 1.0


def _write_library(path, p: int) -> None:
    rng = np.random.default_rng(4)
    with open(path, "w") as f:
        for k, spec in enumerate(["u3r:n=8:s=11", "u3r:n=10:s=12", "u3r:n=8:s=13"]):
            row = {"spec": spec, "n": int(spec.split("n=")[1].split(":")[0]), "depth": p,
                   "x": qaoa.random_angles(rng, 1, p)[0].tolist(), "loss": 0.1}
            f.write(json.dumps(row) + "\n")


@pytest.mark.parametrize("arm", ARMS)
def test_every_arm_spends_exactly_the_budget(tmp_path, small, arm):
    p = 3
    lib = tmp_path / "lib.jsonl"
    _write_library(lib, p)
    donors = load_library(str(lib), p)
    cfg = PipelineConfig(budget=600, pool=6, audition=4, keep=2, steps0=10, ladder_steps=20)
    r = run_arm(arm, small, p, cfg, seed=0, donors=donors)
    assert cfg.budget - 2 <= r["evaluations"] <= cfg.budget + 1e-9  # integer steps of the batch (INTERP: weighted)
    assert 0 < r["best_ratio"] <= 1 and np.isfinite(r["best_loss"])
    assert abs(_loss(small, np.array(r["best_x"]), p)[0] - r["best_loss"]) < 1e-10
