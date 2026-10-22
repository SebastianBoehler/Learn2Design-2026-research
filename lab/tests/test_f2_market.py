"""F2 synthetic-market transfer testbed: fidelity checks and a CPU smoke of every arm (small family)."""
import json
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "transfer", "f2_market"))
jax = pytest.importorskip("jax")
import jax.numpy as jnp  # noqa: E402

import arms  # noqa: E402
import market as mk  # noqa: E402
import reference as rf  # noqa: E402
import runner  # noqa: E402

SMALL = dict(mk.FAMILY, n_train=2, horizons=[256], n_test=8, n_pop=8, t_eval=512)


def small_setup(seed=1000):
    inst = mk.draw_instance(seed, SMALL)
    data = rf.datasets(inst)
    return inst, data, rf.objectives(inst, data)


def test_simulation_and_objective_are_deterministic_given_seed():
    inst, data, obj = small_setup()
    again = mk.simulate(inst, 2, 256, rf.TRAIN_SEED)
    for k in ("z", "ret", "vol"):
        np.testing.assert_array_equal(data["train"][k], again[k])
    other = mk.simulate(inst, 2, 256, rf.TRAIN_SEED + 10)
    assert not np.array_equal(data["train"]["ret"], other["ret"])
    Z = jnp.asarray(mk.random_init(np.random.default_rng(0), 4))
    np.testing.assert_array_equal(np.asarray(obj["train"](Z)), np.asarray(obj["train"](Z)))
    assert mk.draw_instance(1000, SMALL) == inst


def test_gradients_are_finite_at_random_and_planted_starts():
    inst, _, obj = small_setup()
    Z = np.concatenate([mk.random_init(np.random.default_rng(1), 32), mk.planted(inst)[None]])
    g = jax.grad(lambda X: obj["train"](X).sum())(jnp.asarray(Z))
    assert bool(jnp.isfinite(g).all())
    assert float(jnp.abs(g).max()) > 0


def test_planted_strategy_beats_flat_and_misaligned_delays_on_test_paths():
    inst, _, obj = small_setup()
    p = mk.planted(inst)
    flat = np.zeros_like(p)
    shifted = p.copy()
    act = np.asarray(inst["active"]).ravel()
    centre = np.where(act, np.asarray(inst["delay"]).ravel() + 12.0, 23.5)
    shifted[mk.NSLOT:2 * mk.NSLOT] = mk._logit(np.clip(centre, 0.5, mk.L - 1.5) / (mk.L - 1))
    loss = np.asarray(obj["test"](jnp.asarray(np.stack([p, flat, shifted]))))
    assert loss[0] < loss[1] - 0.01        # planted earns positive utility out of sample
    assert loss[0] < loss[2] - 0.01        # wrong delays lose the edge: no look-ahead shortcut


def test_null_market_has_no_out_of_sample_edge():
    fam = dict(SMALL, ic=[0.0, 0.0])
    inst = mk.draw_instance(1000, fam)
    data = rf.datasets(inst)
    obj = rf.objectives(inst, data)
    Z = rf.adam_refine(obj["train"], mk.random_init(np.random.default_rng(2), 8), 150, lr0=0.05)
    train, test = np.asarray(obj["train"](Z)), np.asarray(obj["test"](Z))
    assert test.min() > -0.01                       # no edge out of sample
    assert (train < test).mean() >= 0.75            # in-sample fits look better: overfitting is visible


def test_shuffled_donors_keep_per_property_multisets():
    Z = np.random.default_rng(3).standard_normal((5, mk.D)).astype(np.float32)
    S = arms.shuffle_donors(Z, 7)
    assert not np.array_equal(S, Z)
    for g in arms.GROUPS:
        np.testing.assert_array_equal(np.sort(S[:, g], 1), np.sort(Z[:, g], 1))


@pytest.fixture(scope="module")
def tiny_archive(tmp_path_factory):
    d = tmp_path_factory.mktemp("f2")
    path = d / "archive.jsonl"
    with open(path, "w") as fh:
        for s in (0, 1, 2, 3):
            r = runner.run(s, "cold", 0, 400, chains=4, refs=str(d / "refs"), ckpt=200, family=SMALL, ref_steps=50)
            fh.write(json.dumps(dict(instance_seed=s, best=r["best"], best_train=r["best_train"])) + "\n")
    return d, path


@pytest.mark.parametrize("arm", arms.ARMS)
def test_every_arm_spends_the_budget_and_reports_in_and_out_of_sample(arm, tiny_archive):
    d, path = tiny_archive
    r = runner.run(1000, arm, 1, 1200, chains=4, archive=str(path), refs=str(d / "refs"), n_cand=4,
                   ckpt=200, family=SMALL, ref_steps=50)
    assert r["evals"] <= 1200 and r["evals"] > 1200 - 4
    assert np.isfinite(r["best_train"]) and np.isfinite(r["best_test_skill"])
    assert r["curve"] and r["curve"][-1]["evals"] <= r["evals"]
    assert r["arm"] == arm and r["instance"] == 1000 and r["seed"] == 1
    if arm in ("donor", "shuffled"):
        assert r["n_cand"] == 4 and 1000 not in r["donors"]


@pytest.mark.parametrize("arm", ("cold", "donor"))
def test_depth_stages_keep_the_budget_and_match_the_plain_run_until_the_commit(arm, tiny_archive):
    d, path = tiny_archive
    kw = dict(chains=4, archive=str(path), refs=str(d / "refs"), n_cand=4, ckpt=100, family=SMALL, ref_steps=50)
    plain = runner.run(1000, arm, 1, 2000, **kw)
    deep = runner.run(1000, arm, 1, 2000, depth=True, **kw)
    m = deep["depth"]
    assert 2000 - 4 < deep["evals"] <= 2000
    assert 0.33 * 2000 - 4 <= m["commit_evals"] <= 0.33 * 2000
    assert 0.75 * 2000 - 2 <= m["solo_evals"] <= 0.75 * 2000
    assert np.isfinite(m["leader_best"]) and np.isfinite(m["copy_best"])
    # identical random stream: the two runs agree on every checkpoint before the commit
    pre = lambda r: [c["best_train"] for c in r["curve"] if c["evals"] < m["commit_evals"]]
    assert pre(plain) and pre(plain) == pre(deep)
