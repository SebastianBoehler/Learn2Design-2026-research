"""Build the loss-landscape atlas (sqlite) from recorded runs plus the CPU physics cache.

    <atlas>/atlas.sqlite      rebuilt by `lab atlas build` (not tracked; manifest.json records its inputs)
    <atlas>/physics.jsonl     per-endpoint per-frequency loss and power diagnostics (tracked; the expensive part)
    <atlas>/topologies.jsonl  per-topology string, parameter count, bounds (tracked)

Tables: runs, curves, chains, designs, freq, topologies, basins, timing, meta. Basins are ST1 power routes (as in
lab/agentkit/design.route_basins: family = (components at the hard limit, legs > 3 MW, series pairs), route = legs
carrying > 1 MW); `ubasin` is the unit-space single-linkage cluster at RMS distance 0.05 (design.basins).
Times are objective-clock seconds of the run (they include the run's warm-up/compile before the first logged value).
"""
import hashlib
import json
import sqlite3
import time
from pathlib import Path

import numpy as np

from . import ingest, physics

DELTAS = (0.1, 0.05, 0.02, 0.01)
SCHEMA = """
create table runs(run text primary key, path text, campaign text, task text, topology_seed int, "case" text,
  optimizer_seed int, budget real, cluster text, optimizer text, objective text, best real, eval_count int,
  evaluations_total int, evals_per_second real, seconds real, handoff_t real, design text, x text);
create table curves(run text, t real, loss real);
create table chains(run text, kind text, idx int, loss real);
create table designs(design text primary key, topology_seed int, loss real, sensitivity_loss real, penalty real,
  feasible int, family text, route text, basin text, ubasin int, lock_frac real, max_hard_MW real, n_gt_1MW int);
create table freq(design text, k int, hz real, lf real);
create table topologies(topology_seed int primary key, "case" text, topology text, n_params int, n_bs int,
  n_dirbs int, n_lasers int, n_squeezers int, n_detectors int, n_homodyne int);
create table basins(topology_seed int, basin text, family text, route text, n_designs int, n_runs int, best real,
  median real, rank int, gap_to_best real);
create table timing(run text, delta real, t_own real, t_top real);
create table meta(key text primary key, value text);
create index curves_run on curves(run); create index freq_design on freq(design);
"""


def route_of(diag):
    fam = f"{diag.get('n_hard_at_limit')}/{diag.get('legs_gt3MW')}/{diag.get('series3')}"
    route = "+".join(sorted(leg for leg, mw in zip(diag.get("top_legs", []), diag.get("top_leg_MW", [])) if mw > 1.0))
    return fam, route or "-"


def topo_features(s):
    """Counts from dfbench's topology string '<9 interior>-<12 boundary>': interior A-D beamsplitter, E-H directional
    beamsplitter (circulator); boundary L laser, S squeezer, D detector, H balanced homodyne."""
    c, _, b = (s or "-").partition("-")
    return dict(n_bs=sum(c.count(k) for k in "ABCD"), n_dirbs=sum(c.count(k) for k in "EFGH"), n_lasers=b.count("L"),
                n_squeezers=b.count("S"), n_detectors=b.count("D"), n_homodyne=b.count("H"))


def single_linkage(us, min_u=0.05):
    lab = list(range(len(us)))

    def find(i):
        while lab[i] != i:
            lab[i] = lab[lab[i]]
            i = lab[i]
        return i
    for i in range(len(us)):
        for j in range(i + 1, len(us)):
            if np.sqrt(np.mean((us[i] - us[j]) ** 2)) < min_u:
                lab[find(i)] = find(j)
    return [find(i) for i in range(len(us))]


def first_time(curve, level):
    for t, v in curve:
        if v <= level:
            return t
    return None


