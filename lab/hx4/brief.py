"""HX4 worker brief: HX3's V1 global-goal and V3 blocks language, narrowed to rep2-long's global/explore stage.

Sections: HX1 head; problem with the HX4 paired score; GOAL (from HX3 V1's GLOBAL); NARROW (the contract and the
levers); FRAME and BASE (verbatim code); BLOCKS (HX3 V3's ctx.blocks, as tools inside explore); HX1 interface; answer
format. Protocol: docs/research/2026-11-28-hx4-protocol.md.
"""
import importlib.util
import re
from pathlib import Path

import frame

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("briefs_hx3", HERE.parent / "hx3" / "briefs.py")
_b3 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_b3)
S, parse = _b3.S, _b3.parse

SCORE = f"""{_b3.PROBLEM_CUT} Your score is PAIRED against rep2-long (code below, with the deeper donor library lib-v5):
on 12 development topologies x 2 optimizer seeds, each run of your method and of rep2-long gets 10 minutes of wall
clock on one A100, and the score is the mean over topologies of (your best feasible merit - rep2-long's best feasible
merit) at 10 minutes, with a bootstrap 95 % interval over topologies. Negative = deeper than rep2-long. Same-code noise
on this score is stated under Controls. Every 10 rounds the current best is also tested against rep2-long on new
topologies at 30 minutes, with nothing cached, so read ctx.budget, ctx.elapsed() and ctx.remaining() (or S.total)
rather than assuming 600 s. In development a shared compile cache brings the first full evaluation to about 25 s and
the first call of each low-fi grid to about 15-40 s; on the 30-minute test nothing is cached and the first full
evaluation comes at about 140-330 s, and each extra low-fi grid (5 or 25) costs its own compile there. A batch of 64
rows of merit+gradient takes about 0.37 s once compiled (10-frequency grid about 0.2 of that)."""

GOAL = """
## The goal of this study: a better global stage for rep2-long
rep2-long is our strongest early method: screen all deduplicated library transplants on the 10-frequency grid, cut to
192 and then 64, then run Adam on the 10-frequency grid with one full-fidelity step every 24 steps and a periodic
refresh of the worst rows from the best. With lib-v5 it averaged about -0.61 at 30 minutes on the ten Round 4
topologies. The other strong method, CT1 `global`, races every transplant plus 256 fresh resonant starts on the
10-frequency grid (successive halving, tunings frozen) until 40 % of the budget and then commits; at four hours it
ended 0.28 deeper than our tuned baseline, and committing later instead of exploring more gained only about 0.1.
What we know about the levers: the 10-frequency grid costs about 0.20 of a full row and ranks designs like the full
merit at screening depth (rank correlation >= 0.993; the full top 16 always sits inside the low-fi top 32), but at
deep endpoints it ranks only loosely (the best row by the 10-frequency merit can be about 20th by the full merit;
gradient cosine with the full gradient 0.73-0.83) while the 25-frequency grid tracks the full merit closely (0.97-0.98;
a separate check of ours, FL1); exploring more before the commit is the big lever; methods tuned on few topologies lose about 0.17-0.20 on new ones. An earlier study of this
kind rebuilt a rep2-long-level method within three rounds and then stayed flat within the noise of its 8-topology
score; that is why this study fixes everything after the global stage and scores in pairs.
"""

NARROW = f"""
## What you may change: ONLY the global/explore stage, as one function `explore(ctx, S)`
Your module defines `explore(ctx, S)` (plus any helpers). The harness appends the frozen frame below: it builds S,
calls your explore, and then runs rep2-long's tail unchanged on the 64 rows you hand over (one full-fidelity commit
step, then 10-frequency Adam with one full step in 24 and the 100 s refresh of the 16 worst rows, until the budget
ends). Do not define search, prepare, HX4Setup or HX4CommitDeadline.
- S: S.T0, S.total (budget seconds left at the start), S.lr_now() (rep2-long's lr, 0.2 -> 0.02 over S.total),
  S.lb, S.ub, S.span, S.tm (tuning mask), S.eps, S.lo, S.hi (box shrunk as rep2-long), S.rng (= ctx.rng),
  S.rows = {frame.ROWS}, S.commit_max = {frame.COMMIT_MAX}.
- Return dict(z=..., m=..., v=..., s=..., bestlow=..., use_low=True): rows in the sigmoid chart, their Adam moments and
  step count (the tail continues them; omit m/v/s to restart Adam), and their best low-fi merits. More than {frame.ROWS}
  rows are cut to the {frame.ROWS} best by bestlow; fewer are repeated. use_low=False makes the tail use full fidelity.
- Commit deadline: explore must return by {frame.COMMIT_MAX:.2f} of the budget. After that every ctx evaluation inside
  explore raises, the tail never runs and the run keeps only what it had found (a heavy loss).
Levers you may change inside explore: the number and kind of starts/drops (library transplants, lock-snapped or not,
fresh resonant starts, recombinations of transplants); the fidelity ladder (ctx.eval_z_lowfi(z, k) with k in 5, 10,
25; full fidelity = 50 frequencies via ctx.eval_z), how many steps per level and when to switch level; evaporation /
successive-halving cuts; respawn or water-cycle rules (re-seeding dropped rows from good ones); step-size, noise and
temperature schedules within this stage; and the commit point (when explore returns). Full-fidelity evaluations made
inside explore are scored like any others. Not the goal: changing the tail, the library, or retuning a single
constant of rep2-long by a few percent.
"""

