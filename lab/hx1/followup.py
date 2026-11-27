"""HX1 follow-up (docs/research/2026-11-27-hx1-followup-protocol.md): 4-hour confirmation, held-out stages on the fresh
topologies and on Round 4 (second look), and the round-by-round arm readout.

    .venv/bin/python lab/hx1/followup.py conf4h-submit | conf4h-wait | conf4h-readout          (Leonardo)
    .venv/bin/python lab/hx1/followup.py freeze ext|rep2                     # best per arm, frozen by SHA-256
    .venv/bin/python lab/hx1/followup.py stage-submit SITE SET NAME [NAME ...]   # SITE leonardo|galvani, SET fresh|r4
    .venv/bin/python lab/hx1/followup.py stage-wait SITE SET | stage-readout SITE SET | arms
NAME: steered-r14, long-r12 (frozen HX1 candidates), ext-long, ext-steered, rep2-long, rep2-steered, ctl.
"""
import csv, hashlib, json, sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cluster as L  # noqa: E402

D1 = L.F2 / "data/hx1-20261126"
D2 = L.F2 / "data/hx1r2-20261127"
R4 = [(f"r4-c{i}", int(l.split()[1]), int(l.split()[2]))
      for i, l in enumerate((L.F2 / "r4cases.txt").read_text().splitlines(), 1)]
FROZEN = {"steered-r14": "1abced0fd777b7ff86a46c32667a229b13541b90cddee94b8f809e1ec408b97f",
          "long-r12": "111f862dca262dbdfe371ce09205dcde1f827906b7becb0fbe47dc5a1ae54e9d"}
LEADERS = ("seament", "asuka", "wzyfromhust")
MARKS4 = (900, 1800, 3600, 7200, 14400)
# Round 4 topologies whose S2fTX fused-kernel warmup hangs on Galvani (INIT1/D0, Oct 31; r4-c2 again on Nov 27):
# no Galvani ctl there, the Leonardo H2H ctl curve is the labelled cross-cluster reference.
GALVANI_S2FTX_HANG = {"r4-c2", "r4-c3", "r4-c4", "r4-c5", "r4-c7", "r4-c10"}


def site(name):
    if name == "galvani":
        import cluster_galvani as G
        return G
    return L


def cases(which):
    if which == "r4":
        return R4
    return [(c["case"], c["topology_seed"], c["optimizer_seed"])
            for c in json.loads((D1 / "fresh-cases.json").read_text())["cases"]]


def ledger(where):
    return D1 / f"gpu_ledger_followup_{where}.json"


def book(where, jid, gh):
    p = ledger(where)
    d = json.loads(p.read_text()) if p.exists() else {}
    d[jid] = gh
    p.write_text(json.dumps(d, indent=1))


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


# ---- candidates -----------------------------------------------------------------------------------------------
def freeze(which):
    """Best development candidate per arm (ties: earlier round). ext: rounds 21-40 of replicate 1; rep2: replicate 2.
    A new best counts only if it beats that arm's rounds 1-20 best (ext) by more than 1e-3; otherwise not frozen."""
    data, lo = (D1, 21) if which == "ext" else (D2, 1)
    out = {}
    for arm in ("long", "steered"):
        recs = [json.loads(p.read_text()) for p in sorted(data.glob(f"rounds/r[0-9][0-9]/{arm}.json"))]
        ok = [r for r in recs if r["score"] is not None and r["round"] >= lo]
        if not ok:
            continue
        b = min(ok, key=lambda r: (r["score"], r["round"]))
        if which == "ext":
            prev = min(r["score"] for r in recs if r["score"] is not None and r["round"] < lo)
            if not b["score"] < prev - 1e-3:
                out[f"ext-{arm}"] = dict(new_best=False, best=b["score"], prev=prev, round=b["round"])
                continue
        dst = D1 / "cands/followup" / f"{which}-{arm}.py"
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(Path(b["candidate"]).read_text())
        out[f"{which}-{arm}"] = dict(new_best=True, round=b["round"], family=b["label"]["code"], dev_score=b["score"],
                                     source=b["candidate"], candidate=str(dst), sha256=sha(dst))
    p = D1 / f"followup-freeze-{which}.json"
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


