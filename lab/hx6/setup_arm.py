"""Create an HX6 arm: a detached git worktree at the protocol commit, its lab namespace, arm config, seeded BASE
controls, brief, skill, `bin/lab` wrapper and Claude Code settings. The plain arm's worktree loses the microscope
modules; every arm's worktree loses the HX6 protocol, probe key and analysis code.

    python -m lab.hx6 setup <arm> [--commit C]      (parent only; no cluster action)
"""
import hashlib
import json
import os
import shutil
import subprocess
from pathlib import Path

from . import briefs as BR
from . import study as S

DATA_REL = ".journal/day-review-20261011/fused2/data/lab"


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).is_file() else None


def make_worktree(wt, commit):
    if wt.exists():
        raise SystemExit(f"{wt} exists; an arm is set up once")
    wt.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "worktree", "add", "--detach", str(wt), commit], cwd=S.ROOT, check=True)


def _rm(p):
    if p.is_symlink() or p.is_file():
        p.unlink()
    elif p.is_dir():
        shutil.rmtree(p)


def arm_config(wt, a):
    cfg = json.loads((wt / "lab/agentkit/project.json").read_text())
    cfg["batch_prefix"] = S.batch_prefix(a["name"])
    cfg["galvani"]["lab_max_inflight"] = a["cap"] if a["cluster"] == "galvani" else 0
    for k, v in cfg.get("clusters", {}).items():
        if isinstance(v, dict) and "lab_max_inflight" in v:
            v["lab_max_inflight"] = a["cap"] if a["cluster"] == k else 0
    cfg["recorder"]["default"] = False
    cfg["_hx6"] = dict(arm=a["name"], cluster=a["cluster"], cap=a["cap"])
    return cfg


def seed_base(wt, ns, cluster):
    """Copy the cluster's BASE screen batches (rows + raw) into the namespace as seed-<batch>."""
    src = wt / DATA_REL
    seeded = []
    for b in S.CFG["seed_base_batches"].get(cluster, []):
        new = S.SEED_PREFIX + b
        for f in ("queue.jsonl", "runs.jsonl"):
            for r in S.read_jsonl(src / f):
                if r["batch"] == b:
                    S.append_jsonl(ns / f, dict(r, batch=new))
        shutil.copytree(src / "raw" / b, ns / "raw" / new)
        seeded.append(new)
    for f in src.glob("*-source-identity.json"):
        shutil.copy2(f, ns / f.name)
    return seeded


def wrapper(a):
    return f"""#!/bin/sh
# HX6 arm {a['name']}: the lab toolkit with this arm's namespace and study guards (lab/hx6/armcli.py).
ROOT=$(cd "$(dirname "$0")/.." && pwd)
export HX6_ARM={a['name']} LAB_DATA="$ROOT/hx6-lab" LAB_CONFIG="$ROOT/hx6-lab/_hx6/project.json"
export LAB_AUTHOR="hx6-{a['name']} claude-code {S.CFG['model']}"
PYTHONPATH="$ROOT${{PYTHONPATH:+:$PYTHONPATH}}" exec "$ROOT/.venv/bin/python" -m lab.hx6.armcli "$@"
"""


def settings(wt, a):
    others = [S.worktree(n) for n in S.ARMS if n != a["name"]]
    deny = []
    for p in [S.ROOT, *others]:
        for tool in ("Read", "Edit", "Write", "Glob", "Grep"):
            deny.append(f"{tool}(/{p}/**)")
    ctl = ["hx6-lab/_hx6/**", "bin/lab", ".claude/settings.local.json", "hx6-lab/queue.jsonl", "hx6-lab/runs.jsonl"]
    if not a["self_edit"]:
        ctl += ["HX6-BRIEF.md", ".claude/skills/**"]
    for p in ctl:
        deny += [f"Edit(/{wt}/{p})", f"Write(/{wt}/{p})"]
    deny += ["Bash(git:*)", "Bash(ssh:*)", "Bash(scp:*)", "Bash(rsync:*)", "Bash(sbatch:*)", "Bash(scancel:*)",
             "Bash(srun:*)", "Bash(python -m lab.agentkit:*)", "Bash(.venv/bin/python -m lab.agentkit:*)",
             "Agent", "Task", "mcp__t3-code__delegate_task", "mcp__t3-code__t3_thread_launch",
             "mcp__t3-code__create_threads", "mcp__t3-code__t3_thread_send", "mcp__t3-code__schedule_task"]
    env = {"PATH": f"{wt}/bin:{os.environ.get('PATH', '/usr/bin:/bin')}", "HX6_ARM": a["name"],
           "LAB_DATA": f"{wt}/hx6-lab", "LAB_CONFIG": f"{wt}/hx6-lab/_hx6/project.json",
           "CLAUDE_CODE_AUTO_COMPACT_WINDOW": str(S.setting(a["name"], "compaction_window_tokens"))}
    return {"model": S.CFG["model"], "env": env, "permissions": {"deny": deny}}