BLOCKS = """
## ctx.blocks: tested stages you may compose inside explore (free code is fine too)
A pool holds rows z with Adam state (pool.m, pool.v, step count pool.t) and per-row bests pool.low / pool.full.
`until` is a fraction of ctx.budget (time-based). Hand a pool over with
`return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low)`. Note B.step clips z to +-14.
- B.starts(n_fresh=0, snap_deg=0.3, dedup=True, max_lib=None) -> bounded rows: transplants (near-resonant tunings
  snapped to multiples of 180 deg, deduplicated) plus n_fresh resonant uniform starts. B.pool(X, pad=64) -> pool.
- B.evaluate(pool, nfreq=None) -> (merits, grads); nfreq None/50 = full fidelity (scored), else 5/10/25.
- B.step(pool, nfreq=10, lr=None, tuning_scale=1.0): one Adam step on every row (lr None = S.lr_now()).
- B.descend(pool, until, nfreq=10, full_every=0, lr=None, tuning_scale=1.0, refresh_s=0, refresh_n=16, sigma=0.1,
  max_steps=None). B.cut(pool, k, by="low"|"full"). B.refresh(pool, n, sigma). B.frac(). B.lr_global().
- B.race(pool, until=0.5, nfreq=10, rung_steps=50, keep=0.5, floor=128, lr=0.1, tuning_scale=0.0): successive halving
  on the low-fi grid down to `floor` rows, then low-fi descent of the survivors until `until`.
- B.rerank_full(pool, keep=64): one full-fidelity evaluation of every row, keep the best.
rep2-long's explore stage as blocks (approximately; the verbatim version is BASE below):
```python
def explore(ctx, S):
    B = ctx.blocks
    pool = B.pool(B.starts())
    B.descend(pool, until=0.30, max_steps=30); B.cut(pool, 192)
    B.descend(pool, until=0.38, max_steps=60); B.cut(pool, 64)
    return dict(z=pool.z, m=pool.m, v=pool.v, s=pool.t, bestlow=pool.low)
```
"""

ANSWER = """## Answer format
TITLE: <one line>
MECHANISM: <2-5 sentences: what your explore stage does differently from rep2-long's and why it should hand deeper
rows to the tail, also on new topologies>
then exactly one ```python block with the complete explore module (imports, helpers, explore(ctx, S); no search)."""


def interface():
    s = S["Interface: write ONE Python module"].rstrip().split("Example (a baseline")[0].rstrip()
    new = ("You write `explore(ctx, S)`, not `search(ctx)`; prepare(train) is not used. Evaluations raise a "
           "BaseException when the budget\n(or, inside explore, the commit deadline) is reached: do not catch "
           "BaseException. `ctx`:")
    out = re.sub(r"Define `search\(ctx\)`.*?`ctx`:", new, s, flags=re.S)
    assert out != s
    return out


def task_text(controls=""):
    head = S["head"]
    prob = S["Problem"].split(_b3.PROBLEM_CUT)[0] + SCORE
    parts = [head, prob, GOAL.strip("\n"), NARROW.strip("\n"),
             "## The frozen frame (appended to your module; shown for reference)\n```python\n"
             + frame.FRAME.strip("\n") + "\n```",
             "## BASE: rep2-long's own explore stage in this form (the assembled module equals rep2-long)\n"
             "```python\n" + frame.BASE_EXPLORE.rstrip() + "\n```",
             BLOCKS.strip("\n"), S["Related work"].rstrip(), interface(), ANSWER]
    if controls:
        parts.append(f"## Controls (paired development score, 10 min)\n{controls}")
    return "\n\n".join(parts) + "\n"