def cand_path(name):
    if name in FROZEN:
        p = D1 / f"cands/heldout/{name}.py"
        assert sha(p) == FROZEN[name], name
        return p
    which = name.split("-")[0]
    e = json.loads((D1 / f"followup-freeze-{which}.json").read_text())[name]
    assert e["new_best"] and sha(e["candidate"]) == e["sha256"], name
    return Path(e["candidate"])


# ---- submission -----------------------------------------------------------------------------------------------
def conf4h_submit():
    p = cand_path("steered-r14")
    jobs = [(f"{c}-steered-r14", t, str(p), 14400) for c, t, _ in R4]
    ids = []
    for i, g in enumerate((jobs[0:4], jobs[4:8], jobs[8:10])):
        ids.append((L.submit(f"conf4h-g{i}", g, debug=False, minutes=270, gpus=len(g)), len(g)))
    (D1 / "conf4h-jobs.json").write_text(json.dumps(dict(jobs=ids), indent=1))
    print(ids)


def conf4h_galvani():
    """A on Galvani (owner, Nov 27): steered-r14 and the H2H ctl configuration at 4 h on the ten R4 seeds, one A100
    each, interleaved so both arms progress together; at most 8 of these jobs at once (rounds keep 4 slots)."""
    import cluster_galvani as G
    p = cand_path("steered-r14")
    pj = D1 / "conf4h-gal-jobs.json"
    rec = json.loads(pj.read_text()) if pj.exists() else dict(jobs=[])
    done = {j[2] for j in rec["jobs"]}
    for c, t, o in R4:
        for kind in ("steered-r14", "ctl"):
            b = f"c4g-{c}-{kind}"
            if b in done or (kind == "ctl" and c in GALVANI_S2FTX_HANG):
                continue
            if kind == "ctl":
                jid = G.submit(b, [(f"{c}-ctl", t, o, 14400)], minutes=330, mode="s2ftx", cap=8)
            else:
                jid = G.submit(b, [(f"{c}-steered-r14", t, str(p), 14400)], minutes=285, cap=8)
            rec["jobs"].append((jid, 1, b))
            pj.write_text(json.dumps(rec, indent=1))
    print(rec)


def next_batch(rec, tag):
    used = [int(j[2].rsplit("-b", 1)[1]) for j in rec["jobs"] if len(j) > 2]
    return f"{tag}-b{max(used, default=-1) + 1}"


def stage_submit(where, which, names):
    S, jobs, ctl = site(where), [], []
    for n in names:
        if n == "ctl":
            ctl += [(f"{c}-ctl", t, o, 1800) for c, t, o in cases(which)]
        else:
            p = cand_path(n)
            jobs += [(f"{c}-{n}", t, str(p), 1800) for c, t, _ in cases(which)]
    tag = f"{which}-{where[:3]}"
    pj = D1 / f"stage-{tag}-jobs.json"
    rec = json.loads(pj.read_text()) if pj.exists() else dict(jobs=[])
    if where == "galvani":
        for i, grp in enumerate((jobs, ctl)):
            if grp:
                b = next_batch(rec, tag)
                rec["jobs"].append((S.submit(b, grp, minutes=60 if i else 45, mode="s2ftx" if i else "hx1"), 1, b))
    else:
        for grp, script, mins in ((jobs, "hx1.sbatch", 45), (ctl, "hx1ctl.sbatch", 55)):
            for i in range(0, len(grp), 4):
                g, b = grp[i:i + 4], next_batch(rec, tag)
                rec["jobs"].append((S.submit(b, g, debug=False, minutes=mins, gpus=len(g), script=script), len(g), b))
    pj.write_text(json.dumps(rec, indent=1))
    print(rec)


def wait_jobs(where, pj, poll=300):
    S = site(where)
    for jid, gpus, *_ in json.loads(pj.read_text())["jobs"]:
        if ledger(where).exists() and str(jid) in json.loads(ledger(where).read_text()):
            continue
        st, el = S.wait(jid, poll=poll)
        gh = S.gpu_hours(el) if where == "galvani" else L.gpu_hours(el, gpus)
        book(where, str(jid), gh)
        S.note(f"hx1 followup {pj.stem}: {jid} {st} {el} ({gh:.2f} A100-h)")


