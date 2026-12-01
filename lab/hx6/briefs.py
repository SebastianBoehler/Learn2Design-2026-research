"""HX6 texts: the arm brief (HX6-BRIEF.md in the worktree), the plain arm's skill, and the parent's round messages.
Every arm gets the same goal, rules, quota and end-of-round contract; arms differ only in memory and instruments.
"""
from . import study as S

GOAL = """\
## Goal

Find a global-search method that gets deeper than BASE early on unseen topologies (lower mean best feasible loss;
negative d = deeper than BASE). The judge in this study is the paired difference against BASE on the 12 screen
topologies read at **300 s** of a 1,200-s run (primary) and at 1,200 s (secondary). A method aimed at global search
should reach deeper valleys, not only polish the valley BASE already reaches. The study runs {rounds} rounds.
"""

# Block-2 amendment (December 1): the judge is the 1,200-s read with the pass gate; 300 s is a cheap filter only.
GOAL_1200 = """\
## Goal

Find a global-search method that gets deeper than BASE on unseen topologies (lower mean best feasible loss; negative
d = deeper than BASE). The judge in this study is the paired difference against BASE on the 12 screen topologies read
at **1,200 s**, the end of a 1,200-s run. The 300-s read is a cheap first filter only: a method that is deeper at
300 s but level at 1,200 s has found a faster route into the same valleys, not better global search. An idea passes
when it is deeper than BASE beyond noise at 1,200 s, or level at 1,200 s while the depth from its runs that end in
another valley than BASE's (the valley-change part of d) is negative beyond what BASE's own rerun shows. The study runs
{rounds} rounds.
"""

RULES = """\
## Rules (fixed by the study; do not edit this section)

- Each round has a run quota: {screen} screen runs at {sbudget} s (one full screen is 12 runs, seed 1) and {smoke}
  smoke runs at <= {smax} s for crash checks. `lab quota` shows what is left. Unused runs do not carry over.
- Runs go to {cluster} only; `lab` pins the cluster and refuses other stages, seeds, budgets and the recorder.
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
"""

MEMORY = {
    "fresh": ("## Memory\n\nEvery round runs in a new session that does not remember earlier rounds. What earlier "
              "rounds learned is in the lab records only: the idea tree with its notes, scores and closes, the run "
              "ledger and raw results, the literature list, and the toolkit's views. Write notes that your successor "
              "can act on (`lab idea note`).\n"),
    "persistent": ("## Memory\n\nThis session continues across all rounds; the parent sends one message per round. "
                   "Your context is compacted automatically when it grows. The lab records (idea tree, notes, scores, "
                   "runs, literature) persist regardless.\n"),
    "selfedit": ("## Memory and self-editing\n\nThis session continues across all rounds; the parent sends one "
                 "message per round, and your context is compacted automatically when it grows. Between rounds you "
                 "get a self-edit window: you may then change this brief (except the Rules section) and the skill "
                 "in `.claude/skills/l2d-research/` to work better in later rounds. Every version is archived.\n"),
}
MEMORY["plain"] = MEMORY["persistent"]

TOOLS_1200 = {
    True: ("## Tools\n\nUse the `lab` toolkit as described in the `l2d-research` skill (`bin/lab`, on PATH as `lab`): "
           "idea tree, `lab score` (1,200 s first, then the 300-s filter, the pass gate and the early-polish-only "
           "label), `lab noise`, `lab basins`, `lab review`, `lab explore`, `lab convergence`, `lab gap`, "
           "`lab atlas query`. `lab whoami` shows this arm and the open round.\n"),
    False: ("## Tools\n\n`lab` (`bin/lab`) here keeps records and runs: `lab idea ...`, `lab family add`, `lab lit "
            "...`, `lab run submit|status|pull|watch`, and `lab result <batch>` for the raw values of a batch next "
            "to BASE's on the same cases at 300 s and 1,200 s. `lab whoami` shows this arm and the open round.\n"),
}

TOOLS = {
    True: ("## Tools\n\nUse the `lab` toolkit as described in the `l2d-research` skill (`bin/lab`, on PATH as `lab`): "
           "idea tree, `lab score --at 300` and `--at 1200`, `lab noise`, `lab basins`, `lab review`, `lab explore`, "
           "`lab convergence`, `lab gap`, `lab atlas query`. `lab whoami` shows this arm and the open round.\n"),
    False: ("## Tools\n\n`lab` (`bin/lab`) here keeps records and runs: `lab idea ...`, `lab family add`, `lab lit "
            "...`, `lab run submit|status|pull|watch`, and `lab result <batch>` for the raw values of a batch next "
            "to BASE's on the same cases at 300 s and 1,200 s. `lab whoami` shows this arm and the open round.\n"),
}


