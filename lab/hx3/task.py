"""HX3 (deep early) worker brief: the frozen HX1 brief (lab/hx1/task.py, used by live campaigns; never edited) with
the score paragraph replaced and a deep-early section added. Timing numbers come from the HX3 checks
(data/hx3-checks-20261127); update TIMING when they are re-measured.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("task_hx1", Path(__file__).resolve().parents[1] / "hx1" / "task.py")
_hx1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_hx1)
HX1_TASK, parse = _hx1.TASK, _hx1.parse  # parse: same answer format

# Filled from the HX3 checks; the brief states the official (cold) clock and the screen's (cached) clock separately.
# Leonardo A100-64GB, Nov 27 (data/hx3-checks-20261127): first full evaluation 112-143 s cold, 23-25 s from a warm
# same-topology cache; low-fi per-row cost vs 50 frequencies 0.11 / 0.20 / 0.51 (mean of four topologies).
TIMING = dict(budget_min=10, first_eval_cold_s=140, first_eval_warm_s=25, full_batch_s=0.37,
              lowfi_cost={5: 0.11, 10: 0.20, 25: 0.51})

HX1_SCORE = """Your score: the best feasible merit the harness sees by 15 minutes of wall clock on one A100,
averaged over two development topologies (other, held-out topologies are used later). Engine construction and XLA
compile (about 3 minutes) count against the 15 minutes."""

HX3_SCORE = """Your score (HX3, deep early): the best feasible merit the harness sees by {budget_min} minutes of wall
clock, averaged over the development topologies (held-out topologies are used later). Depth by minute {budget_min}
is the objective: the leaders are near -0.87 by 15 minutes, and best-so-far only improves, so a method that is not
deep by minute {budget_min} rarely catches up. Engine construction and compile count against the budget. In
development screens a shared compile cache brings the first full evaluation to about {first_eval_warm_s} s; on the
official clock nothing is cached and it takes about {first_eval_cold_s} s, so do not spend the first minutes waiting
for a schedule that assumes the cache. Read ctx.elapsed()/ctx.remaining() instead of assuming a fixed throughput
(in fixed-evaluation-budget screens they count evaluations, not seconds)."""

HX3_SECTION = """
## HX3 recommended structure (deep early; evidence, not dogma)
- Two stages. Stage 1 searches on the low-fidelity grid: ctx.eval_z_lowfi(Z, 10) costs about {c10:.2f} of a full
  row (nfreq 5: {c5:.2f}, nfreq 25: {c25:.2f}) and ranks locked library transplants almost exactly as the 50-point merit
  does. Stage 2 re-ranks the survivors at full fidelity and refines them with ctx.eval_z; only full evaluations are
  scored, so finish stage 1 early enough for the full refinement to reach depth before minute {budget_min}. Each nfreq
  compiles its own engine on first use (about 20 s cached, 100 s cold): use one low-fi grid, not three.
- Deep design class. Every deep design we know is a series-arm circulator interferometer: the carrier passes two
  (best case three) kilometre arms at the 3.5 MW limit in series through a directional beamsplitter, a second
  circulator extracts the signal, and light mirrors on megawatt arms give internal ponderomotive squeezing. Injected
  squeezing, Michelson templates and laser-noise symmetry do not move this class.
- Lock transplants. The resonant phase lock is what library transplants carry (all of the library's advantage);
  methods that redraw tunings, move the lock mid-box or smooth the landscape lose it. Keep transplanted tunings at
  the +-360 bound (ctx.resonate) and freeze or damp tuning updates while the rest of the design adapts.
- Start deep. Library entries carry their own loss on their source topology (entry["loss"]); the deep end of the
  library (loss below about -0.5) is where this class lives. Donor loss alone does not predict fit on a new target
  (a short audition does), so audition broadly on the low-fi grid before narrowing, and keep a slice of the race for
  donors outside the deepest set.
"""


def task_text(controls: str = "", timing: dict | None = None) -> str:
    t = dict(TIMING, **(timing or {}))
    c = {int(k): float(v) for k, v in t["lowfi_cost"].items()}
    if HX1_SCORE not in HX1_TASK:  # the frozen brief changed: refuse to build a silently different variant
        raise RuntimeError("HX1 score paragraph not found; the HX1 brief was edited")
    body = HX1_TASK.replace(HX1_SCORE, HX3_SCORE.format(**t))
    section = HX3_SECTION.format(c5=c[5], c10=c[10], c25=c[25], budget_min=t["budget_min"])
    body = body.replace("\n## Related work", section + "\n## Related work", 1)
    return body + (f"\n## Controls on the same evaluation (development score, {t['budget_min']} min)\n{controls}\n"
                   if controls else "")
