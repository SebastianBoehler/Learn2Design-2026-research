"""O3 PyTheus testbed: objective, instances, arms and shard runner (small sizes, CPU)."""

import json

import numpy as np
import pytest

jax = pytest.importorskip("jax")

from lab.transfer.o3_pytheus import arms, instances, objective, optimize, shard  # noqa: E402
from lab.transfer.o3_pytheus.inspect_design import inspect  # noqa: E402

V4 = objective.Vocabulary(4, 2)
V6 = objective.Vocabulary(6, 2)


@pytest.fixture(autouse=True, scope="module")
def float64():
    previous = jax.config.jax_enable_x64
    objective.use_float64()
    yield
    jax.config.update("jax_enable_x64", previous)


def brute_state(vocab, w):
    """Explicit sum over coloured perfect matchings (independent of the recursion)."""
    psi = np.zeros((vocab.d,) * vocab.n)
    idx = {e: i for i, e in enumerate(vocab.edges)}
    for pm in vocab.matchings:
        for colors in np.ndindex(*(vocab.d,) * len(pm) * 2):
            ket = [0] * vocab.n
            amp = 1.0
            for k, (i, j) in enumerate(pm):
                a, b = colors[2 * k], colors[2 * k + 1]
                ket[i], ket[j] = a, b
                amp *= w[idx[(i, j, a, b)]]
            psi[tuple(ket)] += amp
    return psi.reshape(-1)


def test_vocabulary_matches_pytheus_layout():
    assert V4.num_edges == 6 * 4 and len(V4.edges) == V4.num_edges
    assert V4.edges[:3] == [(0, 1, 0, 0), (0, 1, 0, 1), (0, 1, 1, 0)]
    assert len(V6.matchings) == 15


def test_state_recursion_matches_brute_force():
    w = np.random.default_rng(0).uniform(-1, 1, V6.num_edges)
    np.testing.assert_allclose(np.asarray(V6.state(w)), brute_state(V6, w), atol=1e-12)


def test_batched_loss_and_gradient_finite_and_consistent():
    t = instances.target_state(V6, "ghz")
    value, vg = objective.compiled(V6)
    w = np.random.default_rng(1).uniform(-1, 1, (5, V6.num_edges))
    losses, grads = vg(w, t)
    assert np.all(np.isfinite(grads)) and np.allclose(losses, value(w, t))
    single = jax.grad(objective.make_loss(V6, t))(w[2])
    np.testing.assert_allclose(grads[2], single, atol=1e-12)


def test_planted_target_reaches_fidelity_one():
    spec = "planted:k=3:seed=4"
    w = instances.planted_graph(V6, 3, 4)
    t = instances.target_state(V6, spec)
    assert float(objective.fidelity(V6, w, t)) == pytest.approx(1.0, abs=1e-12)
    assert instances.num_kets(t) >= 2


def test_archive_and_test_specs_disjoint():
    arch = instances.archive_specs(V6, 6)
    test = instances.test_specs(V6, 4, archive=arch)
    assert not set(arch) & set(test) and len(test) == 4


def test_shuffle_preserves_colour_pair_multiset():
    w = np.random.default_rng(2).uniform(-1, 1, V6.num_edges)
    s = optimize.shuffle_same_type(V6, w, np.random.default_rng(3))
    a = w.reshape(len(V6.pairs), 2, 2)
    b = s.reshape(len(V6.pairs), 2, 2)
    for c1 in range(2):
        for c2 in range(2):
            assert sorted(a[:, c1, c2]) == sorted(b[:, c1, c2])
    assert not np.allclose(w, s)


@pytest.mark.parametrize("arm", arms.ARMS)
def test_every_arm_respects_budget(arm, tmp_path):
    t = instances.target_state(V6, "planted:k=4:seed=11")
    donors = [{"spec": "x", "n": 6, "d": 2, "fidelity": 1.0,
               "weights": instances.planted_graph(V6, 4, s).tolist()} for s in range(6)]
    cfg = arms.PipelineConfig(budget=1500, pool=6, audition=4, keep=2, steps0=20)
    r = arms.run_arm(arm, V6, t, cfg, seed=0, donors=donors)
    assert r["evaluations"] <= cfg.budget and r["best_fidelity"] > 0.0
    times = [p["time_s"] for p in r["curve"]]
    assert times == sorted(times) and r["curve"][-1]["best_fidelity"] == r["best_fidelity"]


def test_inspection_on_planted_design():
    w = instances.planted_graph(V6, 3, 4)
    out = inspect(V6, w, instances.target_state(V6, "planted:k=3:seed=4"), independent=False)
    assert out["fidelity"] == pytest.approx(1.0) and out["pruned_fidelity"] == pytest.approx(1.0)
    assert out["support_edges"] == int(np.sum(w != 0))


def test_shard_writes_resumable_cells(tmp_path):
    lib = tmp_path / "lib.jsonl"
    with open(lib, "w") as f:
        for s in range(4):
            f.write(json.dumps({"spec": f"planted:k=3:seed={s}", "n": 4, "d": 2, "fidelity": 1.0,
                                "weights": instances.planted_graph(V4, 3, s).tolist()}) + "\n")
    argv = ["--arms", "cold,library", "--test-indices", "0", "--seeds", "0", "--n", "4", "--d", "2",
            "--test-count", "2", "--library", str(lib), "--budget", "400", "--out-root", str(tmp_path / "o")]
    shard.main(argv)
    cell = shard.cell_path(str(tmp_path / "o"), "library", 0, 0)
    first = json.load(open(cell))
    assert first["arm"] == "library" and first["library_size"] == 4 and first["evaluations"] <= 400
    shard.main(argv)  # second call skips existing cells
    assert json.load(open(cell))["wall_s"] == first["wall_s"]
    assert shard.parse_range("0-2,5") == [0, 1, 2, 5]
