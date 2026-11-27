"""HX2 final test on the second fresh set (test-cases.json, ten topologies never used for an HX2 decision), Galvani,
30-minute budget scored at 15 and 30 minutes: HX2's incumbent vs steered-r14, long-r12 and ctl (S2fTX + lib-v4).

    .venv/bin/python lab/hx2/final.py freeze | submit | wait | readout
"""
import hashlib, json, sys, time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sites as S  # noqa: E402
import controller as K  # noqa: E402

D1 = S.F2 / "data/hx1-20261126"
FROZEN = {"steered-r14": "1abced0fd777b7ff86a46c32667a229b13541b90cddee94b8f809e1ec408b97f",
          "long-r12": "111f862dca262dbdfe371ce09205dcde1f827906b7becb0fbe47dc5a1ae54e9d"}
CASES = [(c["case"], c["topology_seed"], c["optimizer_seed"])
         for c in json.loads((S.DATA / "test-cases.json").read_text())["cases"]]
SEL, JOBS, LEDGER, BUDGET, MARKS = S.DATA / "final-selection.json", S.DATA / "final-jobs.json", "gpu_final.json", \
    1800, (900, 1800)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def freeze(with_rawbest=False):
    recs = [json.loads(p.read_text()) for p in sorted((S.DATA / "rounds").glob("r[0-9][0-9].json"))]
    inc = K.incumbent(recs)
    sel = {n: dict(candidate=str(D1 / f"cands/heldout/{n}.py"), sha256=h) for n, h in FROZEN.items()}
    for n, v in sel.items():
        assert sha(v["candidate"]) == v["sha256"], n
    dst = S.DATA / "cands/final"
    dst.mkdir(parents=True, exist_ok=True)
    (dst / "hx2-best.py").write_text(Path(inc["candidate"]).read_text())
    sel["hx2-best"] = dict(candidate=str(dst / "hx2-best.py"), sha256=sha(dst / "hx2-best.py"), round=inc["round"])
    ok = [r for r in recs if r.get("runs") and all(v[0] is not None for v in r["runs"].values())]
    raw = min(ok, key=lambda r: (np.mean([v[0] for v in r["runs"].values()]), r["round"]))
    if with_rawbest and raw["round"] != inc["round"]:
        (dst / "hx2-rawbest.py").write_text(Path(raw["candidate"]).read_text())
        sel["hx2-rawbest"] = dict(candidate=str(dst / "hx2-rawbest.py"), sha256=sha(dst / "hx2-rawbest.py"),
                                  round=raw["round"])
    sel["_note"] = dict(incumbent_round=inc["round"], rawbest_round=raw["round"], frozen_utc=time.strftime("%FT%TZ"))
    assert not SEL.exists(), "already frozen"
    SEL.write_text(json.dumps(sel, indent=1))
    print(json.dumps(sel, indent=1))


def submit(poll=120):
    """Throttled to the 12-job Galvani cap (owner, Nov 27); resumable from final-jobs.json."""
    sel = {k: v for k, v in json.loads(SEL.read_text()).items() if not k.startswith("_")}
    rec = json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs={})
    todo = []
    for n, v in sel.items():
        assert sha(v["candidate"]) == v["sha256"], n
        todo += [("hx1", (f"{c}-{n}", t, v["candidate"], BUDGET, None)) for c, t, _ in CASES]
    todo += [("s2ftx", (f"{c}-ctl", t, o, BUDGET, None)) for c, t, o in CASES]
    k = 0
    while True:
        todo = [(m, j) for m, j in todo if j[0] not in rec["jobs"]]
        if not todo:
            return
        free = S.GAL_CAP - S.gal_mine()
        mode = todo[0][0]
        chunk = [j for m, j in todo if m == mode][:max(0, free)]
        if chunk:
            b = f"hx2-final-{mode}-{k:02d}"
            k += 1
            for j, jid in zip(chunk, S.gal_submit(b, chunk, minutes=60 if mode == "s2ftx" else 45, mode=mode)):
                rec["jobs"][j[0]] = dict(id=jid, batch=b)
            JOBS.write_text(json.dumps(rec, indent=1))
            print(f"{time.strftime('%H:%M')} final submitted {len(rec['jobs'])}", flush=True)
        time.sleep(poll)


def wait(poll=600):
    rec = json.loads(JOBS.read_text())
    while True:
        led = json.loads((S.DATA / LEDGER).read_text()) if (S.DATA / LEDGER).exists() else {}
        ids = [v["id"] for v in rec["jobs"].values() if v["id"] not in led]
        if not ids:
            return
        for jid, (st, sec) in S.gal_states(ids).items():
            if st not in S.G.TERMINAL_WAIT:
                S.book(LEDGER, jid, sec / 3600, "galvani A100 (1 GPU)")
        print(f"{time.strftime('%H:%M')} final: {len(rec['jobs']) - len(ids)}/{len(rec['jobs'])} terminal, "
              f"{S.spent():.2f} A100-h booked", flush=True)
        time.sleep(poll)


def at(curve, s):
    v = [b for t, b in curve if t <= s and b is not None]
    return min(v) if v else None


def boot(d, n=4000):
    d = np.asarray(d, float)
    bs = d[np.random.default_rng(20261128).integers(0, len(d), (n, len(d)))].mean(1)
    return d.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def readout():
    rec = json.loads(JOBS.read_text())
    curves = {}
    for b in sorted({v["batch"] for v in rec["jobs"].values()}):
        dst = S.G.pull(b)
        for name, v in rec["jobs"].items():
            if v["batch"] != b:
                continue
            p = dst / name / "result.json"
            if p.exists():
                curves[name] = [tuple(x[:2]) for x in json.loads(p.read_text())["curve"]]
            else:
                curves[name] = [(t, b_) for t, b_, *_ in S.G.read_result(dst, name).get("trace", [])]
    names = sorted({k.split("-", 2)[2] for k in curves})
    lines = []
    for m in MARKS:
        lines.append(f"-- at {m // 60} min (best feasible merit; '.' = none yet)")
        for n in names:
            v = [at(curves.get(f"{c}-{n}", []), m) for c, _, _ in CASES]
            ok = [x for x in v if x is not None]
            lines.append(f"   {n:12s} mean {np.mean(ok):+.3f} over {len(ok)}/{len(v)}  " if ok else f"   {n:12s} none  ")
            lines[-1] += " ".join("." if x is None else f"{x:+.3f}" for x in v)
        for n in [x for x in names if x.startswith("hx2")]:
            for o in [x for x in names if x != n]:
                d = [at(curves[f"{c}-{n}"], m) - at(curves[f"{c}-{o}"], m) for c, _, _ in CASES
                     if at(curves.get(f"{c}-{n}", []), m) is not None and at(curves.get(f"{c}-{o}", []), m) is not None]
                if len(d) >= 3:
                    mu, lo, hi = boot(d)
                    lines.append(f"   {n} - {o}: n {len(d)} mean {mu:+.3f} (CI {lo:+.3f} to {hi:+.3f}), "
                                 f"deeper on {sum(x < 0 for x in d)}/{len(d)}")
    txt = "\n".join(lines)
    (S.DATA / "readout-final.txt").write_text(txt + "\n")
    print(txt)


if __name__ == "__main__":
    a = sys.argv[1:]
    {"freeze": lambda: freeze("--rawbest" in a), "submit": submit, "wait": wait, "readout": readout}[a[0]]()
