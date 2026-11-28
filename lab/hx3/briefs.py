"""HX3 worker briefs: four variants built from sections of the frozen HX1 brief (lab/hx1/task.py, never edited) plus
HX3 sections. The variant is the factor under test (docs/research/2026-11-28-hx3-protocol.md).

  V4 neutral : HX1 problem (leader and our-method numbers removed), related work, interface, answer format; score
               paragraph for 10 min x 8 topologies. No global-search and no physics content.
  V1 global  : V4 + GLOBAL (global search is the goal; CT1 and rep2-long evidence) + both code bases.
  V2 physics : V1 + PHYSICS (HX1's established findings, the deep design class, leaders at -0.87 by 15 min).
  V3 blocks  : V4 + GLOBAL + BLOCKS (ctx.blocks API and two compositions) instead of the raw code bases.
"""
import hashlib
import importlib.util
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("task_hx1", HERE.parent / "hx1" / "task.py")
_hx1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_hx1)
HX1_TASK, parse = _hx1.TASK, _hx1.parse
F2 = HERE.parents[1] / ".journal/day-review-20261011/fused2"
CODE_BASES = {  # frozen by sha256 (HX1 follow-up freeze files)
    "rep2-long": (F2 / "data/hx1-20261126/cands/followup/rep2-long.py",
                  "c4e591e349e3e57a912dfb15d4aff514d2653113098b59008e1f5c111fc81dc0"),
    "steered-r14": (F2 / "data/hx1-20261126/cands/heldout/steered-r14.py",
                    "1abced0fd777b7ff86a46c32667a229b13541b90cddee94b8f809e1ec408b97f")}
VARIANTS = ("V1", "V2", "V3", "V4")


def sections():
    head, *rest = re.split(r"\n(?=## )", HX1_TASK)
    out = {"head": head}
    for s in rest:
        out[s.split("\n", 1)[0][3:].split(" (")[0].strip()] = s
    return out


S = sections()
PROBLEM_CUT = "Only feasible merits count."
SCORE = f"""{PROBLEM_CUT} Your score: the best feasible merit the harness sees by 10 minutes of wall clock on one A100,
averaged over eight development topologies (the 5-minute value is logged too). Methods are later tested on new
topologies with a 30-minute budget, so read ctx.budget, ctx.elapsed() and ctx.remaining() rather than assuming 600 s.
Engine construction and compile count against the budget: in development a shared compile cache brings the first full
evaluation to about 25 s (the first 10-frequency call to about 40 s); on the held-out test nothing is cached and the
first full evaluation comes at about 140 s. A batch of 64 rows of merit+gradient takes about 0.37 s once compiled."""

GLOBAL = """
## The goal of this study: global search that gets deep early
You are improving the GLOBAL stage of the search: what the method does before it commits to a few designs and
refines them. Two methods are the strongest we know, and both are global searches on a coarse frequency grid:
- CT1 `global` (racing, then commit): race every library transplant plus 256 fresh resonant starts on the
  10-frequency grid (successive halving with tunings frozen, steered-r14 below) until 40 % of the budget, then hand
  the 16 best distinct points to a full-fidelity refinement. At four hours it ended 0.28 deeper than our tuned
  baseline on every one of four topologies, and reached by 96 minutes the depth the baseline reaches at four hours.
  Committing later instead of exploring more gained only about 0.1.
- rep2-long (low-frequency-grid descent with periodic full-fidelity steps): screen all deduplicated transplants on the
  10-frequency grid, cut to 192 and then 64, then run Adam on the 10-frequency grid with one full-fidelity step every
  24 steps and a periodic refresh of the worst rows from the best. On ten new topologies it averaged -0.627 at 30
  minutes, 0.17 deeper than steered-r14 and about 0.08 deeper than the tuned baseline at its own 30-minute schedule.
What we know about the levers: the 10-frequency grid costs about 0.20 of a full row and ranks designs like the full
merit (rank correlation >= 0.993; the full top 16 always sits inside the low-fi top 32); exploring more before the
commit is the big lever; methods tuned on few topologies lose about 0.17-0.20 on new ones. Improve the global stage
itself: coverage (how many and which starts), the starting set (library, fresh starts, recombinations), the low-fi
schedule (grid, step counts, cuts, refreshes) and when and how to switch to full fidelity. Retuning the racing
constants alone is not the goal.
"""

CODE_INTRO = """
## Code bases you may build on (verbatim, both run unchanged in this harness)
"""

PHYSICS = """
## Physics of the deep designs (our analyses; treat as evidence, not dogma)
- The leaders reach about -0.87 within 15 minutes and about -0.93 within a few hours, on every topology. A method that
  gets there that fast must start in, or very near, the deep basin; it does not descend into it slowly.
- Every deep design we know is a series-arm circulator interferometer: the carrier passes two (best case three)
  kilometre arms at the 3.5 MW limit in series through a directional beamsplitter, and a second circulator extracts the
  signal. Shot noise falls roughly as 1/N^2 with N arms in series.
- The mechanism is internal ponderomotive squeezing: light mirrors (about 0.01 kg) on megawatt arms squeeze the light
  inside the interferometer (about 17 dB band-averaged; making the masses rigid turns -0.56 into +2.8). Injected
  squeezing does not matter for this class (20 dB changes the loss by less than 1e-6), nor do Michelson templates.
- Locks come from library transplants: the resonant phase lock is what transplants carry, and locks are almost never
  found natively (35 of 59 locks came from transplants against 3 of 218 corpus starts and 2 of 114 native chains).
"""