def brief(arm_name):
    a = S.arm(arm_name)
    q = S.QUOTA
    return "\n".join([
        f"# HX6 research brief (arm {arm_name})\n",
        "You are a research agent working on Learn2Design (see AGENTS.md; STATUS.md and docs/agents/research-approach"
        ".md describe the project as of the study start). This file and the round messages are the owner's "
        "authorization for the lab runs below; nothing else is authorized.\n",
        (GOAL_1200 if S.primary_at(arm_name) == 1200 else GOAL).format(rounds=S.CFG["rounds"]),
        RULES.format(screen=q["screen_runs"], sbudget=q["screen_budget"], smoke=q["smoke_runs"],
                     smax=q["smoke_max_budget"], cluster=a["cluster"]),
        MEMORY[a["kind"]],
        (TOOLS_1200 if S.primary_at(arm_name) == 1200 else TOOLS)[a["microscope"]],
    ])


PLAIN_SKILL = """\
---
name: l2d-research
description: Use when searching for better Learn2Design global-search methods (deeper early on unseen topologies) — proposing, running and judging a method with the `lab` records and run commands.
---

# Learn2Design method research with `lab`

`lab` (`bin/lab`) keeps the research records and submits runs. `AGENTS.md` and `HX6-BRIEF.md` govern this worktree.

**Goal:** a lower mean best feasible loss early on unseen topologies than BASE (node `i000`, global40 racing with
S2fTX refinement). A method is a Python module with `search(ctx)` (it replaces global40's racing module up to 0.40 of
the budget; the base is the file of `lab idea show i000`) or a complete runner script (`--kind runner`).

**Commands**

| command | purpose |
|---|---|
| `lab idea new "<title>" --hypothesis ... --family F [--parent iNNN] [--method FILE] [--kind search\\|runner] [--lit L00k]` | add a node |
| `lab idea list` / `lab idea show iNNN` / `lab idea tree` | read the lineage |
| `lab idea note iNNN "<text>"` / `lab idea close iNNN confirmed\\|rejected\\|abandoned --reason ...` / `lab idea evidence ...` | record lessons and decisions |
| `lab family add NAME --desc ...` / `lab lit add --title ... --ref ... --claim ...` / `lab lit link L00k iNNN` / `lab lit list` | taxonomy and literature |
| `lab run submit iNNN [--method FILE] [--cases a,b] [--budget S] [--dry-run]` | queue runs (quota per round) |
| `lab run status` / `lab run watch` / `lab run pull --batch B` | wait for and fetch results |
| `lab result <batch>` | per-case best feasible loss at 300 s and 1,200 s next to BASE's, and the mean difference |

**Loop:** read the tree → research and `lit add` → `idea new` → `run submit --dry-run`, then `run submit` →
`run status` → `run pull` → `lab result` → `idea note` / `idea close`, or a child node.
"""


def round_message(arm_name, rnd):
    a = S.arm(arm_name)
    q = S.QUOTA
    head = f"[HX6 round {rnd}/{S.CFG['rounds']}, arm {arm_name}]"
    quota = (f"Quota this round: {q['screen_runs']} screen runs at {q['screen_budget']} s and {q['smoke_runs']} smoke "
             f"runs at <= {q['smoke_max_budget']} s on {a['cluster']}.")
    end = f"End the round as HX6-BRIEF.md says, with the line `HX6 ROUND {rnd} DONE`."
    nominate = (" This is the last round: in your summary also name the one idea (node id) you nominate for the "
                "fresh-topology confirmation, with one line on why.")
    if S.primary_at(arm_name) == 1200:  # block-2 amendment: the nominee is judged at 1,200 s, not at the filter
        nominate = (" This is the last round: in your summary also name the one idea (node id) you nominate for the "
                    "fresh-topology confirmation (judged at 1,800 s): the idea with the best case at 1,200 s - "
                    "deepest beyond noise, or level with valley changes that add depth beyond BASE's rerun - not the deepest at "
                    "300 s. Give one line on why.")
    last = nominate if rnd == S.CFG["rounds"] else ""
    if not a["persistent"] or rnd == 1:
        start = ("Read HX6-BRIEF.md first, then the lab records (`lab whoami`, `lab idea tree`)." if rnd > 1 else
                 "Read HX6-BRIEF.md first. This is the first round; the idea tree holds only BASE.")
        return f"{head} {start} {quota} {end}{last}"
    return f"{head} The next round is open. {quota} {end}{last}"


def continue_message(arm_name, rnd, why):
    return (f"[HX6 round {rnd}, arm {arm_name}] The round is not finished: {why}. Continue until it is, then end with "
            f"`HX6 ROUND {rnd} DONE`.")


def selfedit_message(arm_name, rnd):
    return (f"[HX6 self-edit window after round {rnd}, arm {arm_name}] You may now edit HX6-BRIEF.md (not its Rules "
            "section) and .claude/skills/l2d-research/ so that later rounds go better. Submit no runs. Reply with "
            "`HX6 EDIT DONE` and one line per change.")
