"""HX3 selection, final test and readouts (docs/research/2026-11-28-hx3-protocol.md).

    .venv/bin/python lab/hx3/selection.py table               # per-round table (dev score, 5-min score, family)
    .venv/bin/python lab/hx3/selection.py gate                # re-run waves until every variant has 2 passes or 4 re-runs
    .venv/bin/python lab/hx3/selection.py holdout-submit      # fresh set 3, 1800 s, no cache, + rep2-long + ctl
    .venv/bin/python lab/hx3/selection.py holdout-wait | readout
"""
import json, os, sys
from pathlib import Path

import numpy as np

os.environ.setdefault("HX1_DATA", "hx3-20261128")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import orchestrate as O  # noqa: E402
K = O.K

TAU, RERUN_SEED, MAX_RERUNS, PICKS = 0.12756384827967343, 2028, 4, 2
FRESH = K.DATA / "fresh3-cases.json"
FINAL_BUDGET, MARKS = 1800, (900, 1800)


def records():
    return {v: O.load(v) for v in O.VARIANTS}


def table():
    recs, rows = records(), []
    ctl = json.loads((K.DATA / "controls.json").read_text()) if (K.DATA / "controls.json").exists() else {}
    for k, c in ctl.items():
        rows.append(f"r00 control {k}: 600 s {c['score']}, 300 s {c['score5']}")
    for v, rs in recs.items():
        best, sc = None, []
        for r in rs:
            s = r["score"]
            if s is not None:
                sc.append(s)
                best = s if best is None or s < best else best
            rows.append(f"r{r['round']:02d} {v} {r['mode']:8s} {r['label']['code']:7s} "
                        + ("none   " if s is None else f"{s:+.4f}") + " 300s "
                        + ("none   " if r.get("score5") is None else f"{r['score5']:+.4f}")
                        + (f" best {best:+.4f}" if best is not None else "") + f"  {r['title'][:70]}")
        if sc:
            rows.append(f"== {v}: {len(sc)}/{len(rs)} scored, best {min(sc):+.4f}, median {np.median(sc):+.4f}, "
                        f"IQR {np.percentile(sc, 25):+.4f} to {np.percentile(sc, 75):+.4f}")
    txt = "\n".join(rows)
    (K.DATA / "readout-rounds.txt").write_text(txt + "\n")
    print(txt)


def extension_due():
    """Pre-registered: any variant's best improved by more than 0.034 from round 5 to round 10."""
    out = {}
    for v, rs in records().items():
        b = lambda n: min([r["score"] for r in rs if r["round"] <= n and r["score"] is not None], default=None)  # noqa
        b5, b10 = b(5), b(10)
        out[v] = (b5, b10, b5 is not None and b10 is not None and b5 - b10 > 0.034 or (b5 is None and b10 is not None))
    print(out, "extend:", any(x[2] for x in out.values()))
    return any(x[2] for x in out.values())


def gate_state():
    p = K.DATA / "gate.json"
    return json.loads(p.read_text()) if p.exists() else {v: [] for v in O.VARIANTS}


def ranked(v):
    rs = [r for r in O.load(v) if r["score"] is not None and not r.get("duplicate_of")]
    return sorted(rs, key=lambda r: (r["score"], r["round"]))


def gate():
    st = gate_state()
    wave = 1 + max([e["wave"] for es in st.values() for e in es], default=0)
    while True:
        todo = []
        for v in O.VARIANTS:
            done = {e["round"] for e in st[v]}
            if sum(e["passed"] for e in st[v]) >= PICKS or len(st[v]) >= MAX_RERUNS:
                continue
            need = PICKS - sum(e["passed"] for e in st[v]) if wave > 1 else PICKS
            todo += [(v, r) for r in [r for r in ranked(v) if r["round"] not in done][:min(need, MAX_RERUNS - len(st[v]))]]
        if not todo:
            break
        for i in range(0, len(todo), 2):  # two candidates (16 runs) per 4-node job
            part, batch = todo[i:i + 2], f"gate-w{wave}-{i // 2}"
            files = {f"{v}-r{r['round']:02d}.py": r["candidate"] for v, r in part}
            d = K.stage_cands(batch, files)
            lines = [K.ev_line(f"{c}-{f[:-3]}", f"{d}/{f}", s, O.DEV_BUDGET, opt_seed=RERUN_SEED)
                     for f in files for c, s in K.DEV]
            jid, _, dst = K.run(batch, lines, O.nodes_for(lines), tag="hx3 gate")
            for v, r in part:
                pc = {c: K.read_result(dst, f"{c}-{v}-r{r['round']:02d}") for c, _ in K.DEV}
                rerun = O.score(pc)
                ok = rerun is not None and rerun - r["score"] <= TAU
                st[v].append(dict(round=r["round"], wave=wave, job=jid, first=r["score"], rerun=rerun,
                                  confirmed=None if rerun is None else (r["score"] + rerun) / 2, passed=bool(ok),
                                  per_case={c: (x.get("best_at") or {}).get(O.MARK) for c, x in pc.items()},
                                  candidate=r["candidate"], code_sha256=r["code_sha256"]))
                (K.DATA / "gate.json").write_text(json.dumps(st, indent=1))
                print(f"gate {v} r{r['round']:02d}: first {r['score']:+.4f} rerun {rerun} pass {ok}", flush=True)
        wave += 1
    picks = {}
    for v in O.VARIANTS:
        ok = sorted([e for e in st[v] if e["passed"]], key=lambda e: (e["confirmed"], e["round"]))
        picks[v] = [dict(rank=i + 1, **e) for i, e in enumerate(ok[:PICKS])]
    (K.DATA / "selection.json").write_text(json.dumps(picks, indent=1))
    print(json.dumps({v: [(p["round"], round(p["confirmed"], 4)) for p in ps] for v, ps in picks.items()}, indent=1))


