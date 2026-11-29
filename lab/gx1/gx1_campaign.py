"""GX1 run plan (docs/research/2026-11-29-gx1-protocol.md): task lines for lab/gx1/galvani (GS1-G's lane format
"name kind topology_seed optimizer_seed budget_s [flags...]").

    python lab/gx1/gx1_campaign.py plan OUTDIR                 # smoke.txt, cal.txt, r4.txt
    python lab/gx1/gx1_campaign.py pe OUTDIR LAMBDA            # r4-pe.txt, once lambda is fixed on R3 dev
Kinds: ct1 = lab/ct1/runner.py unchanged (C58 draw 1 is exactly GS1's g40c58 line); gx1 = lab/gx1/gx1_runner.py.
BASE draw 1 is not run: it is GS1-G's global40 (same source, venv, seeds, cluster; protocol). Every case gets two
draws per arm; draw 2 changes the S2fTX and racing seeds (gx1_pe.draw_seed).
"""
import sys
from pathlib import Path

G40 = "--policy global --global-frac 0.40 --threshold -0.3 --steered frozen/steered-r14.py"
C58 = "--policy global --global-frac 0.40 --threshold -9 --steered frozen/steered-r14.py"
R4 = [("r4-c1", 23618854, 506450585), ("r4-c2", 1163171564, 1143438682), ("r4-c3", 872225868, 1771295559),
      ("r4-c4", 1213347751, 1730164762), ("r4-c5", 18242685, 846678775), ("r4-c6", 625039343, 2038019432),
      ("r4-c7", 837922359, 1088877625), ("r4-c8", 754262408, 290896286), ("r4-c9", 611496581, 60845822),
      ("r4-c10", 1982520823, 677695510)]
R3_CAL = [("r3-c1", 98591154, 1791403674), ("r3-c2", 650941223, 887131975), ("r3-c3", 1211049875, 1078728795),
          ("r3-c4", 1363760596, 1142570359)]
R3_SMOKE = ("r3-c5", 1795982962, 398006495)
CAL_LAMBDAS = (0.01, 0.03, 0.1)
BUDGET = 14400
ARMS = ("base", "c58", "pe", "split")


def arm_line(arm, draw, case, lam=None, budget=BUDGET, tag=""):
    name, t, o = case
    n = f"{arm}{tag}-d{draw}-{name}"
    if arm == "c58" and draw == 1:
        return f"{n} ct1 {t} {o} {budget} {C58}"
    extra = {"base": "", "c58": "", "split": " --split", "pe": f" --pe-lambda {lam}"}[arm]
    flags = C58 if arm == "c58" else G40
    return f"{n} gx1 {t} {o} {budget} --draw {draw}{extra} {flags}"


def plan_lines():
    s = R3_SMOKE
    smoke = [arm_line("c58", 1, s, budget=1080), arm_line("base", 2, s, budget=1080),
             arm_line("pe", 1, s, lam=0.03, budget=1800), arm_line("split", 2, s, budget=2400)]
    cal = [arm_line("pe", 1, c, lam=lam, tag=f"cal{lam:g}") for c in R3_CAL for lam in CAL_LAMBDAS]
    r4 = []
    for draw in (1, 2):
        for c in R4:
            for arm in ("c58", "split", "base"):
                if arm == "base" and draw == 1:
                    continue  # GS1-G global40
                r4.append(arm_line(arm, draw, c))
    return dict(smoke=smoke, cal=cal, r4=r4)


def pe_lines(lam):
    return [arm_line("pe", d, c, lam=lam) for d in (1, 2) for c in R4]


def main(argv):
    out = Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    files = plan_lines() if argv[0] == "plan" else {"r4-pe": pe_lines(float(argv[2]))}
    for k, lines in files.items():
        p = out / f"{k}.txt"
        if p.exists() and p.read_text() != "\n".join(lines) + "\n":
            raise SystemExit(f"{p} exists with different content")
        p.write_text("\n".join(lines) + "\n")
        print(p, len(lines))


if __name__ == "__main__":
    main(sys.argv[1:])