def build(data_root, atlas_dir, compute=True, workers=None, log=print):
    t0 = time.time()
    atlas_dir = Path(atlas_dir)
    s = ingest.scan(data_root)
    st1 = ingest.st1_diagnostics(data_root)
    cache, topos = physics.read_cache(atlas_dir)
    std = [r for r in s["runs"] if r["objective"] == "standard"]
    todo, queued = [], set()
    for r in std:
        if r["design"] not in cache and r["design"] not in queued:
            queued.add(r["design"])
            todo.append(dict(design=r["design"], topology_seed=r["topology_seed"], x=json.loads(r["x"])))
    if todo and compute:
        physics.compute(atlas_dir, todo, workers, log)
        cache, topos = physics.read_cache(atlas_dir)
    db = atlas_dir / "atlas.sqlite.tmp"
    db.unlink(missing_ok=True)
    con = sqlite3.connect(db)
    con.executescript(SCHEMA)
    cols = ("run", "path", "campaign", "task", "topology_seed", "case", "optimizer_seed", "budget", "cluster",
            "optimizer", "objective", "best", "eval_count", "evaluations_total", "evals_per_second", "seconds",
            "handoff_t", "design", "x")
    con.executemany(f"insert into runs values ({','.join('?' * len(cols))})", [tuple(r[c] for c in cols)
                                                                                for r in s["runs"]])
    con.executemany("insert into curves values (?,?,?)", [(c["run"], c["t"], c["loss"]) for c in s["curves"]])
    con.executemany("insert into chains values (?,?,?,?)", [(c["run"], c["kind"], c["idx"], c["loss"])
                                                            for c in s["chains"]])
    case = {r["topology_seed"]: r["case"] for r in s["runs"]}
    for t, tp in topos.items():
        f = topo_features(tp.get("topology"))
        con.execute("insert into topologies values (?,?,?,?,?,?,?,?,?,?)",
                    (t, case.get(t, f"t{t}"), tp.get("topology"), tp.get("n_params"), *f.values()))
    _designs(con, std, cache, topos, st1)
    _timing(con, std, s["curves"])
    inputs = hashlib.sha256(json.dumps(sorted(r["run"] for r in s["runs"])).encode()).hexdigest()
    meta = dict(built_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), data_root=str(data_root),
                runs=len(s["runs"]), standard_runs=len(std), curves_points=len(s["curves"]), chains=len(s["chains"]),
                designs_with_physics=sum(1 for r in std if r["design"] in cache and "lf" in cache[r["design"]]),
                topologies=len({r["topology_seed"] for r in std}), skipped_results=s["skipped"],
                st1_diagnostics=len(st1), runs_sha256=inputs, seconds=round(time.time() - t0, 1))
    con.executemany("insert into meta values (?,?)", [(k, json.dumps(v)) for k, v in meta.items()])
    con.commit()
    con.close()
    db.replace(atlas_dir / "atlas.sqlite")
    (atlas_dir / "manifest.json").write_text(json.dumps(meta, indent=1) + "\n")
    return meta


def _designs(con, std, cache, topos, st1):
    by_topo = {}
    for r in std:
        by_topo.setdefault(r["topology_seed"], {}).setdefault(r["design"], []).append(r)
    for t, ds in by_topo.items():
        rows = []
        for d, rs in ds.items():
            ph = cache.get(d, {})
            diag = ph.get("diag") or st1.get(d)
            fam, route = route_of(diag) if diag else (None, None)
            loss = ph.get("loss", rs[0]["best"])
            rows.append(dict(design=d, loss=loss, ph=ph, fam=fam, route=route, diag=diag or {}, n_runs=len(rs),
                             x=np.asarray(json.loads(rs[0]["x"]), float)))
        b = topos.get(t, {}).get("bounds")
        if b is not None:
            b = np.asarray(b, float)
            us = [np.clip((r["x"] - b[0]) / np.maximum(b[1] - b[0], 1e-300), 0, 1) for r in rows]
            for r, u in zip(rows, single_linkage(us)):
                r["ubasin"] = u
        groups = {}
        for r in rows:
            if r["route"] is not None:
                groups.setdefault((r["fam"], r["route"]), []).append(r)
        order = sorted(groups, key=lambda k: min(r["loss"] for r in groups[k]))
        top = min(r["loss"] for r in rows)
        for i, k in enumerate(order):
            g = groups[k]
            ls = [r["loss"] for r in g]
            name = f"B{i}"
            for r in g:
                r["basin"] = name
            con.execute("insert into basins values (?,?,?,?,?,?,?,?,?,?)",
                        (t, name, k[0], k[1], len(g), sum(r["n_runs"] for r in g), min(ls), float(np.median(ls)),
                         i, min(ls) - top))
        for r in rows:
            ph, dg = r["ph"], r["diag"]
            con.execute("insert into designs values (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                        (r["design"], t, r["loss"], ph.get("sensitivity_loss"), ph.get("penalty"),
                         ph.get("feasible"), r["fam"], r["route"], r.get("basin"), r.get("ubasin"),
                         dg.get("lock_frac"), dg.get("max_hard_MW"), dg.get("n_gt_1MW")))
            if "lf" in ph:
                hz = topos.get(t, {}).get("frequencies") or [None] * len(ph["lf"])
                con.executemany("insert into freq values (?,?,?,?)",
                                [(r["design"], k, h, v) for k, (h, v) in enumerate(zip(hz, ph["lf"]))])


def _timing(con, std, curves):
    cv = {}
    for c in curves:
        cv.setdefault(c["run"], []).append((c["t"], c["loss"]))
    top = {}
    for r in std:
        top[r["topology_seed"]] = min(top.get(r["topology_seed"], np.inf), r["best"])
    for r in std:
        c = sorted(cv.get(r["run"], []))
        for d in DELTAS:
            con.execute("insert into timing values (?,?,?,?)", (r["run"], d, first_time(c, r["best"] + d),
                                                               first_time(c, top[r["topology_seed"]] + d)))