def holdout_methods():
    picks = json.loads((K.DATA / "selection.json").read_text())
    meths, seen = {}, {}
    for v, ps in picks.items():
        for p in ps:
            name = f"{v}-top{p['rank']}"
            if p["code_sha256"] in seen:  # identical code runs once; alias recorded
                meths[name] = dict(alias=seen[p["code_sha256"]])
                continue
            seen[p["code_sha256"]] = name
            meths[name] = dict(path=p["candidate"], round=p["round"], sha256=p["code_sha256"])
    meths["rep2-long"] = dict(path=str(O.briefs.CODE_BASES["rep2-long"][0]), sha256=O.briefs.CODE_BASES["rep2-long"][1])
    return meths


def holdout_submit():
    K.sync()
    cases = json.loads(FRESH.read_text())["cases"]
    meths = holdout_methods()
    run = {n: m for n, m in meths.items() if "path" in m}
    d = K.stage_cands("final", {f"{n}.py": m["path"] for n, m in run.items()})
    lines = [K.ev_line(f"{c['case']}-{n}", f"{d}/{n}.py", c["topology_seed"], FINAL_BUDGET, cache=False)
             for n in run for c in cases]
    lines += [K.ctl_line(f"{c['case']}-ctl", c["topology_seed"], c["optimizer_seed"], FINAL_BUDGET) for c in cases]
    jobs = []
    for i in range(0, len(lines), 16):
        part, batch = lines[i:i + 16], f"final-{i // 16}"
        jobs.append(dict(batch=batch, job=K.submit(batch, part, O.nodes_for(part), debug=False, minutes=50,
                                                   tag="hx3 final"), nodes=O.nodes_for(part)))
    (K.DATA / "final-jobs.json").write_text(json.dumps(dict(methods=meths, jobs=jobs), indent=1))
    print(jobs)


def holdout_wait():
    rec = json.loads((K.DATA / "final-jobs.json").read_text())
    led = json.loads((K.DATA / "gpu_ledger.json").read_text()) if (K.DATA / "gpu_ledger.json").exists() else {}
    for j in rec["jobs"]:
        if j["job"] in led:
            continue
        st, el = K.C.wait(j["job"], poll=300)
        _, _, gh = K.book(j["job"], 4 * j["nodes"])
        K.C.note(f"hx3 final {j['batch']}: {j['job']} {st} {el} ({gh:.2f} A100-h)")
        K.pull(j["batch"])


def at(curve, s):
    v = [b for t, b in curve if t <= s and b is not None]
    return min(v) if v else None


def boot(d, n=4000):
    d = np.asarray(d, float)
    bs = d[np.random.default_rng(20261128).integers(0, len(d), (n, len(d)))].mean(1)
    return d.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def curves():
    rec = json.loads((K.DATA / "final-jobs.json").read_text())
    cases = [c["case"] for c in json.loads(FRESH.read_text())["cases"]]
    out = {c: {} for c in cases}
    for j in rec["jobs"]:
        dst = K.DATA / "raw" / j["batch"]
        for c in cases:
            for f in dst.glob(f"{c}-*.err"):
                name = f.stem[len(c) + 1:]
                if name == "ctl":
                    p = dst / f"{c}-ctl" / "result.json"
                    out[c]["ctl"] = [tuple(x) for x in json.loads(p.read_text())["curve"]] if p.exists() else []
                else:
                    r = K.read_result(dst, f.stem)
                    out[c][name] = [(t, b) for t, b, *_ in r.get("trace", [])]
    for n, m in rec["methods"].items():
        if "alias" in m:
            for c in cases:
                out[c][n] = out[c].get(m["alias"], [])
    return cases, out


def readout():
    cases, cur = curves()
    names = sorted({n for c in cases for n in cur[c]})
    pairs = [(f"{v}-top1", "ctl") for v in O.VARIANTS] + [(f"{v}-top1", "V4-top1") for v in ("V1", "V2", "V3")]
    pairs += [(f"{v}-top2", "ctl") for v in O.VARIANTS] + [(f"{v}-top1", "rep2-long") for v in O.VARIANTS]
    lines = []
    for m in MARKS:
        lines.append(f"-- at {m // 60} min (official clock, fresh set 3, Leonardo)")
        for n in names:
            v = [at(cur[c].get(n, []), m) for c in cases]
            ok = [x for x in v if x is not None]
            lines.append(f"   {n}: " + (f"mean {np.mean(ok):+.3f} over {len(ok)}/{len(cases)}  " if ok else "none  ")
                         + " ".join("." if x is None else f"{x:+.3f}" for x in v))
        for i, (a, b) in enumerate(pairs):
            if i in (0, 4, 7):
                lines.append("   " + ("primary" if i < 7 else "secondary") + ":")
            d = [at(cur[c].get(a, []), m) - at(cur[c].get(b, []), m) for c in cases
                 if at(cur[c].get(a, []), m) is not None and at(cur[c].get(b, []), m) is not None]
            if len(d) >= 3:
                mu, lo, hi = boot(d)
                lines.append(f"   {a} - {b}: n {len(d)} mean {mu:+.3f} (CI {lo:+.3f} to {hi:+.3f}), "
                             f"deeper on {sum(x < 0 for x in d)}/{len(d)}")
            else:
                lines.append(f"   {a} - {b}: n {len(d)} (too few pairs)")
    txt = "\n".join(lines)
    (K.DATA / "readout-final.txt").write_text(txt + "\n")
    print(txt)


if __name__ == "__main__":
    {"table": table, "extension": extension_due, "gate": gate, "holdout-submit": holdout_submit,
     "holdout-wait": holdout_wait, "readout": readout}[sys.argv[1]]()