def setup(name, commit="HEAD", git=True, wt=None, atlas_src=None):
    a = S.arm(name)
    wt = Path(wt or S.worktree(name))
    commit = subprocess.run(["git", "rev-parse", commit], cwd=S.ROOT, capture_output=True, text=True,
                            check=True).stdout.strip() if git else commit
    if git:
        make_worktree(wt, commit)
    removed = []
    for rel in S.CFG["all_remove"] + (S.CFG["plain_remove"] if not a["microscope"] else []):
        if (wt / rel).exists() or (wt / rel).is_symlink():
            _rm(wt / rel)
            removed.append(rel)
    if not (wt / ".venv").exists():
        (wt / ".venv").symlink_to(S.ROOT / ".venv")
    ns = S.namespace(name, wt)
    for d in ("methods", "_hx6", "raw"):
        (ns / d).mkdir(parents=True, exist_ok=True)
    (S.control(ns) / "project.json").write_text(json.dumps(arm_config(wt, a), indent=1))
    seeded = seed_base(wt, ns, a["cluster"])
    atlas = atlas_src or S.ROOT / DATA_REL / "atlas"  # untracked: snapshot of the main checkout's pre-study atlas
    if a["microscope"] and (atlas / "atlas.sqlite").exists():
        (ns / "atlas").mkdir(exist_ok=True)
        for f in ("atlas.sqlite", "manifest.json", "topologies.jsonl", "physics.jsonl"):
            if (atlas / f).exists():
                shutil.copy2(atlas / f, ns / "atlas" / f)
    own = dict(S.CFG, arms={name: S.ARMS[name]}, arm_kinds={a["kind"]: S.KINDS[a["kind"]]})
    for k in ("all_remove", "plain_remove", "seed_base_batches", "archive_dir", "worktree_root"):
        own.pop(k, None)
    (wt / "lab/hx6/study.json").write_text(json.dumps(own, indent=1))  # the arm sees only its own entry
    (wt / "HX6-BRIEF.md").write_text(BR.brief(name))
    if not a["microscope"]:
        (wt / ".claude/skills/l2d-research").mkdir(parents=True, exist_ok=True)
        (wt / ".claude/skills/l2d-research/SKILL.md").write_text(BR.PLAIN_SKILL)
    lab = wt / "bin" / "lab"
    lab.parent.mkdir(exist_ok=True)
    _rm(lab)
    lab.write_text(wrapper(a))
    lab.chmod(0o755)
    (wt / ".claude").mkdir(exist_ok=True)
    (wt / ".claude/settings.local.json").write_text(json.dumps(settings(wt, a), indent=1))
    man = dict(arm=name, kind=a["kind"], cluster=a["cluster"], cap=a["cap"], commit=commit, worktree=str(wt),
               removed=removed, seeded=seeded, t=S.now(), study_sha256=sha(S.HERE / "study.json"),
               config_sha256=sha(S.control(ns) / "project.json"), brief_sha256=sha(wt / "HX6-BRIEF.md"),
               skill_sha256=sha(wt / ".claude/skills/l2d-research/SKILL.md"),
               atlas_sha256=sha(ns / "atlas" / "atlas.sqlite"))
    (S.control(ns) / "setup.json").write_text(json.dumps(man, indent=1))
    return man
