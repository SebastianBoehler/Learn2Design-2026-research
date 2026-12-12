# Task, round 2: revise your 96 start designs after seeing your own job

You wrote 96 start designs for one interferometer topology in round 1 (`AGENT_TASK.md`). They ran as one job.
You now get that job's full record and write a revised set of 96, which runs as an identical job. The goal is
unchanged: the lowest best feasible loss the job reaches. Round 2 is an adaptive arm: it is reported against
the rows of both your rounds (96,000 each), not against the single-round cells.

`AGENT_TASK.md` still applies in full: read it first. Its job description, input, output format, value rules,
validator and every "must not" stay in force, with the changes below.

## What is new for you

Your round-1 directory (given with this file) holds:

- your round-1 start file, as validated;
- `result.json` of the round-1 job: per lane (`lanes`, in the order of your 96 designs) its `state`, `queries`,
  `final_loss`, `final_feasible`, `final_bounded` (the accepted point at the lane's last query), `rejected`,
  `radius`; the job's `best` and `best_bounded`; the `phase_log` and timing;
- `queries.jsonl.gz` of that job: one row per objective query with `lane`, `lane_queries`, `loss`,
  `sensitivity`, `penalty`, `feasible`, `accepted`, `rho`, `radius` and the lane's running `best`.

Lane numbers equal row indices of your start file. The cuts kept the better 48 lanes after 500 queries and the
better 24 after 1,000; the 24 finalists stopped at 2,000.

Use the record to find out what worked and what did not: which of your starts descended, which stalled and
where, whether feasibility, the box faces you placed them on, the recipe or the reject they came from predicts
depth. Then change what the evidence says to change. Re-using finalists' end points (`final_bounded`) as starts
is allowed; say how many you re-use, since a re-used point carries its round-1 queries with it.

## What changes in the rules

- **No objective evaluations on any topology**, including other topologies and proxies. The job is your only
  evaluation channel. Report `objective_evaluations: 0`.
- Allowed run data: your round-1 directory only. The development directories that `AGENT_TASK.md` allows
  (`b173-…/r4-c1-*`, `r4-c2-*`, `b178-…`) are no longer allowed, and no other cell's job, start file or result
  for this or any topology.
- Output: `k1-agent-r2/t<topology_seed>.json` in your starts directory, with `"round": 2` in `provenance` and
  your round-1 start file and job record listed in `inputs`. In `method`, state what you learned from round 1
  and what you changed because of it.
- `wall_seconds` runs from first reading this file.

Validate as in round 1, report the printed `sha256` and stop.
