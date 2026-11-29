"""HX6 study constants (study.json) and per-arm locations. Imported by the arm CLIs, so it must not import the lab
toolkit's paths module (that reads the arm's LAB_DATA/LAB_CONFIG at import)."""
import json
import os
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CFG = json.loads((HERE / "study.json").read_text())
ARMS = CFG["arms"]
KINDS = CFG["arm_kinds"]
QUOTA = CFG["quota"]
SEED_PREFIX = "seed-"  # BASE batches copied into an arm namespace at setup (not the arm's own GPU use)


def now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def arm(name):
    if name not in ARMS:
        raise SystemExit(f"unknown HX6 arm {name}; known: {', '.join(ARMS)}")
    a = dict(ARMS[name], name=name)
    a.update(KINDS[a["kind"]])
    return a


def worktree_root():
    return Path(os.path.expanduser(os.environ.get("HX6_WORKTREE_ROOT", CFG["worktree_root"])))


def worktree(name):
    return worktree_root() / name


def namespace(name, wt=None):
    """The arm's lab data dir (LAB_DATA) inside its worktree; `_hx6/` in it holds the round control files."""
    return Path(wt or worktree(name)) / "hx6-lab"


def control(ns):
    return Path(ns) / "_hx6"


def archive(name):
    return ROOT / CFG["archive_dir"] / name


def batch_prefix(name):
    return f"hx6{name}."


def read_jsonl(p):
    p = Path(p)
    if not p.exists():
        return []
    return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]


def append_jsonl(p, rec):
    import fcntl
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.write(json.dumps(rec, sort_keys=True) + "\n")
        fcntl.flock(fh, fcntl.LOCK_UN)
