# HX6 launcher (parent thread)

Protocol: `docs/research/2026-11-30-hx6-protocol.md`. Block 2 (A2, B2, C2, Galvani) follows the protocol's "Amendment for
block 2" (December 1): 1,200-s primary read with the pass gate, 250k compaction window, L7 left out of the lesson
fraction; the per-block values live in `study.json` `block_overrides`. Set block 2 up only after the owner has checked
subscription usage. All commands run from the main checkout with
`.venv/bin/python -m lab.hx6 ...`. Nothing here touches a cluster; the arms' own `lab` calls do, within their quota.

## 1. Set up the arms (once)

```bash
.venv/bin/python -m lab.hx6 setup A1   # likewise B1 C1, later A2 B2 C2 (and Bp1 only if chosen)
```

Each creates `~/Documents/GitHub/l2d-hx6/<arm>/` (detached worktree at HEAD = the protocol commit), its namespace
`hx6-lab/`, the brief `HX6-BRIEF.md`, the skill, `bin/lab` and `.claude/settings.local.json`, and records
`hx6-lab/_hx6/setup.json`. Check one arm before launching: `cd <worktree> && bin/lab whoami && bin/lab idea tree`.

## 2. Start a round

```bash
.venv/bin/python -m lab.hx6 open B1    # prints the round message
```

- **Round 1, every arm:** `t3_thread_launch` with `title: "HX6 <arm>"`, `message: <round message>`,
  `workspaceStrategy: {type: "existing_worktree", worktreePath: "<worktree>"}`, `modelSelection: {model:
  "claude-opus-5-5"}`, `runtimeMode: "full-access"` (the worktree's deny rules still apply). Keep the thread id.
- **Later rounds, B / C / Bp:** `t3_thread_send` to the same thread, `mode: "queue"`.
- **Later rounds, A (fresh):** `t3_thread_send` to the arm's thread with `freshContext: true` (a new provider session,
  like /clear), `mode: "queue"`.

## 3. End a round

When the arm replies `HX6 ROUND <n> DONE` (use `t3_thread_wait`):

```bash
.venv/bin/python -m lab.hx6 check B1   # DONE-READY, or a continue message to send (mode queue)
.venv/bin/python -m lab.hx6 probe B1   # send this as the next message (mode queue), wait for the JSON reply
.venv/bin/python -m lab.hx6 close B1   # archive, scores, transcript and probe measures -> archive/<arm>/rounds/rNN.json
```

`close` finds the session files under `~/.claude/projects/<worktree slug>/` touched since the round opened; pass
`--transcript FILE ...` if a session lives elsewhere. Only Bp arms: `python -m lab.hx6 selfedit Bp1` between `close`
and the next `open`, send it, wait for `HX6 EDIT DONE`.

Then commit `.journal/day-review-20261011/fused2/data/hx6-20261130/<arm>/` (only these paths) and push to `origin` (the public research repository) when the owner has authorized pushes.

## 4. Watch and stop

`python -m lab.hx6 status` shows every arm's round and quota use; `python -m lab.hx6 analyze` prints the per-round
tables and block contrasts. Audit hits in a round record mean the arm read or ran something outside its isolation;
report them, do not edit the record. Stop only by the protocol's operational rules. After round 10, confirm each arm's
nominated idea on fresh set 4 from the main lab namespace (same cluster, BASE confirm control) as one batch per idea.
