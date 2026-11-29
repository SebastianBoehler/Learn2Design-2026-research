"""HX4 deviation v3 (owner-approved retarget, November 29): from round 32 the worker spends its edits on WHICH DESIGN
FAMILY a run commits to, not on step sizes, restarts, commit timing or late refinement. Evidence: ST1
(docs/research/2026-11-29-st1-result.md) and FL1 (docs/research/2026-11-28-fl1-result.md). The frame, the score
and the holdout are unchanged; the frame now carries S.donor_diag (lab/hx4/donor_diag.py).
"""
import brief
import frame

V3_FROM = 32

EVIDENCE = """
## New evidence (read this first): the depth gap is a FAMILY gap, not a schedule gap
- Our four-hour Round 4 endpoints (mean -0.69) sit at the floor of their design family. From them, 150 minutes of
  polish gains only 0.04 (0.012 of it after the first 50 minutes). Doubling every power limit gains 0.08 more, and
  the same bright components carry the extra power; re-imposing the limit returns to the polish level; single
  re-routing hops (unlock one bright mirror, resonate two dark ones) equal polish.
- What our family looks like at the official limits (reference simulator): 4-5 components at the 3.5 MW hard-side
  limit, about 7 above 1 MW, about 2.5 legs (arm between two mirrors) above 3 MW, a series pair through a directional
  beamsplitter in 8 of 10 designs, tuning lock fraction 0.63-0.73. It flattens near -0.73 at the limit.
- The leaders reach -0.92 at the SAME 3.5 MW limit, so they use a different, more power-efficient family.
- Cheap marker: a family whose feasible depth sits near -0.73 at the limit and that only improves when the limit is
  relaxed is ours. A target family must already be deeper at 3.5 MW (more depth per megawatt).
- Multi-level frequency ladders do not pay at 30 minutes: each extra grid costs about 100 s of compile on the held-out
  clock and fewer steps; keep the 10-frequency grid of the current best (25 only if you must, once, late).
"""

NARROW3 = f"""
## What you may change from now on: the FAMILY choice inside explore(ctx, S)
Allowed moves (spend your edit here):
- Family diversity in the explore stage: make sure the rows that reach the commit cover several distinct routing
  families (which arms carry the megawatts, which series pairs, which readout circulator), instead of 64 near-copies
  of one family. Use donor diagnostics, lock patterns (which tunings sit on a multiple of 180 deg) and power-carrying
  parameters to tell families apart.
- Global routing choices: move the megawatts to other arms by changing which tunings are resonant (ctx.resonate with
  signs, re-locking subsets of tunings of a transplant), recombining the routing of one donor (its lock pattern) with
  the parameters of another, or choosing donors whose bright arms map onto different cells of this topology.
- Family scoring by power efficiency alongside loss: prefer families that are deep AT the limit (depth per megawatt),
  e.g. rank donors by loss per bright component or penalise designs that need many components at 3.5 MW; check
  in-run which candidate rows are feasible and deep, and keep the best few of EACH family rather than the best 64.
- S.donor_diag[i] (aligned with ctx.library[i] and ctx.transplant_all()[i]; None if unknown) is the donor's power
  structure ON ITS OWN TOPOLOGY (CPU reference simulator, official limits), columns S.diag_cols =
  {frame.DIAG_COLS}: feasible (1/0), components at the 3.5 MW hard-side limit, max hard-side MW, components above
  1 MW, components at the 2 kW soft-side limit, legs above 3 MW, legs above 1 MW, series pairs of legs above 3 MW
  through a directional beamsplitter, tuning lock fraction. ctx.library[i]["loss"] is the donor's own loss. After a
  transplant the power routing on this target can differ.
Out of scope (keep exactly as in the current best, or as in BASE if you start over): step sizes and learning rates,
restart/respawn/refresh rules, cut sizes and the commit timing, the fidelity ladder, late refinement. The tail is
unchanged. A change to these knobs alone is not a valid proposal in this phase.
"""


def task_text(controls=""):
    t = brief.task_text(controls)
    a, b = t.index("## What you may change"), t.index("## The frozen frame")
    t = t[:a] + EVIDENCE.strip("\n") + "\n\n" + NARROW3.strip("\n") + "\n\n" + t[b:]
    return t.replace("TITLE: <one line>\nMECHANISM: <2-5 sentences: what your explore stage does differently from "
                     "rep2-long's and why it should hand deeper\nrows to the tail, also on new topologies>",
                     "TITLE: <one line>\nMECHANISM: <2-5 sentences: which family choice your explore stage makes "
                     "(diversity, routing, power-efficiency scoring) and why it should reach a deeper family at 3.5 "
                     "MW, also on new topologies>")


MODES = {
    "normal": "\nKeep the current best's schedule (constants, cuts, commit) and improve its FAMILY choice (diversity, "
              "routing, power-efficiency scoring). Current best (round {r}):\n```python\n{code}\n```",
    "exploit": "\nRefine the FAMILY choice of the last round's explore stage, keeping its mechanism and its schedule:"
               "\n```python\n{code}\n```",
    "diversify": "\nThe last rounds did not beat the current best. Propose a substantially different FAMILY-choice "
                 "mechanism (a different way to diversify, re-route or score families), keeping the current best's "
                 "schedule. The current best, for reference (do not resubmit it):\n```python\n{code}\n```",
}
