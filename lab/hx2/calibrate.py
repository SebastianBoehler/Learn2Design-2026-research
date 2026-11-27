"""HX2 Step 2 (calibration): all 40 frozen HX1 candidates at 15 min on five fresh topologies (HX1 follow-up's fx-c1..c5)
plus development re-runs (fresh optimizer seed) of the five best candidates per arm, on Galvani with fingerprints.

    .venv/bin/python lab/hx2/calibrate.py freeze | submit | wait | readout
"""
import hashlib, json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sites as S  # noqa: E402
from offline import DEV, hx1_candidates  # noqa: E402

FRESH = [(c["case"], c["topology_seed"]) for c in
         json.loads((S.F2 / "data/hx1-20261126/fresh-cases.json").read_text())["cases"][:5]]
RERUN_SEED, TOP_PER_ARM, BUDGET, MINUTES = 2027, 5, 900, 32
SEL = S.DATA / "step2-candidates.json"
JOBS = S.DATA / "step2-jobs.json"
LEDGER = "gpu_step2.json"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def freeze():
    cands = hx1_candidates()
    rerun = []
    for arm in ("long", "steered"):
        ok = sorted((c for c in cands if c["arm"] == arm and c["score"] is not None),
                    key=lambda c: (c["score"], c["round"]))
        rerun += [c["name"] for c in ok[:TOP_PER_ARM]]
    out = dict(fresh=FRESH, rerun_seed=RERUN_SEED, budget=BUDGET, rerun=rerun,
               candidates=[dict(name=c["name"], arm=c["arm"], round=c["round"], dev=c["score"],
                                candidate=c["candidate"], sha256=sha(c["candidate"])) for c in cands])
    assert not SEL.exists(), "already frozen"
    SEL.write_text(json.dumps(out, indent=1))
    print(f"{len(cands)} candidates, re-run {rerun}")


def job_list():
    sel = json.loads(SEL.read_text())
    jobs = []
    for c in sel["candidates"]:
        assert sha(c["candidate"]) == c["sha256"], c["name"]
        jobs += [(f"{case}-{c['name']}", seed, c["candidate"], BUDGET, None) for case, seed in FRESH]
        if c["name"] in sel["rerun"]:
            jobs += [(f"{case}-{c['name']}-rr", seed, c["candidate"], BUDGET, RERUN_SEED) for case, seed in DEV.items()]
    return jobs


def submit(step2_cap=6, poll=120):
    """Throttled (owner, Nov 27: at most 12 HX2 jobs on Galvani; 6 kept free for the HX2 rounds): keeps at most
    step2_cap Step-2 jobs queued, books finished ones, resumable (names in step2-jobs.json are skipped)."""
    import time
    rec = json.loads(JOBS.read_text()) if JOBS.exists() else dict(jobs={})
    while True:
        todo = [j for j in job_list() if j[0] not in rec["jobs"]]
        book_terminal(rec)
        if not todo:
            return
        free = min(step2_cap - S.gal_mine("l2d-hx2-hx2-s2-"), S.GAL_CAP - S.gal_mine())
        if free > 0:
            chunk = todo[:free]
            # fresh batch names: cancelled tasks keep their controller reservations (never reused)
            b = f"hx2-s2-c{len({v['batch'] for v in rec['jobs'].values() if v['batch'].startswith('hx2-s2-c')}):03d}"
            for j, jid in zip(chunk, S.gal_submit(b, chunk, minutes=MINUTES)):
                rec["jobs"][j[0]] = dict(id=jid, batch=b)
            JOBS.write_text(json.dumps(rec, indent=1))
            print(f"{time.strftime('%H:%M')} submitted {len(rec['jobs'])}/{len(job_list())}, "
                  f"{S.spent():.2f} A100-h booked", flush=True)
        time.sleep(poll)


def book_terminal(rec):
    led = json.loads((S.DATA / LEDGER).read_text()) if (S.DATA / LEDGER).exists() else {}
    ids = [v["id"] for v in rec["jobs"].values() if v["id"] not in led]
    for k in range(0, len(ids), 100):
        for jid, (st, sec) in S.gal_states(ids[k:k + 100]).items():
            if st not in S.G.TERMINAL_WAIT:
                S.book(LEDGER, jid, sec / 3600, "galvani A100 (1 GPU)")
    return ids


def wait(poll=600):
    """Book A100-hours per finished job until every job is terminal."""
    import time
    rec = json.loads(JOBS.read_text())
    while True:
        led = json.loads((S.DATA / LEDGER).read_text()) if (S.DATA / LEDGER).exists() else {}
        ids = [v["id"] for v in rec["jobs"].values() if v["id"] not in led]
        if not ids:
            break
        for k in range(0, len(ids), 100):
            for jid, (st, sec) in S.gal_states(ids[k:k + 100]).items():
                if st not in S.G.TERMINAL_WAIT:
                    S.book(LEDGER, jid, sec / 3600, "galvani A100 (1 GPU)")
        print(f"{time.strftime('%H:%M')} step2: {len(rec['jobs']) - len(ids)}/{len(rec['jobs'])} terminal, "
              f"{S.spent():.2f} A100-h booked", flush=True)
        time.sleep(poll)


def results():
    """{job name: evaluator record} for every pulled Step-2 result."""
    rec = json.loads(JOBS.read_text())
    out = {}
    for b in sorted({v["batch"] for v in rec["jobs"].values()}):
        dst = S.G.pull(b)
        for name in rec["jobs"]:
            if rec["jobs"][name]["batch"] == b:
                out[name] = S.G.read_result(dst, name)
    return out


if __name__ == "__main__":
    {"freeze": freeze, "submit": submit, "wait": wait,
     "readout": lambda: __import__("calib_readout").main()}[sys.argv[1]]()
