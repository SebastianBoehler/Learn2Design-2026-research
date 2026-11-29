"""HX6 parent commands (docs/research/2026-11-30-hx6-protocol.md, lab/hx6/README.md).

    python -m lab.hx6 setup <arm> [--commit C]
    python -m lab.hx6 open <arm>          # prints the round message to send
    python -m lab.hx6 check <arm>         # prints DONE-READY or a continue message
    python -m lab.hx6 probe <arm>         # prints the probe message to send
    python -m lab.hx6 close <arm> [--transcript F ...] [--force]
    python -m lab.hx6 selfedit <arm>      # self-edit message (selfedit arms only, between rounds)
    python -m lab.hx6 status
    python -m lab.hx6 transcript <file>   # context/compaction summary of one session file
    python -m lab.hx6 analyze             # per-arm tables and contrasts from the archived round records
"""
import argparse
import json

from . import study as S


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m lab.hx6")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("setup")
    s.add_argument("arm")
    s.add_argument("--commit", default="HEAD")
    for c in ("open", "check", "probe", "selfedit"):
        sub.add_parser(c).add_argument("arm")
    c = sub.add_parser("close")
    c.add_argument("arm")
    c.add_argument("--transcript", nargs="*")
    c.add_argument("--force", action="store_true")
    sub.add_parser("status")
    sub.add_parser("transcript").add_argument("file")
    sub.add_parser("analyze")
    a = ap.parse_args(argv)
    if a.cmd == "setup":
        from .setup_arm import setup
        print(json.dumps(setup(a.arm, a.commit), indent=1))
    elif a.cmd == "open":
        from .rounds import open_round
        rnd, msg = open_round(a.arm)
        print(msg)
    elif a.cmd == "check":
        from . import briefs as BR
        from . import quota as Q
        from .rounds import check
        why = check(a.arm)
        cur = Q.current(S.namespace(a.arm))
        print("DONE-READY" if not why else BR.continue_message(a.arm, cur[0] if cur else 0, "; ".join(why)))
    elif a.cmd == "probe":
        from .rounds import probe
        print(probe(a.arm))
    elif a.cmd == "selfedit":
        from . import briefs as BR
        from . import quota as Q
        if not S.arm(a.arm)["self_edit"]:
            raise SystemExit(f"{a.arm} is not a self-edit arm")
        print(BR.selfedit_message(a.arm, Q.last_closed(S.namespace(a.arm))))
    elif a.cmd == "close":
        from .rounds import close
        out, rec = close(a.arm, a.transcript, a.force)
        p = rec["probe"]
        print(f"{out}: best d300 {rec['best_d300']}, runs {rec['n_runs']}, GPU-h {rec['gpu_h']}, probe lessons "
              f"{p.get('lesson_frac')}, history {p.get('history_frac')}, tools in probe {p.get('used_tools')}, "
              f"audit hits {len(rec['audit'])}")
    elif a.cmd == "status":
        from . import quota as Q
        for n in S.ARMS:
            ns = S.namespace(n)
            if (S.control(ns) / "setup.json").exists():
                print(f"{n}: {Q.text(ns)}")
            else:
                print(f"{n}: not set up")
    elif a.cmd == "transcript":
        from . import transcript as T
        print(json.dumps(T.summary(T.parse(a.file)), indent=1))
    elif a.cmd == "analyze":
        from .analysis import run, text
        print(text(run()))


if __name__ == "__main__":
    main()
