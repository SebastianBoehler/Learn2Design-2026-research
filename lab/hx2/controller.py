"""HX2 controller (docs/research/2026-11-27-hx2-protocol.md): behaviour clusters instead of family labels, re-run gate
with task balance for the incumbent, Thresholdout signal from hidden cases, and up to three attempts per new mechanism.

Pure logic over round records (dicts saved by orchestrate.py); every decision is computed online once and frozen in the
record, so a restarted process continues identically. A record carries: round, mode, line (id of the mechanism line it
belongs to or None; lines open only from explore rounds), runs {case: [merit, ...]} on development cases, fps {case: [fingerprint per run]}, signal
(True / False / None from Thresholdout), novel, cluster, incumbent (bool, decided after its re-run), code path.
"""
import itertools

import measures as M

ATTEMPTS, K_STAGNATION = 3, 2


def first_fps(rec):
    return {c: v[0] for c, v in (rec.get("fps") or {}).items() if v}


def envelope(recs, extra_pairs=()):
    """Max component distance between two runs of the same code on the same case (re-run envelope).
    extra_pairs: [(fingerprint, fingerprint)] from control re-runs."""
    env = {}
    pairs = list(extra_pairs)
    for r in recs:
        for v in (r.get("fps") or {}).values():
            pairs += list(itertools.combinations(v, 2))
    for a, b in pairs:
        for k, d in M.behaviour_distance(a, b).items():
            if d is not None:
                env[k] = max(env.get(k, 0.0), d)
    return env


def assign_cluster(rec, prev, env):
    """Cluster id of the new record: the cluster of its nearest near-duplicate among earlier records, else new.
    Returns (cluster id, novel, nearest-neighbour components)."""
    fp = first_fps(rec)
    if not any(f.get("u") for f in fp.values()):
        return None, False, None  # no feasible behaviour to compare
    best, near = None, None
    for p in prev:
        if p.get("cluster") is None:
            continue
        d = M.mean_components(fp, first_fps(p))
        if not d:
            continue
        if M.near_duplicate(d, env) and (best is None or d.get("design", 1) < best[1].get("design", 1)):
            best = (p["cluster"], d)
        if near is None or d.get("design", 1) < near.get("design", 1):
            near = d
    if best:
        return best[0], False, best[1]
    n = 1 + max([p["cluster"] for p in prev if p.get("cluster") is not None], default=0)
    return n, True, near


def incumbent(recs):
    """Latest record marked incumbent (decided by the re-run gate when it was evaluated)."""
    inc = [r for r in recs if r.get("incumbent")]
    return inc[-1] if inc else None


def challenger(rec, recs):
    """Should this record get a re-run? Feasible on every development case and its single-run mean is below the
    incumbent's confirmed mean (or there is no incumbent)."""
    runs = rec.get("runs") or {}
    if not runs or any(v[0] is None for v in runs.values()):
        return False
    inc = incumbent(recs)
    mean = sum(v[0] for v in runs.values()) / len(runs)
    return inc is None or mean < M.confirmed(inc["runs"])[0]


def decide_incumbent(rec, recs, tol=0.0):
    """After the re-run: (becomes incumbent?, reason). The gate (confirmed mean lower, no worse on any case) and the
    Thresholdout bit (not flagged as failing to generalise) must both pass."""
    if rec.get("signal") is False:
        return False, "Thresholdout: gain does not hold on hidden"
    inc = incumbent(recs)
    return M.gate(rec["runs"], inc["runs"] if inc else None, tol)


def lines(recs):
    """Open mechanism lines: {line id: [records]} in round order."""
    out = {}
    for r in recs:
        if r.get("line") is not None:
            out.setdefault(r["line"], []).append(r)
    return out


def open_line(recs):
    """The newest line with fewer than ATTEMPTS attempts, none of which became incumbent; else None."""
    ls = lines(recs)
    for lid in sorted(ls, reverse=True):
        rs = ls[lid]
        if len(rs) < ATTEMPTS and not any(r.get("incumbent") for r in rs):
            return lid, rs
        return None  # only the newest line is nurtured; older ones are closed
    return None


def since_progress(recs):
    """Consecutive most recent free/exploit rounds without a new incumbent (explore and nurture rounds reset it)."""
    n = 0
    for r in reversed(recs):
        if r.get("incumbent") or r.get("mode") in ("explore", "nurture"):
            break
        n += 1
    return n


def next_mode(recs):
    """(mode, detail) for the next round: nurture > explore > exploit > free."""
    ol = open_line(recs)
    if ol:
        return "nurture", ol[0]
    if not recs:
        return "free", None
    if since_progress(recs) >= K_STAGNATION:
        return "explore", None
    return ("exploit", None) if incumbent(recs) else ("free", None)


def line_for(mode, detail, rec, recs):
    """Line id for a new record: nurture continues its line; an explore round opens a new line unless its candidate
    landed in the incumbent's behaviour cluster (then it is not a new mechanism). Crashed or infeasible explore
    candidates open a line too, so a broken new idea gets its fixes."""
    if mode == "nurture":
        return detail
    inc = incumbent(recs)
    if mode == "explore" and (rec.get("cluster") is None or inc is None or rec["cluster"] != inc.get("cluster")):
        return 1 + max([r["line"] for r in recs if r.get("line") is not None], default=0)
    return None


def cluster_table(recs):
    """Per behaviour cluster: members, best confirmed or single-run mean, scaffold shares (for the worker prompt)."""
    out = {}
    for r in recs:
        if r.get("cluster") is None:
            continue
        e = out.setdefault(r["cluster"], dict(members=[], scores=[], lib_race=0, lowfi=0, survivors=[]))
        e["members"].append(r["round"])
        m = M.confirmed(r["runs"])[0] if r.get("runs") else None
        if m is not None:
            e["scores"].append(m)
        sc = r.get("scaffold") or {}
        e["lib_race"] += bool(sc.get("lib_race"))
        e["lowfi"] += bool(sc.get("eval_z_lowfi"))
        e["survivors"] += [len(f.get("survivors") or []) for f in first_fps(r).values()]
    return out
