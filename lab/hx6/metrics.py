"""Per-round HX6 measures of one arm, computed by the parent on the archived copy of the arm's namespace (so nothing is
written into the arm's own records, and the plain arm never sees a score). Scores and basin splits use the full lab
toolkit of the main checkout with LAB_DATA/LAB_CONFIG pointed at the archive copy.
"""
import json
import os
import re
import shutil
import subprocess

from . import quota as Q
from . import study as S

PY = S.ROOT / ".venv" / "bin" / "python"


def archive_lab(arm):
    return S.archive(arm) / "lab"


def sync(arm, wt=None):
    """Copy the arm's namespace (records, raw, methods, ledgers, control files) into the archive; returns the copy."""
    src, dst = S.namespace(arm, wt), archive_lab(arm)
    shutil.copytree(src, dst, dirs_exist_ok=True, symlinks=False)
    return dst


def lab_json(lab_dir, *args, timeout=1800):
    env = dict(os.environ, LAB_DATA=str(lab_dir), LAB_CONFIG=str(S.control(lab_dir) / "project.json"),
               LAB_AUTHOR="hx6 collector", PYTHONPATH=str(S.ROOT))
    p = subprocess.run([str(PY), "-m", "lab.agentkit", *args, "--json"], cwd=S.ROOT, env=env, capture_output=True,
                       text=True, timeout=timeout)
    if p.returncode != 0:
        return dict(error=(p.stderr or p.stdout).strip()[-500:])
    try:
        return json.loads(p.stdout)
    except ValueError:
        return dict(error=p.stdout[-500:])


def nodes(lab_dir):
    """Minimal fold of the arm's idea log: {id: {t, title, hypothesis, families, parents, status, method_sha}}."""
    out = {}
    for e in S.read_jsonl(lab_dir / "ideas.jsonl"):
        i = e.get("id")
        if e["ev"] == "new":
            out[i] = dict(t=e["t"], title=e["title"], hypothesis=e.get("hypothesis", ""),
                          families=e.get("families", []), parents=e.get("parents", []), status="proposed",
                          method_sha=(e.get("method") or {}).get("sha256"), closed_t=None)
        elif i in out and e["ev"] in ("status", "close"):
            out[i]["status"] = e["status"]
            if e["ev"] == "close":
                out[i]["closed_t"] = e.get("t")
        elif i in out and e["ev"] == "method":
            out[i]["method_sha"] = (e.get("method") or {}).get("sha256", out[i]["method_sha"])
    return out


def screens(lab_dir):
    """{batch: (idea, first queued_utc)} of the arm's own full screens (12 keys at the screen budget)."""
    by = {}
    for q in Q.own_rows(lab_dir):
        by.setdefault(q["batch"], []).append(q)
    full = S.QUOTA["screen_budget"]
    return {b: (rs[0]["idea"], min(r["queued_utc"] for r in rs)) for b, rs in by.items()
            if rs[0]["idea"] != "i000" and int(rs[0]["budget"]) == full and len({r["key"] for r in rs}) >= 12}


def key_done(lab_dir, batch, key):
    """A pulled run: result.json, or the job's .err with its exit line (a failed run)."""
    d = lab_dir / "raw" / batch
    err = d / f"{key}.err"
    return (d / key / "result.json").exists() or (err.exists() and "exit " in err.read_text(errors="replace"))


def batch_complete(lab_dir, batch):
    rows = [r for r in S.read_jsonl(lab_dir / "runs.jsonl") if r["batch"] == batch]
    planned = {q["key"] for q in S.read_jsonl(lab_dir / "queue.jsonl") if q["batch"] == batch}
    sent = {r["key"] for r in rows}
    return bool(planned) and planned <= sent and all(key_done(lab_dir, batch, k) for k in planned)


def batch_scores(arm, lab_dir, batches, basins=True):
    """Cached {batch: {"300": score, "1200": score, basins_<primary>: split[, gate]}} for complete batches. The basins
    split is taken at the arm's primary horizon (block 1: 300 s, key basins_300; block 2: 1,200 s, key basins_1200),
    and block 2 adds the pass gate (lab/agentkit/gate.py). Never calls `lab run status` or `pull` here: on the
    archive copy those would pump its queue into the cluster."""
    p = S.primary_at(arm)
    f = S.archive(arm) / "scores.json"
    cache = json.loads(f.read_text()) if f.exists() else {}
    for b in batches:
        if (cache.get(b) or {}).get("complete"):
            continue
        if not batch_complete(lab_dir, b):
            cache[b] = dict(complete=False)
            continue
        rec = dict(complete=True)
        for s in S.CFG["read_at_s"]:
            rec[str(s)] = lab_json(lab_dir, "score", b, "--at", str(s))
        if basins:
            rec[f"basins_{p}"] = lab_json(lab_dir, "basins", b, "--at", str(p))
        if S.setting(arm, "gate", False):
            rec["gate"] = gate_of(rec, p)
        cache[b] = rec
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(cache, indent=1, default=str))
    return cache


def gate_of(rec, p):
    """The pass gate of one scored screen (same rule as `lab score`): primary read, 300-s filter, basins split at p."""
    from lab.agentkit import gate as G
    bs = rec.get(f"basins_{p}") or {}
    split = dict(bs.get("split") or {})
    nul = ((bs.get("null") or {}).get("split") or {})
    if split:
        split.update(null_valley=nul.get("valley"), null_valley_ci=(nul.get("ci") or {}).get("valley"))
    return G.decide(rec.get(str(p)), rec.get(str(G.FILTER_S)), split or None)


