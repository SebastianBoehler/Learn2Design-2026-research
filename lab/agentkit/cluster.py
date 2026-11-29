"""Galvani backend (docs/operations/mlcloud.md; account gehler, a100-galvani, QOS normal). Transport helpers are
lab/hx1/cluster_galvani's (BatchMode SSH, retries). Every job goes through lab/agentkit/galvani/submit.sh (held submit,
nonce, ledger, verify, release). Only job IDs recorded in fused2/data/lab/runs.jsonl are queried or pulled; counting
our running jobs is the only user-wide query and it never acts on a job.
"""
import hashlib
import json
import sys
import time
from pathlib import Path

from . import paths as P

R = P.REMOTE
_G = None


def G():
    """lab/hx1/cluster_galvani, imported lazily (tests replace this module's functions instead)."""
    global _G
    if _G is None:
        sys.path.insert(0, str(P.ROOT / "lab/hx1"))
        import cluster_galvani
        _G = cluster_galvani
    return _G


def ssh(cmd, timeout=180):
    return G().retry(G().ssh, cmd, timeout=timeout)


def rsync(*a, timeout=900):
    g = G()
    return g.retry(g.sh, ["rsync", "-e", g.RSYNC_E, "-a", "--checksum", "--chmod=go-rwx", *a], timeout=timeout)


def host():
    h = G().HOST
    if h != P.GAL["ssh_alias"]:
        raise SystemExit(f"transport host {h} != configured {P.GAL['ssh_alias']}")
    return h


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def local_sources():
    """{remote relative path: local file} of everything the job executes besides the engine trees (project config)."""
    return dict(P.DEPLOY)


def setup():
    """Own root sb/lab: fused2 and differometor-fast copied cluster-side from GS1-G's executed tree (as HX5 did), the
    rest from this checkout. GS1-G's CUDA 12 venv is used read-only."""
    dirs = sorted({str(Path(k).parent) for k in P.DEPLOY})
    trees = "; ".join(f"test -d {R}/{t} || cp -a {P.GS1G}/{t} {R}/{t}" for t in P.ENGINE_TREES)
    ssh(f"umask 077; mkdir -p -m 700 {R} {' '.join(f'{R}/{d}' for d in dirs)} {R}/methods {R}/runs {R}/slurm; {trees}")
    for rel, src in local_sources().items():
        rsync(str(src), f"{host()}:{R}/{rel}")


def identity(write=True):
    """Local vs Galvani hashes of the executed files, fused2/dff tree hashes (lab vs GS1-G), and whether the executed
    sources equal HX5's recorded identity (then HX5's screen reference is a same-code control for the screen)."""
    loc = {k: sha(v) for k, v in local_sources().items()}
    out = ssh(f"cd {R} && sha256sum {' '.join(loc)}").split("\n")
    rem = {l.split()[1]: l.split()[0] for l in out if l.strip()}
    tree = "find . -type f ! -path '*__pycache__*' | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -c1-64"
    trees = {f"{b}:{d}": ssh(f"cd {b}/{d} && {tree}").strip() for d in P.ENGINE_TREES for b in (P.GS1G, R)}
    hx5 = json.loads(P.IDENTITY_REF.read_text())["local"] if P.IDENTITY_REF.exists() else {}
    shared = sorted(k for k in loc if k in hx5)
    rec = dict(checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), local=loc, galvani=rem,
               differences=sorted(k for k in loc if loc[k] != rem.get(k)), trees=trees,
               trees_equal_gs1g=all(trees[f"{P.GS1G}:{d}"] == trees[f"{R}:{d}"] for d in P.ENGINE_TREES),
               hx5_compared=shared, same_as_hx5=bool(shared) and all(loc[k] == hx5[k] for k in shared),
               venv=f"{P.GS1G}/venv-cu12")
    rec["source_id"] = hashlib.sha256(json.dumps([rem, trees], sort_keys=True).encode()).hexdigest()[:16]
    if write:
        P.DATA.mkdir(parents=True, exist_ok=True)
        (P.DATA / "galvani-source-identity.json").write_text(json.dumps(rec, indent=1))
    return rec


def ours():
    """(running, pending) counts of all our Galvani jobs (every campaign). Read-only."""
    out = ssh("squeue -u $USER -h -o '%T %j'")
    rows = [l.split(None, 1) for l in out.splitlines() if l.strip()]
    return sum(r[0] == "RUNNING" for r in rows), sum(r[0] == "PENDING" for r in rows), [r[1] for r in rows if len(r) > 1]


def stage_method(rel, src):
    rsync(str(src), f"{host()}:{R}/{rel}")


CTL = "/mnt/lustre/work/gehler/gfh527/.learn2design/slurm-controller/lab"  # = submit.sh's controller root


def ledger(task):
    """The controller's identity ledger of one task (dict) or None; used to reconcile a submit whose reply was lost."""
    out = ssh(f"cat {CTL}/ledger/{task}.json 2>/dev/null || true")
    return json.loads(out) if out.strip().startswith("{") else None


def submit(task, name, kind, method_rel, topo, oseed, budget, batch, wall, flags=""):
    """One attempt, never retried: a lost reply is reconciled from the ledger by the caller."""
    out = G().ssh(f"bash {R}/src/lab/submit.sh {task} {name} {kind} {method_rel} {topo} {oseed} {budget} {R}/runs/{batch} "
              f"{wall} {flags}".rstrip(), timeout=240)
    jid, msha = out.strip().splitlines()[-1].split()
    if not jid.isdigit():
        raise RuntimeError(out)
    return jid, msha


def states(jids):
    """{job: (state, elapsed, node)} from sacct for recorded job IDs only."""
    res = {}
    for i in range(0, len(jids), 200):
        out = ssh(f"sacct -X -n -P -j {','.join(jids[i:i + 200])} -o JobID,State,Elapsed,NodeList")
        for l in out.strip().splitlines():
            j, st, el, node = (l.split("|") + ["", "", ""])[:4]
            res[j] = (st.split()[0] if st else "?", el, node)
    return res


def pull(batch, dst):
    Path(dst).mkdir(parents=True, exist_ok=True)
    g = G()
    g.retry(g.sh, ["rsync", "-e", g.RSYNC_E, "-a", f"{host()}:{R}/runs/{batch}/", f"{dst}/"], timeout=900)


def secs(el):
    return G()._secs(el) if el else 0
