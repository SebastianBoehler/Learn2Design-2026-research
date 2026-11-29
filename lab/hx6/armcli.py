"""The `lab` command inside an HX6 arm's worktree (bin/lab there runs `python -m lab.hx6.armcli`).

Full arms (A, B, B') get the whole toolkit, with study guards: runs only on the arm's cluster, only screen-stage
runs at the screen budget (seed 1) or short smoke runs, inside the open round's quota, no recorder, no confirm (the
parent runs the final confirmation), no deploy/route and no `atlas build` (it would ingest other arms' runs). The
plain arm (C) is routed to lab.hx6.plain. Every call is logged to <namespace>/_hx6/calls.jsonl.
"""
import argparse
import os
import sys
from pathlib import Path

from . import quota as Q
from . import study as S


def env_arm():
    """(arm dict, namespace) from the wrapper's environment; refuses when the environment is not an HX6 arm's."""
    name = os.environ.get("HX6_ARM")
    if not name:
        raise SystemExit("HX6: HX6_ARM is not set; use this worktree's bin/lab")
    a = S.arm(name)
    ns = Path(os.environ.get("LAB_DATA", ""))
    if ns.resolve() != S.namespace(name, S.ROOT).resolve():
        raise SystemExit(f"HX6: LAB_DATA {ns} is not arm {name}'s namespace {S.namespace(name, S.ROOT)}")
    return a, ns


def _submit_args(argv):
    p = argparse.ArgumentParser(add_help=False)
    for k in ("--stage", "--cases", "--seeds", "--budget", "--cluster", "--recorder", "--method", "--kind", "--flags"):
        p.add_argument(k)
    p.add_argument("--dry-run", action="store_true")
    a, _ = p.parse_known_args(argv)
    return a


def guard_submit(a, ns, argv):
    """Checks a `run submit` against the study rules; returns argv with the arm's cluster pinned."""
    s = _submit_args(argv)
    if (s.stage or "screen") != "screen":
        raise SystemExit("HX6: only the screen stage runs inside the study (the parent confirms nominated ideas)")
    if s.recorder == "on":
        raise SystemExit("HX6: the evaluation recorder stays off (the BASE controls are unrecorded)")
    if s.cluster and s.cluster != a["cluster"]:
        raise SystemExit(f"HX6: this arm runs on {a['cluster']} only (paired controls never cross clusters)")
    seeds = [int(x) for x in s.seeds.split(",")] if s.seeds else list(S.QUOTA["seeds"])
    if seeds != list(S.QUOTA["seeds"]):
        raise SystemExit(f"HX6: optimizer seeds {S.QUOTA['seeds']} only (the controls exist for those)")
    budget = int(s.budget or S.QUOTA["screen_budget"])
    from lab.agentkit import runs as RU  # reads the arm's LAB_DATA / LAB_CONFIG
    n = len(RU.plan("screen", s.cases.split(",") if s.cases else None, seeds))
    if not s.dry_run:
        Q.check(ns, n, budget)
    return argv if s.cluster else [*argv, "--cluster", a["cluster"]]


def words(argv):
    """Command words: argv without the global --json / --author options (accepted anywhere, as in lab.agentkit)."""
    out, skip = [], False
    for x in argv:
        if skip:
            skip = False
            continue
        if x == "--author":
            skip = True
            continue
        if x == "--json" or x.startswith("--author="):
            continue
        out.append(x)
    return out


def blocked(argv, rules):
    w = words(argv)
    return any(w[:len(r)] == r for r in rules)


def front(argv, a, ns):
    """Study commands answered here (whoami, quota); True when handled."""
    w = words(argv)[:1]
    if w == ["whoami"]:
        print(f"HX6 arm {a['name']} ({a['kind']}); namespace {ns}; cluster {a['cluster']}; {Q.text(ns)}")
        return True
    if w == ["quota"]:
        print(Q.text(ns))
        return True
    return False


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    a, ns = env_arm()
    cur = Q.current(ns)
    row = dict(t=S.now(), argv=argv, round=cur[0] if cur else None)
    try:
        _main(argv, a, ns)
    except SystemExit as e:
        if isinstance(e.code, str) and e.code.startswith("HX6"):
            row.update(refused=e.code[:300])
        raise
    finally:
        S.append_jsonl(S.control(ns) / "calls.jsonl", row)


def _main(argv, a, ns):
    if front(argv, a, ns):
        return
    if not a["microscope"]:
        from . import plain
        return plain.main(argv, a, ns)
    if blocked(argv, S.CFG["blocked_full"]):
        raise SystemExit("HX6: this command is not available inside the study (see HX6-BRIEF.md)")
    if words(argv)[:2] == ["run", "submit"]:
        argv = guard_submit(a, ns, argv)
    from lab.agentkit.__main__ import main as lab_main
    lab_main(argv)


if __name__ == "__main__":
    main()
