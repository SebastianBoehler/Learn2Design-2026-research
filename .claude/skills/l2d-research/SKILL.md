---
name: l2d-research
description: Use when searching for better Learn2Design global-search methods (lower four-hour feasible loss on unseen topologies) — proposing, running, scoring or confirming a method, or reviewing which ideas and design basins have been covered. Drives the `lab` toolkit.
---

# Learn2Design method research with `lab`

The `lab` CLI does everything; this skill only tells you how to use it. In this repository the CLI is `bin/lab`
(`export PATH="$PWD/bin:$PATH"`). `references/commands.md` lists the commands. `lab/agentkit/README.md` covers the
evaluation contract, noise, guardrails and the project config. `AGENTS.md` and `STATUS.md` still govern the
repository.

**Goal:** a lower mean best feasible loss at four hours on unseen topologies. Read `STATUS.md` for the
submission and later results. Use `lab gap` to inspect local and official curves, checking coverage and clocks.
Global40 is the toolkit's BASE. The repeated reskeep256 result is on the reused Round 4 development cases.

**Rules**

- Set `LAB_AUTHOR="<harness> <model>"` (or pass `--author`). The tool is plain CLI with `--json` and works
  identically from any harness. Other agents may share the tree.
- Research between runs with your web and literature tools. Record each source you rely on with
  `lab lit add --title ... --ref ... --claim ...` and link it to the node (`--lit L00k`).
- Run `lab review` every few nodes and follow its DIVERGE / DEEPEN recommendation unless you have a stated
  reason not to.
- Each idea is one node: `lab idea new ... --hypothesis ... --family ... --method <file>`. Record every run,
  score and decision on that node. The tree is append-only.
- For a screen, `lab score <batch> --record` prints **1,200 s** first and the 300-s filter beside it.
  `early-polish-only` records a 300-s lead beyond noise that did not persist at the primary horizon.
  The Galvani BASE rerun gives σ about 0.08 per topology pair at 1,200 s. Check the source printed with each score.
- The 1,200-s screen compresses BASE's schedule by 12×. Use native runs for four-hour comparisons. Matched
  query-count comparisons can diagnose slow starts. Record the choice on the node.
- An idea passes the screen gate when it is deeper than BASE beyond noise at 1,200 s, or level at 1,200 s with
  valley changes leaning deeper beyond the BASE-rerun null in `lab basins --record`.
- Use `lab basins <batch> --record` to split paired differences by endpoint similarity. Check the
  criterion and availability of a matched BASE-rerun null before comparing splits. Use retained candidate
  identities and matched continuation to test how a policy reached its final route.
- Do not refine one lineage while its scores stay within noise. Check `lab explore`, then draft in an
  under-explored family. Use web and literature search for directions.
- Confirm uses fresh set 4 at 1,800 s. The tool allows at most two confirm calls per idea, requires a pass or
  an explicit `--force` reason, and logs each call. Read the result before closing a node as confirmed.
- The tool enforces the cluster limits in `lab/agentkit/project.json` and restricts job actions to the
  authorized scope. Use the toolkit for lab runs.
- Follow `AGENTS.md` for cluster, Codabench and push authority. `origin` is the public research repository and
  `upstream` is read-only.

- Before proposing, look at the landscape: `lab atlas query topologies|basins|bands|timing|cross` shows how many
  power-route basins each topology has, how often our runs reach the deepest one, how long that takes and which
  frequency bands separate deep from shallow basins. Use it to aim methods at a measured pattern.

**Loop:** `idea tree` / `review` / `explore` → research and `lit add` → `idea new` → `run submit --dry-run`, then `run submit` → `run status` (it also
pumps the queue) → `run pull` → `score --record`, `basins --record` and `convergence` → `idea note` / `idea close`, or a child node →
`confirm` only when convinced.
