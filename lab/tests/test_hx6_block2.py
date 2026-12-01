"""HX6 block-2 amendment (Dec 1): per-block primary horizon, gate, compaction window and probe exclusions; block 1
keeps its pre-registered values."""
from lab.hx6 import briefs as BR
from lab.hx6 import metrics as M
from lab.hx6 import probes as PR
from lab.hx6 import study as S


def test_block_settings_leave_block1_unchanged():
    for a in ("A1", "B1", "C1"):
        assert S.primary_at(a) == 300 and S.setting(a, "compaction_window_tokens") == 400000
        assert not S.setting(a, "gate", False) and S.setting(a, "probe_exclude", []) == []
    for a in ("A2", "B2", "C2"):
        assert S.primary_at(a) == 1200 and S.setting(a, "gate") and S.setting(a, "probe_exclude") == ["L7"]
        assert S.setting(a, "compaction_window_tokens") < 400000


def test_block2_brief_probe_and_nomination():
    assert "read at **300 s**" in BR.brief("A1") and "at **1,200 s**" in BR.brief("A2")
    assert "300-s filter" in BR.brief("B2") and "--at 300" not in BR.brief("B2")
    assert "not the deepest at 300 s" in BR.round_message("C2", S.CFG["rounds"])
    assert "not the deepest at 300 s" not in BR.round_message("C1", S.CFG["rounds"])
    assert "at 1,200 s over a complete" in PR.message("B2", 1) and "at 300 s over a complete" in PR.message("B1", 1)
    ans = {x["id"]: x["key"] for x in PR.LESSONS}
    ans["L7"] = "z"
    t = dict(H1=0, H2=None, H3=None, H4=[], H5=[], H6=0)
    assert PR.score(ans, t, exclude=["L7"])["lesson_frac"] == 1 and PR.score(ans, t)["lesson_frac"] < 1


def test_gate_of_a_scored_screen():
    level = dict(d=-0.01, verdict="within noise", horizon_s=1200)
    early = dict(d=-0.12, verdict="deeper than BASE beyond noise", horizon_s=300)
    rec = {"1200": level, "300": early,
           "basins_1200": dict(split=dict(valley=-0.06, ci=dict(valley=[-0.09, -0.03])),
                               null=dict(split=dict(valley=0.0, ci=dict(valley=[-0.02, 0.02]))))}
    g = M.gate_of(rec, 1200)
    assert g["gate"] == "pass" and g["label"] == "early-polish-only"
    assert M.gate_of({"1200": level, "300": early}, 1200)["gate"] == "pending"
