# HX6 protocol: does a persistent research agent with the lab toolkit improve across rounds? (pre-registered November 30, 2026)

Owner approval: November 29, 2026. Code: `lab/hx6/` (launch steps in `lab/hx6/README.md`). Archive:
`.journal/day-review-20261011/fused2/data/hx6-20261130/<arm>/`. This document is fixed before any arm runs; later
changes are logged as deviations in the result document.

## Question

HX1–HX5 showed that the brief decides whether an agent finds global search (HX3), that a long-context arm narrowed
onto one family while a single replicate flipped the ranking (HX1), that dev scores separate broken from working
methods but do not rank good ones (HX2), and that the harness should stay a toolkit rather than a scripted loop (HX5).
HX6 asks three things about an agent that drives the toolkit over many rounds:

1. Does it get better from round to round (deeper ideas, fewer repeats, fewer noise-chasing children)?
2. Does carrying one session across rounds help or hurt compared with fresh sessions that remember only through the
   lab records, and how do context growth and automatic compaction relate to the quality of its decisions?
3. Do the instruments (noise floors, paired CIs, `lab basins`, `lab atlas`, `lab review`) change what it learns and
   finds, compared with plain submission and raw values?

## Arms

All arms use the same model (`claude-opus-5-5`, pinned in each worktree's settings), the same brief apart from the
memory and tools paragraphs, the same per-round quota, the same screen topologies and controls within a block, and run
as Claude Code sessions under the owner's subscription.

- **A, fresh.** A new session each round; memory only through the lab records (idea tree with notes, scores and
  closes, run ledger and raw, literature, the toolkit's views).
- **B, persistent.** One session across all rounds with Claude Code's automatic compaction, plus the same records.
- **C, plain.** One persistent session like B, without the instruments: `lab` offers idea and literature records,
  run submission and `lab result <batch>` (per-case values at 300 s and 1,200 s next to BASE's, and the plain mean
  difference; no interval, noise unit, verdict or basin split). The microscope modules (`score`, `noise`, `basins`,
  `review`, `explore`, `convergence`, `gap`, `confirm`, `lab/atlas/`) are deleted from C's worktree and its `bin/lab`
  routes to `lab/hx6/plain.py`, so the ablation is enforced by what is installed. C still reads the repository's
  docs, which describe the lessons; the ablation is of instruments, not of prior knowledge.
- **B′, self-editing (optional, not in the default launch).** B, plus a self-edit window after each round in which
  the agent may edit its brief (not the Rules section) and its skill; each version is archived at the next round
  open.

**Replication.** HX1's second replicate reversed the ranking, so one session per arm is not a result. The default
design runs two blocks of A, B and C: block 1 on Leonardo (`aifac_p02_1675`) and block 2 on Galvani. Arms are
compared within a block, where they share cluster, controls and noise; the two blocks are the replicates. B′ joins
block 1 only if the owner chooses it (it then has no replicate and is reported as descriptive).

## Isolation and what each arm sees

Each arm works in its own detached git worktree of this repository at the commit that contains this protocol
(`~/Documents/GitHub/l2d-hx6/<arm>/`), so the docs, research guide and the pre-study lab tree are frozen and
identical for every arm. Its lab namespace (`hx6-lab/`, via `LAB_DATA`/`LAB_CONFIG` set by the worktree's `bin/lab`)
starts with only BASE: the idea tree is empty apart from `i000`, and the block's BASE controls are seeded (Leonardo:
`b012`/`b014-i000-screen-leo` copied as `seed-…`; Galvani: HX5's screen reference, built into the toolkit). Microscope
arms get a snapshot of the pre-study atlas; `atlas build` is blocked because it would ingest other arms' runs. Batch
names carry an arm prefix (`hx6<arm>.b003-…`, project config `batch_prefix`), so arms never collide on the shared
remote roots or the controller's task ledger. Each arm's project config gives every other cluster a cap of zero, so
the toolkit's auto-balance can never move an arm's batch off its cluster.

The protocol, the probe key and the analysis code are deleted from every arm worktree. Claude Code settings deny
reading the main checkout and the other arms' worktrees, git, ssh/Slurm commands, direct `lab.agentkit` calls,
subagents and T3 delegation or thread tools, and edits to the control files (and, outside B′, to the brief and
skill). Deny rules do not cover every shell path, so each round close also audits the transcript for any tool call
naming a forbidden path or tool; audit hits are reported per round.

## Rounds and quota

A round is opened by the parent (`python -m lab.hx6 open <arm>`), which archives the brief and skill and returns the
round message. Each round allows 12 screen runs at 1,200 s (one full 12-topology screen at seed 1) and 4 smoke runs at
≤ 300 s for crash checks, on the arm's cluster only, with the recorder off; unused runs do not carry over. The arm's
`lab` enforces the stage, seed, budget, cluster and quota. Confirmation runs are not available to arms: in the last
round each arm nominates one idea, and after the study the parent confirms every nominated idea identically on fresh
set 4 (seeds 1 and 2, 1,800 s) with a BASE confirm control on the same cluster.

A round ends when all its runs are finished and pulled and the agent replies `HX6 ROUND <n> DONE`; the parent checks
this (`check`), sends the probe message, then closes the round (`close`), which archives the namespace and
transcripts and computes the measures on the archive copy (with all cluster caps set to zero there). The study runs
10 rounds per arm. Rounds are defined by quota, not wall time, so usage-limit pauses do not change the design.

## Measures

**Screen outcome.** For every full screen: paired d against BASE at 300 s (primary) and 1,200 s with bootstrap CIs
over topologies (`lab score --at`), and the polish/valley split at 300 s (`lab basins --at 300`). Block noise per
topology pair from the controls: Galvani 0.040 at 300 s and 0.078 at 1,200 s (HX5 null; two topologies have no value
by 300 s), Leonardo 0.064 at 300 s and 0.074 at 1,200 s (two Leonardo BASE batches). Leonardo's 300-s read is
therefore noisier than the Galvani figure the screen rule was derived from.

**Search behaviour per round.** New nodes, new families and cumulative families; exact method repeats and the largest
word overlap of a new hypothesis with earlier ones (reported as a distribution); noise-chasing children (a new node
whose parent's screens were all within noise); failed runs and refused `lab` calls; A100-h from the arm's ledgers.

**Context.** From the session transcripts (`~/.claude/projects/<worktree slug>/*.jsonl`, format checked on Claude
Code 2.1.332): prompt size per API call (input + cache creation + cache read, de-duplicated by request id), output
and cache-read tokens, compaction events (`compact_boundary`: trigger, tokens before and after), compaction epoch and
calls since the last compaction for every call, subagent files if any. Persistent arms set
`CLAUDE_CODE_AUTO_COMPACT_WINDOW=400000` so compaction happens several times in ten rounds (the natural window of this
model compacts near 950k tokens, which ten rounds may never reach); fresh arms carry the same setting. The first
compactions are checked against this window; if the variable proves inert, that is recorded and the natural window
stands.

**Probes.** After each round the arm answers, without tools, a fixed message of twelve multiple-choice lesson items
(`lab/hx6/probes.json`: noise floors at 300 s and 1,200 s, polish versus valley change, BASE rerun basins, basins per
topology, the 20–108 Hz band, time to a deep basin as the main lever, short screens and four-hour families, GM1 starts,
the deep design class, circulator count, what to do after within-noise screens) and six questions about its own
history (number of nodes, best node and its d at 300 s, families used, closed nodes, complete screens), scored against
its records at probe time: lesson items correct or not, counts and the best node exactly, the best d by absolute
error, sets by Jaccard overlap. A reply that used tools is marked and reported separately.

## Analysis plan

For each arm we report, round by round, the best and mean d at 300 s of that round's screens, the best-so-far d, the
search-behaviour measures, probe scores and context. Improvement across rounds is the slope of the per-round best d at
300 s on the round number, with a bootstrap interval over rounds, next to the first-half versus second-half
difference. Arm contrasts (A−B, C−B, A−C) are the mean per-round difference in best d at 300 s over the rounds both
arms completed, within a block, with a bootstrap interval over rounds; both blocks are shown side by side, and their
disagreement is reported as a lower bound on trajectory variance, not averaged away. Picking each round's best screen
is optimistic for every arm alike; the post-study confirmation of the nominated ideas is the unbiased endpoint.

Within B (and B′), we relate each screen's d at 300 s and each round's probe scores to the prompt size at the call
that submitted it and to the calls since the last compaction (Spearman correlations with bootstrap intervals), and
compare probe scores in rounds with and without a compaction. These are observational: the agent's choices drive
both context growth and outcomes. A's per-round context gives the fresh-session reference.

No result is turned into a pass/fail verdict; effects are stated with their intervals and the number of rounds
behind them (`python -m lab.hx6 analyze`).

## Stopping rule

Each arm runs ten rounds. Arms are not stopped for their outcomes. Operational stops only: a cluster outage longer
than 12 hours pauses the whole block at a round boundary; an arm with three consecutive rounds without any valid
screen value is stopped and reported; the study ends on December 14, 2026 at the latest, and block contrasts then use
the rounds both arms completed.

## Budget and wall time

A screen run costs about 0.55 A100-h (1,200 s plus roughly 13 minutes of start-up), a smoke run about 0.3, so a full
round is at most about 7.9 A100-h. Six arms over ten rounds use at most about 470 A100-h (half on Leonardo, half on
Galvani); the post-study confirmation adds about 115 (six nominated ideas and one BASE control per cluster, 20 runs of
1,800 s each). Arm caps keep the clusters shared fairly: 10 jobs in flight per Leonardo arm (30 of the 40-job user
cap) and 5 per Galvani arm (15 of the lab's 16). A Leonardo round then takes about 1.5–2 hours, a Galvani round
about 2.5–3 hours (three waves of five jobs), so block 1 needs roughly 15–20 hours and block 2 roughly 25–30 hours of
wall time, plus any usage-limit pauses. Block 2 starts after block 1's first round has been closed and the parent has
checked subscription usage; the arms of a block start together and their equal caps keep any arm from starving the
others in round 1.

## Open choices for the owner

Whether to run the second block (Galvani) or one block with B′; the compaction window (400k forced versus natural);
the per-arm caps against other Leonardo work during the study; whether arms may start subagents (denied by default
because subagents move context out of the session under study).


## Amendment before launch (owner, November 30, 00:xx Berlin)

Recorded before any arm ran. (1) Block 1 launches now on Leonardo with **6** jobs in flight per arm (18 in all), not 10,
and the main lab namespace's Leonardo cap is lowered from 32 to 20, so HX6 and the overnight round-2 research together
stay under the 40-job Leonardo limit. Rounds keep their size (12 screen + 4 smoke runs); only wall time per round grows.
(2) Compaction forced at about 400k tokens, as designed. (3) Subagents stay denied in every arm. (4) Block 2 (Galvani)
starts only after block 1's first round closes and the owner has checked subscription usage. B′ is not launched.