BLOCKS = """
## Ready-made global-search stages: ctx.blocks (tested; compose and tune them)
ctx.blocks re-expresses the two methods above as stages. Building your method by composing and tuning these stages
is the default for this study; free code is allowed wherever a stage does not do what you need. All evaluations go
through ctx, so stages are scored like any code. `until` is a fraction of ctx.budget (time-based, so a schedule
scales from 10 to 30 minutes). A pool holds rows z (sigmoid chart) with Adam state and per-row bests pool.low /
pool.full; pool.n, pool.z, pool.take(idx), pool.reset_adam() are available.
- B.starts(n_fresh=0, snap_deg=0.3, dedup=True, max_lib=None) -> bounded rows: all library transplants with near-
  resonant tunings snapped onto multiples of 180 deg, deduplicated, plus n_fresh resonant uniform starts.
- B.pool(X, pad=64) -> pool (padded to a multiple of 64 rows).
- B.evaluate(pool, nfreq=None) -> (merits, grads); nfreq None = full fidelity (scored), else 5/10/25.
- B.step(pool, nfreq=10, lr=None, tuning_scale=1.0): one Adam step on every row (lr None = 0.2 -> 0.02 over the
  budget; tuning_scale 0 freezes the transplanted lock).
- B.descend(pool, until=1.0, nfreq=10, full_every=0, lr=None, tuning_scale=1.0, refresh_s=0, refresh_n=16,
  sigma=0.1, max_steps=None): Adam until `until`; every full_every-th step at full fidelity; every refresh_s seconds
  the refresh_n worst rows restart as noisy copies of the best.
- B.cut(pool, k, by="low"|"full"): keep the k best rows.
- B.race(pool, until=0.5, nfreq=10, rung_steps=50, keep=0.5, floor=128, lr=0.1, tuning_scale=0.0): successive
  halving on the low-fi grid down to `floor` rows, then low-fi descent of the survivors until `until`.
- B.rerank_full(pool, keep=64): one full-fidelity evaluation of every row, keep the best.
- B.refine(pool, until=1.0, lr0=0.12, lr1=0.015, tuning_scale=0.3): commit and refine at full fidelity.
- B.refresh(pool, n, sigma), B.frac() (budget fraction spent), B.lr_global().
rep2-long as stages:
```python
def search(ctx):
    B = ctx.blocks
    pool = B.pool(B.starts())
    B.descend(pool, until=0.30, max_steps=30); B.cut(pool, 192)
    B.descend(pool, until=0.38, max_steps=60); B.cut(pool, 64)
    pool.full[:] = 1e9; B.step(pool, nfreq=None)
    B.descend(pool, until=1.0, full_every=24, refresh_s=100)
```
CT1-style racing over library plus fresh starts, then commit and refine:
```python
def search(ctx):
    B = ctx.blocks
    pool = B.pool(B.starts(n_fresh=256))
    B.race(pool, until=0.40)
    B.rerank_full(pool, keep=64)
    B.refine(pool, until=1.0)
```
"""


def code_bases():
    out = []
    for name, (p, sha) in CODE_BASES.items():
        code = p.read_text()
        if hashlib.sha256(code.encode()).hexdigest() != sha:
            raise RuntimeError(f"code base {name} changed")
        out.append(f"### {name}\n```python\n{code.rstrip()}\n```")
    return "\n".join(out)


def problem():
    p = S["Problem"]
    if PROBLEM_CUT not in p or "Good published teams" not in p:
        raise RuntimeError("HX1 problem paragraph changed")
    return p.split(PROBLEM_CUT)[0] + SCORE


def task_text(variant: str, controls: str = "") -> str:
    if variant not in VARIANTS:
        raise ValueError(variant)
    parts = [S["head"], problem()]
    if variant in ("V1", "V2", "V3"):
        parts.append(GLOBAL.strip("\n"))
    if variant == "V2":
        parts.append(S["What is established on this problem"].rstrip())
        parts.append(PHYSICS.strip("\n"))
    parts += [S["Related work"].rstrip(), S["Interface: write ONE Python module"].rstrip()]
    if variant in ("V1", "V2"):
        parts.append(CODE_INTRO.strip("\n") + "\n" + code_bases())
    if variant == "V3":
        parts.append(BLOCKS.strip("\n"))
    parts.append(S["Answer format"].rstrip())
    if controls and variant != "V4":
        parts.append(f"## Controls on the same evaluation (development score, 10 min)\n{controls}")
    return "\n\n".join(parts) + "\n"


def block_examples():
    """The two ctx.blocks compositions exactly as the V3 brief shows them (round-0 controls run these files)."""
    ex = re.findall(r"```python\n(.*?)```", BLOCKS, re.S)
    assert len(ex) == 2, len(ex)
    return ex
