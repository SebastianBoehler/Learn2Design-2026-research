"""Narrow tests of GS1-G (lab/gs1/galvani.py, readout_galvani.py): task lines equal the Leonardo plan, readout runs."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab/ct1"))


def load(name):
    spec = importlib.util.spec_from_file_location(f"gs1g_{name}", ROOT / f"lab/gs1/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


C = load("campaign")
G = load("galvani")
RG = load("readout_galvani")


def lines():
    return [" ".join(x for x in (f"{a}-{c}", k, str(t), str(o), "14400", f) if x)
            for c, t, o in G.R4 for a, (k, f) in G.ARMS.items()]


def test_forty_tasks_case_major_with_official_seeds():
    ls = [l.split() for l in lines()]
    assert len(ls) == 40 and len({l[0] for l in ls}) == 40
    seeds = {c: (str(t), str(o)) for c, t, o in C.R4}
    assert all((l[2], l[3]) == seeds["r4-" + l[0].rsplit("-r4-", 1)[1]] for l in ls)
    assert [l[0] for l in ls[:4]] == ["ctl-r4-c1", "global40-r4-c1", "anneal40-r4-c1", "rep2-long-4h-r4-c1"]


def test_non_ctl_lines_equal_leonardo_plan():
    leo = {l for k in ("leo-4h", "leo-ann") for l in C.plan_lines()[k]}
    mine = [l for l in lines() if not l.startswith("ctl-")]
    assert len(mine) == 30 and all(l in leo for l in mine)


def test_readout_pairs_cover_primary_contrasts():
    assert ("global40", "ctl") in RG.PRIMARY and ("anneal40", "global40") in RG.PRIMARY
    assert ("anneal40", "ctl") in RG.PRIMARY and ("rep2-long-4h", "ctl") in RG.PRIMARY
