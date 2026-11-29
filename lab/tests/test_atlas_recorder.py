"""lab/atlas/recorder.py, wrap.py and lab/agentkit/recording.py: the recorder is read-only on the run's state, dumps
what the Objective holds, the wrapper embeds the method byte-identically, and scores never pair mixed settings."""
import hashlib
import json
import types

import numpy as np
import pytest

from lab.atlas import recorder as R
from lab.atlas import wrap as W


class Obj:
    def __init__(self):
        rng = np.random.default_rng(0)
        self.time_steps_history = [1.0, 2.0, 3.0]
        self.params_history = [rng.normal(size=(4, 5)), rng.normal(size=(2, 5)), rng.normal(size=5)]
        self.loss_history = [np.array([0.3, 0.1, 0.2, 0.5]), np.array([0.05, 0.4]), np.array(-0.2)]
        self.is_feasible_history = [np.array([1, 1, 0, 1], bool), np.array([1, 1], bool), np.array(True)]
        self.time_elapsed = 3.0

    def _map_unbounded_to_bounded(self, z):
        return np.tanh(np.asarray(z))


def test_snapshot_hook_is_read_only():
    R.STATE.update(snaps=[], hook_s=0.0, dispatches=0)
    out_state = tuple(np.arange(6.0) + i for i in range(6))

    def orig(self, state, before, live):
        self.rng_draws = self.rng.random()  # the wrapped method may use its own rng; the hook must not
        return out_state
    hook = R.snapshot_hook(orig, every=2, clock=lambda s: 7.0)
    a = types.SimpleNamespace(rng=np.random.default_rng(1))
    b = types.SimpleNamespace(rng=np.random.default_rng(1))
    live = np.ones(6, bool)
    for _ in range(4):
        got = hook(a, None, None, live)
        assert got is out_state  # same object back, untouched
        orig(b, None, None, live)
    assert a.rng.random() == b.rng.random()
    assert len(R.STATE["snaps"]) == 2 and R.STATE["dispatches"] == 4
    assert all(np.array_equal(x, np.arange(6.0) + i) for i, x in enumerate(out_state))


def test_dump_writes_every_logged_row(tmp_path):
    R.STATE.update(snaps=[], hook_s=0.0, dispatches=0)
    R.STATE.pop("last", None)
    m = R.dump(Obj(), tmp_path / "x.rec", k=3)
    assert m["evals"] == 7 and m["snapshots"] == 0
    e = np.load(tmp_path / "x.rec/evals.npz")
    assert e["loss"].tolist() == pytest.approx([0.3, 0.1, 0.2, 0.5, 0.05, 0.4, -0.2])
    assert e["call"].tolist() == [0, 0, 0, 0, 1, 1, 2] and e["feasible"].sum() == 6
    assert len(set(e["digest"].tolist())) == 7
    r = np.load(tmp_path / "x.rec/reservoir.npz")
    assert len(r["idx"]) == 3 and r["x"].shape == (3, 5)
    assert r["best_loss"].tolist() == pytest.approx([0.3, 0.1, 0.05, -0.2])  # record-breaking feasible rows
    assert json.loads((tmp_path / "x.rec/meta.json").read_text())["bytes"]


def test_digest_and_reservoir_are_deterministic():
    a = np.random.default_rng(0).normal(size=(10, 4))
    assert R.digest(a).tolist() == R.digest(a.copy()).tolist()
    assert R.reservoir_indices(100, 10, 3).tolist() == R.reservoir_indices(100, 10, 3).tolist()
    assert R.reservoir_indices(5, 10).tolist() == [0, 1, 2, 3, 4]


def test_wrapper_embeds_method_bytes(tmp_path):
    m = tmp_path / "steered.py"
    m.write_text("def search(ctx):\n    return None\n")
    w = W.wrapper_for(m, "search", tmp_path / "w")
    text = w.read_text()
    compile(text, str(w), "exec")
    assert hashlib.sha256(m.read_bytes()).hexdigest() in text
    ns = {}
    exec(text.split("\n\ndef main")[0], ns)
    assert ns["METHOD"] == m.read_bytes() and ns["KIND"] == "search"
    assert W.wrapper_for(m, "search", tmp_path / "w") == w  # content-addressed, stable


def test_recording_setting_and_missing_base():
    from lab.agentkit import recording as REC
    assert REC.setting([dict(record=True), dict(record=True)]) is True
    assert REC.setting([dict()]) is False
    with pytest.raises(SystemExit):
        REC.setting([dict(record=True), dict()])
    rows = [("c1-s1", "c1", 1, 1), ("c2-s1", "c2", 2, 1)]
    bs = {"b1": [dict(batch="b1", key="c1-s1", idea="i000", stage="screen", budget=1200, record=True,
                      cluster="galvani")],
          "b2": [dict(batch="b2", key="c2-s1", idea="i000", stage="screen", budget=1200, cluster="galvani")]}
    assert [r[0] for r in REC.missing_base(bs, rows, "screen", 1200, "galvani")] == ["c2-s1"]
    assert len(REC.missing_base(bs, rows, "screen", 1200, "leonardo")) == 2


def test_score_refuses_mixed_pairs(monkeypatch):
    from lab.agentkit import score as S
    rows = [dict(batch="b9", key="c1-s1", idea="i001", stage="screen", budget=1200, job="1", record=True,
                 cluster="galvani")]
    base = [dict(batch="b1", key="c1-s1", idea="i000", stage="screen", budget=1200, job="2", cluster="galvani")]
    monkeypatch.setattr(S.RU, "batches", lambda: {"b9": rows, "b1": base})
    monkeypatch.setattr(S.BK, "withdrawn", lambda: set())
    monkeypatch.setattr(S.BK, "of", lambda r: r.get("cluster", "galvani"))
    monkeypatch.setattr(S.CV, "batch_values", lambda rs: {r["key"]: -0.5 for r in rs})
    monkeypatch.setattr(S, "NZ", dict(S.NZ, stage="none"))
    with pytest.raises(SystemExit, match="mixed pairs"):
        S.score("b9")
    base[0]["record"] = True
    monkeypatch.setattr(S, "noise", lambda *a, **k: dict(sigma=0.08))
    r = S.score("b9")
    assert r["record"] is True and r["n_topologies"] == 1
