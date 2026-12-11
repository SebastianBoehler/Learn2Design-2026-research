---
name: l2d-research
description: Use when searching for better Learn2Design global-search methods (deeper early on unseen topologies) — proposing, running, scoring or confirming a method, or reviewing which ideas and design basins have been covered. Drives the `lab` toolkit.
---

# Learn2Design method research with `lab`

The `lab` CLI does everything; this skill only tells you how to use it. In this repository the CLI is `bin/lab`
(`export PATH="$PWD/bin:$PATH"`). `references/commands.md` lists the commands. `lab/agentkit/README.md` covers the
evaluation contract, noise, guardrails and the project config. `AGENTS.md` and `STATUS.md` still govern the
repository.

**Goal:** a lower mean best feasible loss at 15 min, 1 h and 4 h on unseen topologies. Run `lab gap` to see the
current state. global40 (our best) reaches about −0.66 at 4 h on Round 4; the leaders reach about −0.93. That gap is
unexplained: our family's floor sits above the leaders (ST1, PB1) and their designs are not public. Selection and
schedule tweaks (GX1's commit timing, power term and split, valleypick, shapepick) ended level. Ideas that change
where runs start or what structure they reach are rewarded.

**Rules**

- Set `LAB_AUTHOR="<harness> <model>"` (or pass `--author`). The tool is plain CLI with `--json` and works
  identically from any harness. Other agents may share the tree.
- Research between runs with your web and literature tools. Record each source you rely on with
  `lab lit add --title ... --ref ... --claim ...` and link it to the node (`--lit L00k`).
- Run `lab review` every few nodes and follow its DIVERGE / DEEPEN recommendation unless you have a stated
  reason not to.
- Each idea is one node: `lab idea new ... --hypothesis ... --family ... --method <file>`. Record every run,
  score and decision on that node. The tree is append-only.
- `lab score <batch> --record` is the judge, **at 1,200 s**. It prints that primary read first, then the 300-s read,
  which is only a cheap filter: a gain at 300 s that is level by 1,200 s is labelled `early-polish-only` (a faster
  route into the same valleys; most 300-s gains in HX6 block 1 and our lab ended this way). If the primary read says
  WITHIN NOISE, the effect is not established; noise σ is about 0.08 per topology pair at 1,200 s.
- The 1,200-s screen is a 12×-compressed run of a budget-scaled method, not the first 20 minutes of a 4-h run. An
  idea that needs absolute time (a long first phase) cannot be judged by it: compare it at native 4 h instead
  (`--stage r4`, two draws) and say so on the node.
- An idea passes the gate when it is deeper than BASE beyond noise at 1,200 s, or level at 1,200 s with valley
  changes leaning deeper beyond the BASE-rerun null in `lab basins --record`. `lab confirm` requires the pass.
- Depth is decided by which valley a run ends in. After scoring, run `lab basins <batch> --record`: it splits d
  into polish (same power-route basin as BASE's endpoint) and valley change, with CIs and the BASE-rerun null as
  reference. A gain carried by polish is refinement, not better global search; `lab review` flags it.
- Do not refine one lineage while its scores stay within noise. Check `lab explore`, then draft in an
  under-explored family. Use web and literature search for directions.
- Confirm (fresh set 4, judged at 1,800 s) only after the gate passes. You get at most 2 confirm calls per idea, and
  every call is logged. Close a node as `confirmed` only after `lab confirm <id> --read`. Four hours (`--stage r4`)
  is for finalists after a read confirm, with two draws per case (one draw resolves only about 0.06).
- The tool enforces the cluster limits (36 running Galvani jobs across campaigns, a lab share of 16, our own job IDs
  only, Leonardo account 1675 only). Do not work around them, and do not use `ssh`, `sbatch` or `scancel` by hand
  for lab runs.
- No Codabench actions. Push to `origin` (the public research repo, branch `main`); `upstream` is the organizers' repo and is read-only.

- Before proposing, look at the landscape: `lab atlas query topologies|basins|bands|timing|cross` shows how many
  power-route basins each topology has, how often our runs reach the deepest one, how long that takes and which
  frequency bands separate deep from shallow basins. Use it to aim methods at a measured pattern.

**Loop:** `idea tree` / `review` / `explore` → research and `lit add` → `idea new` → `run submit --dry-run`, then `run submit` → `run status` (it also
pumps the queue) → `run pull` → `score --record`, `basins --record` and `convergence` → `idea note` / `idea close`, or a child node →
`confirm` only when convinced.
