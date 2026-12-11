"""Shared fixtures for the agent toolkit tests: an isolated data directory and a fake Galvani backend."""
import json
from pathlib import Path

import pytest

from lab.agentkit import cluster as C
from lab.agentkit import paths as P


@pytest.fixture
def labdata(tmp_path, monkeypatch):
    d = tmp_path / "lab"
    real = P.DATA
    for name in dir(P):  # every path under the real data dir, so no test writes tracked files
        v = getattr(P, name)
        if isinstance(v, Path) and (v == real or real in v.parents):
            monkeypatch.setattr(P, name, d / v.relative_to(real))
    from lab.agentkit import recording as REC  # recorder default off here; test_atlas_recorder covers it on
    monkeypatch.setitem(REC.CFG, "default", False)
    # The tests pin the cap values they were written against; the live project config may raise them.
    monkeypatch.setattr(P, "GALVANI_CAP", 36)
    monkeypatch.setattr(P, "LAB_MAX", 34)
    for cluster, (lab_max, user_cap) in {"ferranti": (30, 36), "leonardo": (170, 175)}.items():
        if cluster in P.CLUSTERS:
            monkeypatch.setitem(P.CLUSTERS[cluster], "lab_max_inflight", lab_max)
            monkeypatch.setitem(P.CLUSTERS[cluster], "user_job_cap", user_cap)
    return d


class FakeGalvani:
    """Records calls; never touches a network."""

    def __init__(self, running=0, sha=None):
        self.running, self.sha, self.jobs, self.staged, self.next = running, sha, {}, [], 5000000

    def ours(self):
        return self.running, 0, []

    def identity(self, write=True):
        return dict(differences=[], source_id="test", same_as_hx5=True)

    def stage_method(self, rel, src):
        self.staged.append(rel)
        self.sha = self.sha or __import__("hashlib").sha256(open(src, "rb").read()).hexdigest()

    def submit(self, task, name, kind, rel, topo, oseed, budget, batch, wall, flags=""):
        self.next += 1
        self.jobs[str(self.next)] = dict(task=task, name=name, kind=kind, budget=budget, batch=batch)
        return str(self.next), self.sha

    def states(self, jids):
        return {j: ("COMPLETED", "00:30:00", "cn1") for j in jids if j in self.jobs}

    def pull(self, batch, dst):
        dst.mkdir(parents=True, exist_ok=True)


@pytest.fixture
def galvani(monkeypatch):
    g = FakeGalvani()
    for f in ("ours", "identity", "stage_method", "submit", "states", "pull"):
        monkeypatch.setattr(C, f, getattr(g, f))
    return g


def write_result(d, name, curve, budget=1200, status="success", x=None, seed=1):
    (d / name).mkdir(parents=True, exist_ok=True)
    r = dict(status=status, curve=curve, budget=budget, topology_seed=seed, best=min(b for _, b in curve),
             best_bounded=x or [0.5, 0.5])
    (d / name / "result.json").write_text(json.dumps(r))
