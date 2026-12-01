"""Keep the DX1 Leonardo debug chains fed (docs/research/2026-11-30-dx1-protocol.md): every 5 min, each chain whose
newest job has started gets one follow-up (afterany) on the same jobs file, so two jobs per chain are queued.
    .venv/bin/python lab/dx1/feed.py A:plan/dbg/dbg16.txt B:plan/dbg/dbg16b.txt [--until 2026-12-02T16:00]"""
import sys, time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import campaign as C  # noqa: E402


def main():
    args = sys.argv[1:]
    if "--until" in args:
        args = args[:args.index("--until")] + args[args.index("--until") + 2:]
    chains = dict(a.split(":", 1) for a in args if ":" in a)
    until = datetime.fromisoformat(sys.argv[sys.argv.index("--until") + 1]) if "--until" in sys.argv else None
    while until is None or datetime.now() < until:
        try:
            rec, st = C.states()
            for ch, jf in chains.items():
                jobs = [j for j in rec["jobs"] if j["cluster"] == "leonardo" and j["batch"].startswith(ch) and j["batch"][len(ch):].isdigit()]
                last = jobs[-1]
                s = st.get(("leonardo", last["id"]), ["PENDING"])[0]
                if not s.startswith("PENDING"):
                    n = len(jobs) + 1
                    C.submit("leonardo", f"{ch}{n}", str(C.DATA / jf), 16, "00:30:00", True, dep=last["id"])
        except Exception as e:  # transport hiccups: try again next round
            print("feed error", str(e)[:200], flush=True)
        time.sleep(300)


if __name__ == "__main__":
    main()