# ---- readout --------------------------------------------------------------------------------------------------
def at(curve, s):
    v = [b for t, b in curve if t <= s and b is not None]
    return min(v) if v else None


def load_runs(where, prefix):
    """{run name: curve [(t, best)]} from every pulled batch whose name starts with prefix."""
    S, out = site(where), {}
    for pj in sorted(D1.glob(f"{prefix}*-jobs.json")):
        js = json.loads(pj.read_text())["jobs"]  # (job ids, gpus, batch name); conf4h batches are conf4h-g<i>
        bnames = [j[2] if len(j) > 2 else f"conf4h-g{i}" for i, j in enumerate(js)]
        for b in bnames:
            dst = S.pull(b)
            for f in dst.glob("*.err"):
                r = S.read_result(dst, f.stem)
                out[f.stem] = [(t, b_) for t, b_, *_ in r.get("trace", [])]
            for f in dst.glob("*/result.json"):
                out[f.parent.name] = [tuple(x) for x in json.loads(f.read_text())["curve"]]
    return out


def refs_r4():
    ref = {c: {} for c, _, _ in R4}
    for c, _, _ in R4:
        p = L.F2 / f"data/h2h-20261105/raw/ctl-{c}/result.json"
        if p.exists():
            ref[c]["h2h-ctl"] = json.loads(p.read_text())["curve"]
    with open(L.F2 / "data/official-round4/checkpoints.csv") as fh:
        for row in csv.DictReader(fh):
            if row["participant_id"] in LEADERS:
                ref[f"r4-c{row['run_number']}"].setdefault(row["participant_id"], []).append(
                    (60 * int(row["elapsed_minutes"]), float(row["best_feasible_loss"])))
    return ref


def boot(d, n=4000):
    d = np.asarray(d, float)
    bs = d[np.random.default_rng(20261127).integers(0, len(d), (n, len(d)))].mean(1)
    return d.mean(), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


def table(curves, cs, names, others, marks):
    """curves[case][method] -> curve. Mean per method and mark, paired differences of each name vs others."""
    lines = []
    for m in marks:
        lines.append(f"-- at {m // 60} min")
        for n in (*names, *[o for o in others if o not in names]):
            v = [at(curves[c].get(n, []), m) for c in cs]
            ok = [x for x in v if x is not None]
            head = f"   {n}: mean {np.mean(ok):+.3f} over {len(ok)}/{len(cs)}  " if ok else f"   {n}: none  "
            lines.append(head + " ".join("." if x is None else f"{x:+.3f}" for x in v))
        for n in names:
            for o in others:
                if o == n:
                    continue
                d = [at(curves[c].get(n, []), m) - at(curves[c].get(o, []), m) for c in cs
                     if at(curves[c].get(n, []), m) is not None and at(curves[c].get(o, []), m) is not None]
                if len(d) >= 3:
                    mu, lo, hi = boot(d)
                    lines.append(f"   {n} - {o}: n {len(d)} mean {mu:+.3f} (CI {lo:+.3f} to {hi:+.3f}), "
                                 f"deeper on {sum(x < 0 for x in d)}/{len(d)}")
    return lines


def conf4h_readout():
    """Galvani pair (primary) plus Leonardo H2H ctl and the leaders as labelled references."""
    runs, ref = load_runs("galvani", "conf4h-gal"), refs_r4()
    curves = {c: {"leo-h2h-ctl": ref[c].get("h2h-ctl", []), **{k: v for k, v in ref[c].items() if k != "h2h-ctl"},
                  "steered-r14": runs.get(f"{c}-steered-r14", []), "gal-ctl": runs.get(f"{c}-ctl", [])}
              for c, _, _ in R4}
    lines = table(curves, [c for c, _, _ in R4], ["steered-r14"], ["gal-ctl", "leo-h2h-ctl", *LEADERS], MARKS4)
    first = {c: (curves[c]["steered-r14"][0][0] if curves[c]["steered-r14"] else None) for c, _, _ in R4}
    lines.append(f"first full-fidelity feasible record (s): {first}")
    txt = "\n".join(lines)
    (D1 / "readout-conf4h.txt").write_text(txt + "\n")
    print(txt)


