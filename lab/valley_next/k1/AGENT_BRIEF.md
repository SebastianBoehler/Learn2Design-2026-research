# K1 agent cell: operator's brief

For whoever sets up the agent cell. The agent itself gets [AGENT_TASK.md](AGENT_TASK.md) and its rejects file
and nothing else from this directory. This brief and the protocol describe the other cells, so an agent that
reads them has been shown what it is compared with.

## Setup, per case

1. `.venv/bin/python -m lab.valley_next.k1.export_rejects RUN_DIR` writes
   `fused2/valley-20261212/k1/agent/rejects-t<topology_seed>.json`. It holds the 96 reject designs with their
   loss and feasibility, parameter names, bounds and scales. It holds no lane numbers, no optimizer seed and
   nothing of the survivors.
2. Start one fresh agent session per case. Its context is `AGENT_TASK.md`, the case's rejects file and the
   path of the starts directory. A session that has read the December 12 notes, `STATUS.md`, this brief or the
   protocol is not fresh: those quote donor statistics and the other cells' construction.
3. The agent writes `k1-agent-r1/t<topology_seed>.json` and runs `lab.valley_next.k1.validate`. Record the
   printed SHA-256, the session's wall time and its transcript.
4. All round-1 hashes of a wave of cases are recorded in `STATUS.md` before any K1 result of any case in the
   wave is pulled, and before the agent of a later case starts.
5. The start set is copied to the cluster with the other cells' and runs with the same flags as cell A.

## What is matched, and what is not

Matched with the algorithmic cells: the job (96 lanes, the same cuts, 96,000 rows, the same topology and
optimizer seed, so the same lane streams) and the number of objective evaluations on the target topology
before the job, which is zero.

Not matched: information. The agent has physics knowledge and whatever its model learned in training, the
simulator sources, the two development runs and b178, and each reject's loss and feasibility, which the
algorithmic cells do not use. The algorithmic cells in turn encode choices made by people who had seen donor
statistics. The cell therefore measures what an agent with general knowledge does with the rejects. It does
not measure the value of the rejects alone.

The limits in the task are instructions; nothing enforces them. A worktree that contains only the allowed
run directories makes the limit on run data physical. In either case the transcript is checked against the
task's list, and the report says what was read.

## Rounds

Round 1 is the only round that enters the contrasts. In a later round the agent may read the `result.json`
and query logs of its own earlier K1 jobs for that topology and write `k1-agent-r<round>`; `validate`
requires `provenance.round` to equal the directory's number. Later rounds are an adaptive arm and are reported
against the rows of all the agent's rounds so far (96,000 per round).

## Reported with the result

The agent and model, wall time per case, objective evaluations it made (expected zero), its inputs, its own
account of the method, any departure from the task found in the transcript, and whether the session was fresh.
