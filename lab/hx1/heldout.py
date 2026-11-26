"""HX1 held-out stage on the ten official Round 4 topologies (30-minute budget, Leonardo normal QOS).

    .venv/bin/python lab/hx1/heldout.py select [K]   # freeze the selected candidates (protocol order), K = 2 or 3
    .venv/bin/python lab/hx1/heldout.py submit       # 4 evaluations per node
    .venv/bin/python lab/hx1/heldout.py readout      # pull, compare with H2H ctl, HV1, leaders
"""
import csv, hashlib, json, random, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cluster as C  # noqa: E402
from orchestrate import ARMS, load  # noqa: E402

R4 = [(f"r4-c{i}", int(l.split()[1])) for i, l in enumerate((C.F2 / "r4cases.txt").read_text().splitlines(), 1)]
SEL = C.DATA / "heldout-selection.json"
BUDGET, MARKS = 1800, ("900", "1800")
LEADERS = ("seament", "asuka", "wzyfromhust")


def select(k=2):
    recs = [r for a in ARMS for r in load(a) if r["score"] is not None]
    pick = []
    for a in ARMS:
        ok = [r for r in recs if r["arm"] == a]
        pick.append(min(ok, key=lambda r: (r["score"], r["round"])))
    if k > 2:
        fams = {}
        for r in recs:
            f = r["label"]["code"]
            if f not in {p["label"]["code"] for p in pick} and (f not in fams or (r["score"], r["round"]) <
                                                                (fams[f]["score"], fams[f]["round"])):
                fams[f] = r
        if fams:
            pick.append(min(fams.values(), key=lambda r: (r["score"], r["round"])))
    out = [dict(name=f"{r['arm']}-r{r['round']:02d}", arm=r["arm"], round=r["round"], family=r["label"]["code"],
                dev_score=r["score"], candidate=r["candidate"],
                sha256=hashlib.sha256(Path(r["candidate"]).read_bytes()).hexdigest()) for r in pick]
    SEL.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def submit():
    sel = json.loads(SEL.read_text())
    jobs = []
    for s in sel:
        assert hashlib.sha256(Path(s["candidate"]).read_bytes()).hexdigest() == s["sha256"]
        dst = C.DATA / "cands" / "heldout" / f"{s['name']}.py"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(Path(s["candidate"]).read_text())
        jobs += [(f"{c}-{s['name']}", seed, str(dst), BUDGET) for c, seed in R4]
    random.Random(20261126).shuffle(jobs)  # spread candidates over nodes
    ids = []
    for i in range(0, len(jobs), 4):
        ids.append(C.submit(f"heldout-g{i // 4}", jobs[i:i + 4], debug=False, minutes=45))
    (C.DATA / "heldout-jobs.json").write_text(json.dumps(dict(jobs=ids, groups=len(ids)), indent=1))
    print(ids)


def at(curve, s):
    v = [b for t, b in curve if t <= s and b is not None]
    return min(v) if v else None


def controls():
    """Per R4 case: {name: {mark: best}} for H2H ctl, HV1 arms (when present) and the leaders."""
    out = {c: {} for c, _ in R4}
    for c, _ in R4:
        p = C.F2 / f"data/h2h-20261105/raw/ctl-{c}/result.json"
        if p.exists():
            cur = json.loads(p.read_text())["curve"]
            out[c]["h2h-ctl"] = {m: at(cur, int(m)) for m in MARKS}
        for arm in ("resonly", "lib"):
            for p in C.F2.glob(f"data/hv1-*/raw/{c}-{arm}.json"):
                out[c][f"hv1-{arm}"] = json.loads(p.read_text())["best_at"]
    with open(C.F2 / "data/official-round4/checkpoints.csv") as fh:
        for row in csv.DictReader(fh):
            if row["participant_id"] in LEADERS and row["elapsed_minutes"] in ("15", "30"):
                c = f"r4-c{row['run_number']}"
                m = "900" if row["elapsed_minutes"] == "15" else "1800"
                out[c].setdefault(row["participant_id"], {})[m] = float(row["best_feasible_loss"])
    return out


def boot(d, n=4000):
    d = np.asarray(d, float)
    rng = np.random.default_rng(20261126)
    bs = d[rng.integers(0, len(d), (n, len(d)))].mean(1)
    return d.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def readout():
    sel = json.loads(SEL.read_text())
    ref = controls()
    rows = {}
    for i in range(len(json.loads((C.DATA / "heldout-jobs.json").read_text())["jobs"])):
        dst = C.pull(f"heldout-g{i}")
        for f in dst.glob("*.err"):
            name = f.stem
            rows[name] = C.read_result(dst, name)
    lines = []
    for s in sel:
        for m in MARKS:
            vals = {c: (rows.get(f"{c}-{s['name']}") or {}).get("best_at", {}).get(m) for c, _ in R4}
            lines.append(f"{s['name']} [{s['family']}] at {int(m) // 60} min: " +
                         " ".join(f"{c}:{v:+.3f}" if v is not None else f"{c}:none" for c, v in vals.items()))
            for other in ("h2h-ctl", "hv1-lib", "hv1-resonly", *LEADERS):
                pairs = [(vals[c], ref[c].get(other, {}).get(m)) for c, _ in R4]
                d = [a - b for a, b in pairs if a is not None and b is not None]
                if len(d) >= 3:
                    mu, lo, hi = boot(d)
                    lines.append(f"   - {other}: n {len(d)} mean {mu:+.3f} (CI {lo:+.3f} to {hi:+.3f}), "
                                 f"deeper on {sum(x < 0 for x in d)}/{len(d)}")
    txt = "\n".join(lines)
    (C.DATA / "readout-heldout.txt").write_text(txt + "\n")
    print(txt)


def auto(orchestrator_pid=None):
    """Wait for the development rounds to end, then select (2 candidates; a third if GPU budget allows), submit,
    wait for every held-out job and read out. Stops before the 40 A100-h cap."""
    import os, time
    from orchestrate import GPU_CAP, book_gpu, gpu_spent
    while _alive(orchestrator_pid):
        time.sleep(120)
    log = (C.DATA / "orchestrator.log").read_text()
    if min(len(load(a)) for a in ARMS) < 20 and "stop:" not in log:
        print("orchestrator ended early without a budget stop; held-out stage not started", flush=True)
        return
    per_node = 4 * 36 / 60  # expected A100-h per held-out node (30 min budget + setup, compile, write-out)
    k = 3 if gpu_spent() + 8 * per_node <= GPU_CAP else 2
    if gpu_spent() + 5 * per_node > GPU_CAP:
        print(f"stop: GPU {gpu_spent():.1f} h leaves no room for the held-out stage", flush=True)
        return
    select(k)
    submit()
    for jid in json.loads((C.DATA / "heldout-jobs.json").read_text())["jobs"]:
        st, el = C.wait(jid, poll=300)
        book_gpu(jid, el)
        C.note(f"hx1 heldout: {jid} {st} {el}")
    readout()
    print(f"GPU total {gpu_spent():.2f} A100-h", flush=True)


def _alive(pid):
    import os
    if not pid:
        return False
    try:
        os.kill(int(pid), 0)
        return True
    except OSError:
        return False


if __name__ == "__main__":
    {"auto": lambda: auto(sys.argv[2] if len(sys.argv) > 2 else None),
     "select": lambda: select(int(sys.argv[2]) if len(sys.argv) > 2 else 2), "submit": submit,
     "readout": readout}[sys.argv[1]]()