def stage_readout(where, which):
    tag = f"{which}-{where[:3]}"
    runs = load_runs(where, f"stage-{tag}")
    cs = [c for c, _, _ in cases(which)]
    names = sorted({k[len(c) + 1:] for k in runs for c in cs if k.startswith(c + "-")})
    curves = {c: {n: runs.get(f"{c}-{n}", []) for n in names} for c in cs}
    others = list(names)
    if which == "r4":
        ref = refs_r4()
        for c in cs:
            curves[c].update(ref[c])
        others += ["h2h-ctl", *LEADERS]
    txt = "\n".join(table(curves, cs, names, others, (900, 1800)))
    (D1 / f"readout-stage-{tag}.txt").write_text(txt + "\n")
    print(txt)


def fresh_readout():
    """Fresh set: Galvani runs (primary, matched) plus Leonardo runs labelled leo-* (cross-cluster)."""
    cs = [c for c, _, _ in cases("fresh")]
    curves = {c: {} for c in cs}
    for where, pre in (("galvani", ""), ("leonardo", "leo-")):
        if not (D1 / f"stage-fresh-{where[:3]}-jobs.json").exists():
            continue
        for k, cur in load_runs(where, f"stage-fresh-{where[:3]}").items():
            c = next((c for c in cs if k.startswith(c + "-")), None)
            if c and cur:
                curves[c][pre + k[len(c) + 1:]] = cur
    names = sorted({n for c in cs for n in curves[c]})
    txt = "\n".join(table(curves, cs, [n for n in names if not n.startswith("leo-")], names, (900, 1800)))
    (D1 / "readout-fresh.txt").write_text(txt + "\n")
    print(txt)


def arms():
    """Per replicate and arm: cumulative families, dominant share and best score after every round."""
    out = {}
    for rep, data in (("rep1", D1), ("rep2", D2)):
        for arm in ("long", "steered"):
            recs = [json.loads(p.read_text()) for p in sorted(data.glob(f"rounds/r[0-9][0-9]/{arm}.json"))]
            rows, fams, best = [], Counter(), None
            for r in recs:
                fams[r["label"]["code"]] += 1
                if r["score"] is not None and (best is None or r["score"] < best):
                    best = r["score"]
                rows.append(dict(round=r["round"], mode=r["mode"], family=r["label"]["code"], score=r["score"],
                                 best=best, families=len(fams), dominant=fams.most_common(1)[0][0],
                                 dominant_share=round(fams.most_common(1)[0][1] / sum(fams.values()), 3)))
            out[f"{rep}-{arm}"] = rows
    (D1 / "readout-followup-arms.json").write_text(json.dumps(out, indent=1))
    for k, rows in out.items():
        print(f"== {k}: {len(rows)} rounds")
        for r in rows:
            s = "none" if r["score"] is None else f"{r['score']:+.4f}"
            print(f"   r{r['round']:02d} {r['mode']:8s} {r['family']:7s} {s} best {r['best']:+.4f} "
                  f"families {r['families']} dominant {r['dominant']} {r['dominant_share']:.2f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    {"conf4h-submit": conf4h_submit, "conf4h-wait": lambda: wait_jobs("leonardo", D1 / "conf4h-jobs.json", 600),
     "conf4h-readout": conf4h_readout, "conf4h-galvani": conf4h_galvani,
     "conf4h-gal-wait": lambda: wait_jobs("galvani", D1 / "conf4h-gal-jobs.json", 600), "freeze": lambda: freeze(a[1]),
     "stage-submit": lambda: stage_submit(a[1], a[2], a[3:]),
     "stage-wait": lambda: wait_jobs(a[1], D1 / f"stage-{a[2]}-{a[1][:3]}-jobs.json"),
     "stage-readout": lambda: stage_readout(a[1], a[2]), "arms": arms, "fresh-readout": fresh_readout}[a[0]]()
