"""Locations, case sets and guardrail constants of the lab toolkit, all read from one project config
(lab/agentkit/project.json, or $LAB_CONFIG). Everything repository-specific lives there; the code is generic.
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONFIG_FILE = Path(os.environ.get("LAB_CONFIG", Path(__file__).with_name("project.json")))
CFG = json.loads(CONFIG_FILE.read_text())


def _p(rel):
    return ROOT / rel


F2 = _p(CFG["engine_dir"])
DATA = Path(os.environ.get("LAB_DATA", _p(CFG["data_dir"])))
CAMPAIGN_DATA = _p(CFG["campaign_data"])
IDEAS = DATA / "ideas.jsonl"
RUNS = DATA / "runs.jsonl"
QUEUE = DATA / "queue.jsonl"
FAMILIES = DATA / "families.jsonl"
LIT = DATA / "lit.jsonl"
RAW = DATA / "raw"
LEDGER = DATA / "gpu_ledger_galvani.json"
BOUNDS = DATA / "bounds"
DIAG = DATA / "diag"

OFFICIAL = _p(CFG["official_dir"])
CASE_SETS = {k: _p(v) for k, v in CFG["case_sets"].items()}
BASE = CFG["base"]
BASE_METHOD = _p(BASE["method"])
BASE_SHA = BASE["sha256"]
NOISE = dict(CFG["noise"], null_dir=_p(CFG["noise"]["null_dir"]))
GAP = dict(CFG["gap"], our_arms_dir=_p(CFG["gap"]["our_arms_dir"]))

# --- guardrails -------------------------------------------------------------------------------------------------
GAL = CFG["galvani"]
GALVANI_CAP = GAL["running_cap_all_campaigns"]  # our RUNNING Galvani jobs across every campaign
LAB_MAX = int(os.environ.get("LAB_MAX_JOBS", GAL["lab_max_inflight"]))  # this toolkit's pending-or-running share
LEONARDO_ACCOUNT = CFG["leonardo"]["account"]
FORBIDDEN_ACCOUNTS = tuple(CFG["leonardo"]["forbidden_accounts"])
PROTECTED = tuple(CFG["protected_job_fragments"])  # job-name fragments we never submit, query or touch
JOB_PREFIX = GAL["job_prefix"]
BATCH_PREFIX = CFG.get("batch_prefix", "")  # namespaces sharing a remote root (HX6 arms) keep batch names apart
MAX_CONFIRMS_PER_IDEA = CFG["max_confirms_per_idea"]
REMOTE = GAL["remote_root"]
GS1G = GAL["engine_source_root"]
IDENTITY_REF = _p(GAL["source_identity_reference"])
DEPLOY = {k: _p(v) for k, v in GAL["deploy"].items()}  # remote path -> local file
ENGINE_TREES = tuple(GAL["engine_trees"])  # copied cluster-side from the engine source root
_CL = CFG.get("clusters", {})
CLUSTERS = {k: dict(v, deploy={r: _p(f) for r, f in v["deploy"].items()}) for k, v in _CL.items()
            if isinstance(v, dict) and "remote_root" in v}  # extra clusters (lab/agentkit/remote.py)
CLUSTER_REF = _CL.get("reference", {})  # GS1-G engine tree and venv hashes every cluster must reproduce
ALL_CLUSTERS = ("galvani", *sorted(CLUSTERS))
ROUTES = DATA / "routes.jsonl"  # batch -> cluster (latest row wins)
WITHDRAWN = DATA / "withdrawn.jsonl"  # local-queue rows taken out (re-planned on another cluster)

# --- stages -----------------------------------------------------------------------------------------------------
STAGES = {k: dict(v, seeds=tuple(v["seeds"])) for k, v in CFG["stages"].items()}
CHECKPOINTS = tuple(CFG["checkpoints_s"])  # official 15 min, 1 h, 4 h


def _cases_json(p):
    return [(c["case"], int(c["topology_seed"])) for c in json.loads(p.read_text())["cases"]]


def official_cases(name):
    """A text case set "<index> <topology seed> <optimizer seed>" per line -> [(f"{name}-c<index>", t, o)]."""
    rows = [l.split() for l in CASE_SETS[name].read_text().splitlines() if l.strip()]
    return [(f"{name}-c{r[0]}", int(r[1]), int(r[2])) for r in rows]


def runs_for(stage, seeds=None):
    """[(key, case, topology seed, optimizer seed)] for a stage. Keys are "<case>-s<seed>" as in HX5."""
    st = STAGES[stage]
    if st["seeds"] == ("official",):  # explicit seeds replace the official optimizer seed (seed-spread runs)
        return [(f"{c}-s{o}", c, t, o) for c, t, off in official_cases(st["cases"]) for o in (seeds or (off,))]
    src = CASE_SETS[st["cases"]]
    return [(f"{c}-s{o}", c, t, o) for c, t in _cases_json(src) for o in (seeds or st["seeds"])]


def read_jsonl(p):
    p = Path(p)
    if not p.exists():
        return []
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def append_jsonl(p, rec):
    """Append one row under an exclusive lock (several agents may write at once)."""
    import fcntl
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.write(json.dumps(rec, sort_keys=True) + "\n")
        fcntl.flock(fh, fcntl.LOCK_UN)
