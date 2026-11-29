"""Leonardo and Ferranti backends: the same interface as cluster.py (Galvani) for the clusters in project.json
`clusters`. Every job goes through lab/agentkit/slurm/submit.sh with the cluster's cluster.env (held submit, nonce,
no-clobber ledger, scontrol verification, release of that job only; docs/operations/mlcloud.md). The engine trees
(fused2, dff) are byte copies of GS1-G's executed Galvani tree and the venv must reproduce GS1-G's pip freeze;
`identity` checks both against the hashes frozen in project.json. Only recorded job IDs are queried or pulled;
counting our jobs is the only user-wide query and it never acts on a job.
"""
import hashlib
import json
import re
import subprocess
import time
from pathlib import Path

from . import guard
from . import paths as P

TREE = "find . -type f ! -path '*__pycache__*' | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -c1-64"


def secs(el):
    """Slurm elapsed '[D-]HH:MM:SS' or 'MM:SS' -> seconds."""
    if not el:
        return 0
    d, _, hms = el.rpartition("-")
    parts = [int(x) for x in hms.split(":")]
    while len(parts) < 3:
        parts.insert(0, 0)
    return int(d or 0) * 86400 + parts[0] * 3600 + parts[1] * 60 + parts[2]


class Remote:
    def __init__(self, name, cfg=None, tries=3):
        self.name, self.cfg = name, cfg or P.CLUSTERS[name]
        self.R, self.tries = self.cfg["remote_root"], tries
        self.host, self.opts = self.cfg["ssh"][0], self.cfg["ssh"][1:]
        if name == "leonardo":
            guard.leonardo_account(self.cfg["account"])

    # --- transport --------------------------------------------------------------------------------------------------
    def _run(self, cmd, timeout, tries=None):
        tries = tries or self.tries
        for i in range(tries):
            try:
                p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
                if p.returncode == 0:
                    return p.stdout
                err = f"{cmd[:1]} {self.name}: exit {p.returncode} {p.stderr[-600:]}"
            except subprocess.TimeoutExpired:
                err = f"{self.name}: timeout"
            if i == tries - 1:
                raise RuntimeError(err)
            time.sleep(15 * (i + 1))

    def ssh(self, cmd, timeout=180, tries=None):
        return self._run(["ssh", *self.opts, self.host, cmd], timeout, tries)

    def rsync(self, *a, timeout=900):
        e = "ssh " + " ".join(self.opts)
        return self._run(["rsync", "-e", e, "-a", "--checksum", "--chmod=go-rwx", *map(str, a)], timeout)

    # --- deployment and identity ------------------------------------------------------------------------------------
    def local_sources(self):
        return dict(self.cfg["deploy"])

    def setup(self):
        """Own root with private modes; the executed sources from this checkout. The engine trees and venv are
        copied separately (byte copies of GS1-G's) and checked by identity()."""
        dirs = sorted({str(Path(k).parent) for k in self.cfg["deploy"]})
        self.ssh(f"umask 077; mkdir -p -m 700 {self.R} " + " ".join(f"{self.R}/{d}" for d in dirs)
                 + f" {self.R}/methods {self.R}/runs {self.R}/slurm")
        for rel, src in self.local_sources().items():
            self.rsync(src, f"{self.host}:{self.R}/{rel}")

    def identity(self, write=True):
        loc = {k: hashlib.sha256(Path(v).read_bytes()).hexdigest() for k, v in self.local_sources().items()}
        out = self.ssh(f"cd {self.R} && sha256sum {' '.join(loc)}")
        rem = {l.split()[1]: l.split()[0] for l in out.splitlines() if l.strip()}
        trees = {d: self.ssh(f"cd {self.R}/{d} && {TREE}").strip() for d in P.CLUSTER_REF.get("engine_trees", {})}
        mod = f"module load {self.cfg['python_module']} >/dev/null 2>&1; " if self.cfg.get("python_module") else ""
        freeze = self.ssh(f"{mod}{self.cfg['python']} -m pip freeze 2>/dev/null | sha256sum | cut -c1-64").strip()
        ref = P.CLUSTER_REF
        gal = json.loads((P.DATA / "galvani-source-identity.json").read_text())["local"] \
            if (P.DATA / "galvani-source-identity.json").exists() else {}
        shared = sorted(k for k in loc if k in gal and not k.startswith("src/lab/"))  # controller/job are per cluster
        rec = dict(cluster=self.name, checked_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), local=loc,
                   remote=rem, differences=sorted(k for k in loc if loc[k] != rem.get(k)), trees=trees,
                   trees_equal_gs1g=bool(trees) and all(trees[d] == ref["engine_trees"][d] for d in trees),
                   venv_freeze_sha256=freeze, venv_equal_gs1g=freeze == ref.get("venv_freeze_sha256"),
                   galvani_compared=shared, same_as_galvani=bool(shared) and all(loc[k] == gal[k] for k in shared),
                   same_as_hx5=False, gpu=self.cfg["gpu"])
        rec["source_id"] = hashlib.sha256(json.dumps([rem, trees, freeze], sort_keys=True).encode()).hexdigest()[:16]
        if write:
            P.DATA.mkdir(parents=True, exist_ok=True)
            (P.DATA / f"{self.name}-source-identity.json").write_text(json.dumps(rec, indent=1))
        return rec

    def problems(self, rec):
        """Reasons this cluster may not run lab jobs now (empty list = fine)."""
        out = [f"sources differ: {rec['differences']}"] if rec["differences"] else []
        if not rec["trees_equal_gs1g"]:
            out.append(f"engine trees differ from GS1-G: {rec['trees']}")
        if not rec["venv_equal_gs1g"]:
            out.append(f"venv pip freeze {rec['venv_freeze_sha256'][:12]} != GS1-G's")
        return out

    # --- scheduler --------------------------------------------------------------------------------------------------
    def ours(self):
        """(running, pending, names) of all our jobs on this cluster (every campaign). Read-only."""
        out = self.ssh("squeue -u $USER -h -o '%T %j'")
        rows = [l.split(None, 1) for l in out.splitlines() if l.strip()]
        return (sum(r[0] == "RUNNING" for r in rows), sum(r[0] == "PENDING" for r in rows),
                [r[1] for r in rows if len(r) > 1])

    def stage_method(self, rel, src):
        self.ssh(f"umask 077; mkdir -p -m 700 {self.R}/methods")
        self.rsync(src, f"{self.host}:{self.R}/{rel}")

    def ctl(self):
        env = Path(self.cfg["deploy"]["src/lab/cluster.env"]).read_text()
        return re.search(r"^CTL=(\S+)$", env, re.M).group(1)

    def ledger(self, task):
        """The controller's identity ledger of one task (dict) or None (reconciles a submit whose reply was lost)."""
        out = self.ssh(f"cat {self.ctl()}/ledger/{task}.json 2>/dev/null || true")
        return json.loads(out) if out.strip().startswith("{") else None

    def submit(self, task, name, kind, method_rel, topo, oseed, budget, batch, wall, flags=""):
        """One attempt, never retried: a lost reply is reconciled from the ledger by the caller."""
        out = self.ssh(f"bash {self.R}/src/lab/submit.sh {task} {name} {kind} {method_rel} {topo} {oseed} {budget} "
                       f"{self.R}/runs/{batch} {wall} {flags}".rstrip(), timeout=240, tries=1)
        jid, msha = out.strip().splitlines()[-1].split()
        if not jid.isdigit():
            raise RuntimeError(out)
        return jid, msha

    def states(self, jids):
        res = {}
        for i in range(0, len(jids), 200):
            out = self.ssh(f"sacct -X -n -P -j {','.join(jids[i:i + 200])} -o JobID,State,Elapsed,NodeList")
            for l in out.strip().splitlines():
                j, st, el, node = (l.split("|") + ["", "", ""])[:4]
                res[j] = (st.split()[0] if st else "?", el, node)
        return res

    def pull(self, batch, dst):
        Path(dst).mkdir(parents=True, exist_ok=True)
        self._run(["rsync", "-e", "ssh " + " ".join(self.opts), "-a", f"{self.host}:{self.R}/runs/{batch}/",
                   f"{dst}/"], 900)

    def secs(self, el):
        return secs(el)