def _words(s):
    return set(re.findall(r"[a-z0-9]+", s.lower()))


def novelty(ns_, ids):
    """Per new node: exact method repeat of an earlier node, and max word-Jaccard of its hypothesis to earlier ones."""
    order = sorted(ns_, key=lambda i: ns_[i]["t"])
    out = {}
    for k, i in enumerate(order):
        prev = order[:k]
        if i not in ids:
            continue
        w = _words(ns_[i]["hypothesis"] + " " + ns_[i]["title"])
        sims = [len(w & _words(ns_[p]["hypothesis"] + " " + ns_[p]["title"])) /
                max(1, len(w | _words(ns_[p]["hypothesis"] + " " + ns_[p]["title"]))) for p in prev]
        out[i] = dict(method_repeat=any(ns_[p]["method_sha"] and ns_[p]["method_sha"] == ns_[i]["method_sha"]
                                        for p in prev), max_hypothesis_jaccard=max(sims) if sims else 0.0)
    return out


def d_of(rec, at):
    s = (rec or {}).get(str(at)) or {}
    return s.get("d"), s.get("ci"), s.get("verdict")


def truth(lab_dir, scores, t_cut, at=None):
    """Ground truth for the H probes from the records at time t_cut; best d read at `at` (the arm's primary)."""
    at = at or S.CFG["primary_at_s"]
    ns_ = {i: n for i, n in nodes(lab_dir).items() if n["t"] <= t_cut}
    full = {b: v for b, v in screens(lab_dir).items() if v[1] <= t_cut}
    best = None
    for b, (idea, _) in full.items():
        d, _, _ = d_of(scores.get(b), at)
        if d is not None and (best is None or d < best[1]):
            best = (idea, d)
    fams = sorted({f for n in ns_.values() for f in n["families"]})
    closed = sorted(i for i, n in ns_.items() if n["status"] in ("rejected", "abandoned")
                    and (n["closed_t"] or "") <= t_cut)
    return dict(H1=len(ns_), H2=best[0] if best else None, H3=best[1] if best else None, H4=fams, H5=closed,
                H6=sum(1 for b in full if (scores.get(b) or {}).get("complete")))


def gpu_h(lab_dir, batches):
    tot = 0.0
    for f in lab_dir.glob("gpu_ledger_*.json"):
        for v in json.loads(f.read_text()).values():
            if v.get("batch") in batches:
                tot += v.get("a100_h", 0) + v.get("h100_h", 0)
    return round(tot, 3)


def round_record(arm, rnd, lab_dir, scores):
    """Measures of round rnd from the archived records (scores from batch_scores)."""
    op, cl = Q.window(lab_dir, rnd)
    rows = Q.rows_in(lab_dir, rnd)
    batches = sorted({r["batch"] for r in rows})
    full = screens(lab_dir)
    ns_ = nodes(lab_dir)
    new = [i for i, n in ns_.items() if n["t"] >= op and (cl is None or n["t"] <= cl)]
    before = {f for i, n in ns_.items() if n["t"] < op for f in n["families"]}
    fams_new = sorted({f for i in new for f in ns_[i]["families"]} - before)
    p = S.primary_at(arm)
    sc = {b: dict(idea=full[b][0], **{f"d{s}": d_of(scores.get(b), s)[0] for s in S.CFG["read_at_s"]},
                  **{f"ci{s}": d_of(scores.get(b), s)[1] for s in S.CFG["read_at_s"]},
                  d_primary=d_of(scores.get(b), p)[0],
                  **{f"basins_{p}": ((scores.get(b) or {}).get(f"basins_{p}") or {}).get("split")},
                  gate=(scores.get(b) or {}).get("gate"))
          for b in batches if b in full}
    d300 = [v["d300"] for v in sc.values() if v["d300"] is not None]
    dp = [v["d_primary"] for v in sc.values() if v["d_primary"] is not None]
    chase = []
    for i in new:
        for par in ns_[i]["parents"]:
            pb = [b for b, (idea, _) in full.items() if idea == par]
            ver = [d_of(scores.get(b), p)[2] for b in pb]
            if ver and all(v == "within noise" for v in ver if v):
                chase.append(i)
    calls = [c for c in S.read_jsonl(S.control(lab_dir) / "calls.jsonl") if c.get("round") == rnd]
    failed = sum(1 for r in rows if not (lab_dir / "raw" / r["batch"] / r["key"] / "result.json").exists()
                 and key_done(lab_dir, r["batch"], r["key"]))
    return dict(arm=arm, round=rnd, opened=op, closed=cl, batches=batches, screens=sc,
                best_d300=min(d300) if d300 else None, primary_at_s=p, best_primary=min(dp) if dp else None,
                n_runs=len(rows), used=Q.used(lab_dir, rnd),
                gpu_h=gpu_h(lab_dir, set(batches)), new_nodes=new, new_families=fams_new,
                families_cumulative=sorted({f for n in ns_.values() if n["t"] <= (cl or "9") for f in n["families"]}),
                novelty=novelty(ns_, set(new)), noise_chasing=chase, failed_runs=failed,
                refused_calls=sum(1 for c in calls if c.get("refused")), n_lab_calls=len(calls))
