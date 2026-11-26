"""The HX1 worker task text (identical for both arms) and the response parser."""
import re

TASK = """You design SEARCH METHODS for an optical interferometer design benchmark (Learn2Design 2026, UIFO).

## Problem
A target is a fixed 3x3 "universal interferometer" topology (cells and boundary ports such as lasers L, squeezers S,
detectors D, homodyne H). About 185-195 continuous parameters: mirror reflectivities, tunings (microscopic phase, in
degrees, bounds +-360), masses, space lengths, laser powers, squeezing dB, angles. The merit is the official broadband
loss (log-sensitivity relative to a reference; lower is better) when the design is feasible, and 1000 + penalty when it
violates a constraint (e.g. the 3.5 MW power limit). Only feasible merits count. Good published teams reach about
-0.87 within 15 minutes and about -0.93 within a few hours; our current method is about +0.3 at 15 min, -0.05 at 30 min
and -0.35 at 60 min. Your score: the best feasible merit the harness sees by 15 minutes of wall clock on one A100,
averaged over two development topologies (other, held-out topologies are used later). Engine construction and XLA
compile (about 3 minutes) count against the 15 minutes. A batch of 64 rows of merit+gradient takes about 0.35 s.

## What is established on this problem (our experiments; treat as evidence, not dogma)
- Deep designs are phase-locked: about 81 % of their tunings sit exactly on resonance (within 0.01 deg of a multiple of
  180 deg), and the library holds 97 % of its mirror tunings beyond +-300 deg. The lock is hundredths of a degree wide;
  Adam in the sigmoid chart cannot find it from mid-range tunings. Setting every tuning of rule-built starts to
  resonance at the +-360 bound closes about two thirds of their gap to library transplants. The same lock moved
  mid-box is lost. Library transplants with redrawn tunings lose all of the library's advantage.
- Deep designs route the carrier into two megawatt arms in series (through a directional beamsplitter) and our deepest
  sit at the 3.5 MW power limit; routing appears by itself once tunings are resonant. Writing a series chain or a third
  arm in adds nothing. Parameters of deep designs are close to bang-bang (near their bounds). Deep designs act as
  internal ponderomotive squeezers (light mirrors, megawatt arms); injected squeezing does not matter for this class.
- Resonant rule-built starts reach a shallow basin reliably and the deep basin only by luck (best below 0 on 12 of 20
  topologies, 8th best above 0 everywhere); library transplants reach it as a population. Per-role value tables from
  other topologies add a little; about a quarter of the library's advantage is joint (whole designs).
- Continuation schedules (power relaxation, centred "gray" starts, SIMP-style hardening) and smoothing did not reach
  library depth: the resonances are too narrow, so any coarse or smoothed search must keep or re-impose the lock.
- Single discrete flips and block rebuilds of deep designs barely help; 22x more evaluations of our method closed only
  about a quarter of the gap; the gap opens in the first hour (time-to-deep-basin).
- Unknown: what separates -0.82 (our deepest) from -0.93; the readout network and the non-carrier response are open.

## Related work (verified summaries)
- AlphaEvolve (Novikov et al., 2025) and ShinkaEvolve (Lange et al., 2025, sample-efficient: island archives, novelty
  rejection of near-duplicate programs, bandit LLM choice) evolve whole programs against an evaluator.
- FML-bench (Zou et al., v2 2026): a greedy hill-climber nearly matches tree search; an agent that switches to broader
  exploration when progress stalls was best; early convergence and focused exploration predicted final performance.

## Interface: write ONE Python module
Imports allowed: numpy, scipy, jax, math, itertools, functools, collections, heapq, random, dataclasses, typing,
bisect, statistics, time, re. No file or network access, no names starting with "_" as attributes, no
open/exec/eval/getattr/setattr/globals. Define `search(ctx)`; it runs until the budget ends (evaluations then raise a
BaseException you must not catch; do not catch BaseException). Optionally define `prepare(train)`: it runs once before
the clock (max 600 s, its time is recorded as training cost) and its return value is `ctx.prepared`. `train` is a list
of solved designs {"topology": str, "kv": {key: value}, "loss": float, "source": "lib-v4"|"dataset"} from other
topologies (all Round 3/4 case topologies and their rotations removed): ~940 of our library designs plus the 820
public dataset's 3x3 designs with loss below 0 (MIT). `ctx`:
- ctx.dim, ctx.keys (list of "'component'|'property'" strings), ctx.kinds (per key: reflectivity, tuning, mass,
  length, power, db, angle, ...), ctx.roles (per key: physical role tuple from the topology, or None), ctx.lb, ctx.ub,
  ctx.topology (topology string), ctx.tuning_mask, ctx.rng (numpy Generator), ctx.budget, ctx.elapsed(),
  ctx.remaining(), ctx.best() -> (best feasible merit seen by the harness, its bounded vector).
- ctx.eval_z(Z) -> (merits (n,), grads (n, dim)) in the sigmoid chart x = lb + (ub - lb) * sigmoid(z). Rows are
  padded to multiples of 64, so batch in multiples of 64. ctx.eval_x(X) does the same for bounded rows (gradient still
  w.r.t. z). ctx.to_z(X), ctx.to_x(Z) convert.
- ctx.eval_z_lowfi(Z, nfreq) with nfreq in (5, 10, 25): the same loss on a coarse grid of nfreq frequencies over the
  same band (the full objective uses 50; cost scales roughly with the number of frequencies). Never scored; the first
  call per nfreq builds and compiles a second engine inside your budget (minutes). This is a research facility, not
  part of the official challenge API.
- ctx.library: designs from other topologies (excluding this target's rotations), dicts with "topology", "kv",
  "loss"; ctx.transplant(entry) -> bounded vector for this target (by key; missing keys get the donor's median for
  that property); ctx.transplant_all() -> array of all.
- ctx.resonate(X, signs=None) -> copy of X with every tuning at the resonant bound +-360 (sign kept, or given).
- ctx.adam(m, v, g, t) -> (m, v, direction) (step: z -= lr * direction); ctx.lr(s, total): linear 0.2 -> 0.02.
- ctx.log(*msg) prints (the first and last lines of output are shown to you as feedback).
Example (a baseline, not a recommendation):
```python
import numpy as np
def search(ctx):
    z = ctx.to_z(ctx.transplant_all()[:256]); m = np.zeros_like(z); v = np.zeros_like(z); s = 0
    while True:
        s += 1; f, g = ctx.eval_z(z); m, v, d = ctx.adam(m, v, g, s); z = z - ctx.lr(min(s, 3000), 3000) * d
```

## Answer format
TITLE: <one line>
MECHANISM: <2-5 sentences: the key idea and why it should reach the deep basin early>
then exactly one ```python block with the complete module.
"""


def task_text(controls: str = "") -> str:
    return TASK + (f"\n## Controls on the same evaluation (development score, 15 min)\n{controls}\n" if controls else "")


def parse(text):
    t = re.search(r"TITLE:\s*(.+)", text)
    m = re.search(r"MECHANISM:\s*(.+?)(?:\n\s*\n|```)", text, re.S)
    code = re.findall(r"```python\s*\n(.*?)```", text, re.S)
    return (t.group(1).strip() if t else "", m.group(1).strip() if m else "", code[-1] if code else None)
