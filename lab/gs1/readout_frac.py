"""GS1 fraction-curve readout (docs/research/2026-12-03-lm1-protocol.md, Additions): global60 and global25 against
GS1-G's global40 and ctl, plus fresh-start count 1024 and 0 at global40 (default 256) on the same Round 4 cases, same cluster and venv. Best feasible loss at 15/30/60/120/240 min;
paired differences with bootstrap 95 % CI over the cases that have all compared runs (lab/gs1/readout.py helpers).
One draw per arm and case (~0.06-0.1 per-case noise). Partial while lanes run: reports whichever cases finished.

    .venv/bin/python lab/gs1/readout_frac.py   # prints; writes data/gs1-20261128/readout-frac.txt
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("gs1_readout", Path(__file__).resolve().parent / "readout.py")
RO = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(RO)

FRAC, G = RO.DATA / "raw/galvani-frac", RO.DATA / "raw/galvani-g-gs1g"
R4 = [f"r4-c{i}" for i in range(1, 11)]
SRC = {"global25": FRAC, "global40": G, "global60": FRAC, "fresh1024": FRAC, "fresh0": FRAC, "ctl": G}
PAIRS = [("global60", "global40"), ("global25", "global40"), ("global60", "global25"),
         ("global60", "ctl"), ("global25", "ctl"), ("global40", "ctl"),
         ("fresh1024", "global40"), ("fresh0", "global40"), ("fresh1024", "fresh0")]


def main():
    curves = {c: {} for c in R4}
    for c in R4:
        for arm, root in SRC.items():
            r, _ = RO.s2_result(root / f"{arm}-{c}" / "result.json")
            if r is not None:
                curves[c][arm] = r["curve"]
    out = []
    for m in RO.MARKS:
        out.append(f"-- {m // 60} min")
        for arm in SRC:
            v = [RO.at(curves[c][arm], m) if arm in curves[c] else None for c in R4]
            out.append(f"   {arm:9s} " + " ".join("   .  " if x is None else f"{x:+.3f}" for x in v))
        for a, b in PAIRS:
            cs = [c for c in R4 if a in curves[c] and b in curves[c]
                  and RO.at(curves[c][a], m) is not None and RO.at(curves[c][b], m) is not None]
            if not cs:
                continue
            d = [RO.at(curves[c][a], m) - RO.at(curves[c][b], m) for c in cs]
            mu, lo, hi = RO.boot(d)
            out.append(f"   {a} - {b}: {mu:+.3f} (CI {lo:+.3f} to {hi:+.3f}), {a} deeper {sum(x < 0 for x in d)}/{len(d)}"
                       f"  [{' '.join(f'{x:+.2f}' for x in d)}]")
    txt = "\n".join(out)
    (RO.DATA / "readout-frac.txt").write_text(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main()
