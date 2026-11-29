"""Idea lineage tree: an append-only event log (fused2/data/lab/ideas.jsonl) folded into nodes.

Events: new (id, parents, title, hypothesis, families, method + code identity), status, result (stage, batch, score),
confirm (a confirm call: requested / read), close (final status + reason). Nothing is ever rewritten; the latest
event wins. Node i000 is BASE (global40's racing module, the control of every score).
"""
import hashlib
import os
import subprocess
import time
from pathlib import Path

from . import paths as P

STATUSES = ("proposed", "screening", "confirmed", "rejected", "abandoned")
OPEN = ("proposed", "screening")


def author(a=None):
    """Free text naming the harness and model that wrote an event (e.g. "codex gpt-5 / owner laptop")."""
    return a or os.environ.get("LAB_AUTHOR") or "unknown"


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _git(*a):
    p = subprocess.run(["git", *a], cwd=P.ROOT, capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else None


def code_identity(path):
    """commit, sha256 of the method file, and sha256 of its uncommitted diff (None when clean or untracked)."""
    path = Path(path).resolve()
    if not path.is_file():
        raise SystemExit(f"method file {path} not found")
    data = path.read_bytes()
    rel = str(path.relative_to(P.ROOT)) if path.is_relative_to(P.ROOT) else str(path)
    tracked = _git("ls-files", "--error-unmatch", rel) is not None if path.is_relative_to(P.ROOT) else False
    diff = _git("diff", "HEAD", "--", rel) if tracked else None
    return dict(path=rel, sha256=hashlib.sha256(data).hexdigest(), commit=(_git("rev-parse", "HEAD") or "").strip(),
                tracked=tracked, diff_sha256=hashlib.sha256(diff.encode()).hexdigest() if diff else None)


def events():
    return P.read_jsonl(P.IDEAS)


def nodes():
    """{id: node} folded from the event log; BASE is synthesised when absent."""
    out = {"i000": dict(id="i000", parents=[], title=P.BASE["title"],
                        hypothesis="control", families=list(P.BASE["families"]), status="confirmed",
                        method=dict(path=str(P.BASE_METHOD.relative_to(P.ROOT)), sha256=P.BASE_SHA), kind="search",
                        results=[], confirms=[], reason=P.BASE["reason"], created="", author="project config",
                        lit=[], notes=[])}
    for e in events():
        i = e["id"]
        if e["ev"] == "new":
            out[i] = dict(id=i, parents=e.get("parents", []), title=e["title"], hypothesis=e.get("hypothesis", ""),
                          families=e.get("families", []), status="proposed", method=e.get("method"),
                          kind=e.get("kind", "search"), results=[], confirms=[], reason="", created=e["t"],
                          notes=[], author=e.get("author", "unknown"), lit=[])
        elif i not in out:
            continue
        elif e["ev"] in ("status", "close"):
            out[i]["status"], out[i]["reason"] = e["status"], e.get("reason", "")
            if e["ev"] == "close":
                out[i]["closed_by"] = e.get("author", "unknown")
        elif e["ev"] == "result":
            out[i]["results"].append({k: e.get(k) for k in ("stage", "batch", "score", "t")})
        elif e["ev"] == "confirm":
            out[i]["confirms"].append({k: e.get(k) for k in ("action", "batch", "reason", "t")})
        elif e["ev"] == "evidence":
            out[i].setdefault("evidence", []).append({k: e.get(k) for k in ("horizon_s", "d", "summary", "ref", "t")})
        elif e["ev"] == "basins":
            out[i].setdefault("basins", []).append({k: e.get(k) for k in ("stage", "batch", "split", "t")})
        elif e["ev"] == "note":
            out[i].setdefault("notes", []).append(e.get("text", ""))
        elif e["ev"] == "method":
            out[i]["method"], out[i]["kind"] = e["method"], e.get("kind", out[i]["kind"])
    return out


def next_id():
    ids = [int(e["id"][1:]) for e in events() if e["ev"] == "new"]
    return f"i{max(ids + [0]) + 1:03d}"


def new(title, hypothesis, families, parents=(), method=None, kind="search", by=None):
    ns = nodes()
    bad = [p for p in parents if p not in ns]
    if bad:
        raise SystemExit(f"unknown parent(s): {bad}")
    if not hypothesis.strip():
        raise SystemExit("a node needs a falsifiable hypothesis (--hypothesis)")
    from .taxonomy import known
    unknown = [f for f in families if f not in known()]
    if unknown:
        raise SystemExit(f"unknown family {unknown}; see `lab explore --families` or add one with `lab family add`")
    i = next_id()
    ev = dict(ev="new", id=i, parents=list(parents) or ["i000"], title=title, hypothesis=hypothesis,
              families=list(families), kind=kind, t=now(), method=code_identity(method) if method else None,
              author=author(by))
    P.append_jsonl(P.IDEAS, ev)
    return i


def set_method(i, method, kind="search"):
    _need(i)
    P.append_jsonl(P.IDEAS, dict(ev="method", id=i, kind=kind, method=code_identity(method), t=now()))


def status(i, st, reason=""):
    _need(i)
    if st not in STATUSES:
        raise SystemExit(f"status must be one of {STATUSES}")
    P.append_jsonl(P.IDEAS, dict(ev="status", id=i, status=st, reason=reason, t=now()))


def close(i, st, reason, by=None):
    if st not in ("confirmed", "rejected", "abandoned"):
        raise SystemExit("close with confirmed, rejected or abandoned")
    if not reason.strip():
        raise SystemExit("closing needs a reason (--reason): the evidence that decided it")
    if st == "confirmed" and not any(c["action"] == "read" for c in nodes()[i]["confirms"]):
        raise SystemExit("`confirmed` needs a read confirm stage (lab confirm ... --read)")
    _need(i)
    P.append_jsonl(P.IDEAS, dict(ev="close", id=i, status=st, reason=reason, t=now(), author=author(by)))


def note(i, text, by=None):
    _need(i)
    P.append_jsonl(P.IDEAS, dict(ev="note", id=i, text=text, t=now(), author=author(by)))


def evidence(i, horizon_s, summary, ref, d=None, by=None):
    """Result of a campaign run outside the lab queue (e.g. GS1, ST1): its horizon counts towards coverage."""
    _need(i)
    if not summary.strip() or not ref.strip():
        raise SystemExit("evidence needs --summary and --ref (a doc or raw path)")
    P.append_jsonl(P.IDEAS, dict(ev="evidence", id=i, horizon_s=int(horizon_s), d=d, summary=summary, ref=ref,
                                 t=now(), author=author(by)))


def record_result(i, stage, batch, score):
    _need(i)
    P.append_jsonl(P.IDEAS, dict(ev="result", id=i, stage=stage, batch=batch, score=score, t=now()))


def record_basins(i, stage, batch, split):
    """Polish vs valley-change split of a scored batch (lab basins --record)."""
    _need(i)
    P.append_jsonl(P.IDEAS, dict(ev="basins", id=i, stage=stage, batch=batch, split=split, t=now()))


def last_basins(n):
    b = n.get("basins") or []
    return b[-1]["split"] if b else None


def basins_tag(n):
    b = last_basins(n)
    if not b or b.get("d") is None or b.get("share_same") is None:
        return ""
    return (f"  [at {b.get('horizon_s')} s: polish {b['polish']:+.3f} / valley {b['valley']:+.3f}, same basin "
            f"{b['share_same']:.0%}, {b['criterion']}]")


def record_confirm(i, action, batch, reason=""):
    _need(i)
    P.append_jsonl(P.IDEAS, dict(ev="confirm", id=i, action=action, batch=batch, reason=reason, t=now()))


def _need(i):
    if i not in nodes():
        raise SystemExit(f"no node {i}")


def depth(ns, i, seen=()):
    ps = [p for p in ns[i]["parents"] if p in ns and p not in seen]
    return 0 if not ps else 1 + max(depth(ns, p, (*seen, i)) for p in ps)


def last_score(n, stage=None):
    rs = [r for r in n["results"] if stage is None or r["stage"] == stage]
    return rs[-1]["score"] if rs else None


def line(n):
    s = last_score(n)
    sc = "" if not s or s.get("d") is None else f"  d={s['d']:+.3f} ({s.get('verdict', '')})"
    ev = n.get("evidence") or []
    if ev and not sc:
        h = max(e["horizon_s"] for e in ev)
        sc = f"  [external, max {h} s]"
    fam = ",".join(n["families"])
    return f"{n['id']} [{n['status']}] {n['title']}  <{fam}>{sc}{basins_tag(n)}  ({n.get('author', '-')})"


def tree_lines(ns):
    kids = {}
    for n in ns.values():
        for p in n["parents"] or ([] if n["id"] == "i000" else ["i000"]):
            kids.setdefault(p, []).append(n["id"])
    out, seen = [], set()

    def walk(i, pre, last):
        out.append(pre + ("└─ " if last else "├─ ") + line(ns[i]) + ("  (also under another parent)" if i in seen else ""))
        if i in seen:
            return
        seen.add(i)
        ch = sorted(kids.get(i, []))
        for k, c in enumerate(ch):
            walk(c, pre + ("   " if last else "│  "), k == len(ch) - 1)

    out.append(line(ns["i000"]))
    ch = sorted(kids.get("i000", []))
    for k, c in enumerate(ch):
        walk(c, "", k == len(ch) - 1)
    return out
