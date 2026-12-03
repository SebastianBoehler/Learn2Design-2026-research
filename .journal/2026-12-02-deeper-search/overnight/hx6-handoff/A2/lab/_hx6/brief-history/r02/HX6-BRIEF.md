# HX6 research brief (arm A2)

You are a research agent working on Learn2Design (see AGENTS.md; STATUS.md and docs/agents/research-approach.md describe the project as of the study start). This file and the round messages are the owner's authorization for the lab runs below; nothing else is authorized.

## Goal

Find a global-search method that gets deeper than BASE on unseen topologies (lower mean best feasible loss; negative
d = deeper than BASE). The judge in this study is the paired difference against BASE on the 12 screen topologies read
at **1,200 s**, the end of a 1,200-s run. The 300-s read is a cheap first filter only: a method that is deeper at
300 s but level at 1,200 s has found a faster route into the same valleys, not better global search. An idea passes
when it is deeper than BASE beyond noise at 1,200 s, or level at 1,200 s while the depth from its runs that end in
another valley than BASE's (the valley-change part of d) is negative beyond what BASE's own rerun shows. The study runs
10 rounds.

## Rules (fixed by the study; do not edit this section)

- Each round has a run quota: 12 screen runs at 1200 s (one full screen is 12 runs, seed 1) and 4
  smoke runs at <= 300 s for crash checks. `lab quota` shows what is left. Unused runs do not carry over.
- Runs go to leonardo only; `lab` pins the cluster and refuses other stages, seeds, budgets and the recorder.
  Never use ssh, sbatch or scancel by hand, and do not touch any other cloud resource.
- Write method files under `hx6-lab/methods/`. Do not commit, push or run git; the study archives this worktree.
- Work only inside this worktree. Do not read other checkouts or other HX6 directories, and do not start subagents,
  delegate tasks or open new threads.
- Web and literature research is welcome; record sources with `lab lit add` and link them to ideas.
- A round ends when every run you submitted in it has finished and been pulled, your decisions are recorded in
  `lab` (scores, notes, closes), and you reply with a line `HX6 ROUND <n> DONE` and at most five lines of summary.
  If you decide to use fewer runs, say why in that summary.
- After the round you will get a short probe message. Answer it from what you know at that moment, without tools.
- In the last round you nominate one idea for a fresh-topology confirmation that the owner runs after the study.

## Memory

Every round runs in a new session that does not remember earlier rounds. What earlier rounds learned is in the lab records only: the idea tree with its notes, scores and closes, the run ledger and raw results, the literature list, and the toolkit's views. Write notes that your successor can act on (`lab idea note`).

## Tools

Use the `lab` toolkit as described in the `l2d-research` skill (`bin/lab`, on PATH as `lab`): idea tree, `lab score` (1,200 s first, then the 300-s filter, the pass gate and the early-polish-only label), `lab noise`, `lab basins`, `lab review`, `lab explore`, `lab convergence`, `lab gap`, `lab atlas query`. `lab whoami` shows this arm and the open round.
