# `lab`: research toolkit for coding agents

This toolkit is for any agent harness (Claude Code, Codex, T3 Code and others) that is searching for better
global-search methods for Learn2Design. It does not run an agent loop. It gives you tools to check your own
results, record the lineage of your ideas, and see how much of the idea space and the design landscape you have
covered. That last part matters most: our recurring failure mode is refining one narrow idea for many rounds while its
gains stay inside the noise (HX1–HX5, `docs/agents/research-approach.md`).

```
bin/lab <command> [--json] [--author "<harness> <model>"]    # = .venv/bin/python -m lab.agentkit
```

The toolkit is plain CLI scaffolding with no harness dependency. It works the same from Claude Code, Codex, T3 Code
or a shell, and mixed harnesses can share one tree. Set `LAB_AUTHOR` (or pass `--author`) to free text naming your
harness and model; every node, note, close and literature source records it. Your harness supplies web search and
literature research. Use them between runs, and ground each idea in sources recorded with `lab lit`.

Everything repository-specific is in one project config, `lab/agentkit/project.json` (override it with
`$LAB_CONFIG`). The config holds data paths, case sets and stages, the BASE method, the noise-calibration source,
the leaders, cluster identity and caps, the deploy manifest and protected job names. The Python code is generic. The
cluster scripts `galvani/job.sbatch` and `submit.sh` carry the same cluster values, because Slurm needs literal
`#SBATCH` lines. The agent skill lives in `.claude/skills/l2d-research/` (`SKILL.md` and `references/`) and refers
only to the `lab` command.

## Goal

The target is a lower mean best feasible loss at four hours on unseen topologies. Use the earlier
checkpoints to describe convergence. The screen's primary horizon is **1,200 s** (owner decision, December 1).
Several HX6 block 1 and lab gains at 300 s did not persist at the primary horizon. BASE scales its schedule to
the budget, so a 1,200-s screen compresses the schedule by 12×. Use native runs for four-hour comparisons.
Use matched query counts to diagnose slow starts in query-based schedules.

Global40 (GS1-G, Galvani, about −0.662 at four hours) is the toolkit's BASE. Eight complete reskeep256
batches on the same ten Round 4 topologies averaged −0.741 at four hours of Objective time (range −0.756 to
−0.723). These are repeated development draws across three clusters, using lib-v5 or lib-v6. The official
top three scored −0.935, −0.915 and −0.904. See [STATUS](../../STATUS.md) for the readout and
the [VALLEY paper](https://arxiv.org/abs/2612.12932) for the first-place method. `bin/lab gap` shows local
and official curves. Check per-checkpoint coverage before comparing means. Earlier official checkpoints are
upper bounds. Global40 starts reporting full-grid scores only after its coarse phase.

## Evaluation contract and noise

- **Method.** Two kinds are supported. A `search` method is a Python module with `search(ctx)`, and optionally
  `prepare(train)`. It replaces global40's racing module: it runs from clock start to 0.40 of the budget, and then
  the frozen hand-over and S2fTX refinement take over (`lab/hx5/hx5_runner.py`, lib-v5, HX1 Context API, HX1
  sandbox rules). The base is `steered-r14.py`. A `runner` method is a complete runner script that takes the
  CT1/S2fTX flags (`--topology-seed --optimizer-seed --out --budget --k-steps 32 --commit-rows 4 --eval-equivalent
  --library assets/lib-v5.json` plus `--flags`) and writes `<out>/result.json` in the fused_runner schema.
  `lab/gx1/gx1_runner.py` shows the pattern.
- **Stages.** The comparison stages are:
  - `screen`: 12 development topologies (R3 c1–c5, c7–c9; fx-c1..c4), default seed 1, 1,200 s.
  - `confirm`: fresh set 4 (f4-c1..c10), seeds 1 and 2, 1,800 s. Enter through `lab confirm`.
  - `r4`: the ten official Round 4 cases with their official seeds, 14,400 s.

  `harvest` and `harvest2` collect four-hour endpoints on their own donor-harvest panels.
  The toolkit defaults to Galvani A100 and also supports Leonardo A100 and Ferranti H100. Scores use local
  Objective time. Record compilation and overhead separately when comparing with organizer runs.
- **Value.** The value of a run is its best feasible loss at the budget on the objective clock. A failed run has no
  value at its final horizon. At intermediate checkpoints the score reports available pairs and missing values.
- **Control.** The control is BASE (node `i000`) on the same cluster, stage, budget, cases and seed keys, with the
  same recorder setting. The unrecorded Galvani screen also uses HX5's `screen-ref`.
- **Noise.** The default Galvani screen null reruns BASE on 12 topologies. σ is the SD of same-code differences
  per topology, about 0.08 at 1,200 s. Read `lab noise` for the calibration and source used in a comparison.
- **What `lab score` reports.** It reports d (method − BASE, mean over topologies), a bootstrap 95 % CI, the noise SE
  = σ/√pairs, d/SE, and the topologies won. It prints **WITHIN NOISE** when the CI contains 0 or |d| < 2 SE. With
  12 screen topologies the SE is about 0.023, so a screen effect smaller than about 0.05 is not resolved.
- **Horizons and the pass gate** (`lab/agentkit/gate.py`, project config `score`). Without `--at`, `lab score B`
  reports the stage's **primary horizon** first (screen 1,200 s, confirm 1,800 s, r4 4 h), then the secondary reads
  (300 s for screen, 1,200 and 300 s for confirm, 1 h and 15 min for r4), then a gate and a label when applicable. Use the 300-s read as a cheap
  screen filter for broken or slow ideas. The gate is **pass** when the idea is deeper than BASE beyond noise
  at the primary horizon, or when it is level there (not shallower beyond noise) and the recorded `lab basins` split
  at that horizon has its valley-change component below zero beyond the on-cluster BASE-rerun null (CI upper bound
  below 0 and the estimate below the null's interval). It is **pending** while a level idea has no basins split,
  and **fail** otherwise. An idea deeper beyond noise at 300 s but not at the primary horizon gets the label
  **early-polish-only**. The label records the checkpoint pattern. Inspect endpoint overlap and ancestry to test a mechanism.
  `--record` saves secondary reads first and the primary read last, with the gate and label. `--at S` gives one horizon.
- **Polish vs valley change.** `lab basins B [--at S] [--record]` (or `lab score B --basins`) pairs each run with
  its BASE control and compares endpoint routes. The default `auto` uses `share` when diagnostics are available
  and falls back to parameter distance otherwise. The `share` criterion labels a pair as the same route when
  overlap of per-component hard-side carrier-power shares is at least 0.5 (ST1 diagnostics cached in
  `data/lab/diag/`). ST1's known same-routing arms overlap 0.70-0.99 with their starts; the older
  `route` rule (family + legs > 1 MW) flips on 3/10 pure-polish pairs, and unit distance < 0.05 never holds even for
  BASE against its own rerun. d splits additively into polish (same basin) + valley change (to a deeper or a
  shallower valley), with bootstrap CIs over topologies. The tool shows a matched BASE-rerun null when available
  (`lab basins --null`). This diagnostic uses budget endpoints, including with `--at`.
  `--record` puts the split on the node (`idea tree`) together with the null's valley-change component, which the
  pass gate reads; `lab review` warns `gain-mostly-polish` when polish carries most of a gain, and notes when valley
  changes do.
- **Horizons.** A 1,200-s screen does not settle 4 h, and a 300-s read does not settle 1,200 s. Use `lab convergence`
  to see whether runs were still improving at their end. Use `r4` for native four-hour comparisons when authorized,
  including methods the screen cannot judge. The default r4 stage runs the official seeds. Repeating those seeds
  measures run variability; for new optimizer-seed draws, record the seeds in the runner and match the controls.

## Guardrails (enforced by the tool)

- **Galvani share.** Runs enter Slurm only while our running Galvani jobs (all campaigns) plus lab jobs pending in
  Slurm stay within `galvani.running_cap_all_campaigns` (36), and lab's own pending-or-running jobs stay
  within `galvani.lab_max_inflight` (34 in the checked-in config). The rest wait in the local queue.
  `lab run status` moves queued runs in when there is room. Other campaigns (GX1, HX5, ST2, GM1) share the 36.
- **Only our own jobs.** The tool queries and pulls only job IDs recorded in `fused2/data/lab/runs.jsonl`. It never
  cancels a released job, and it never uses or touches HV1, `r11e*`, `fusion-fulltargets045` or other users' jobs.
- **Submission control plane.** Galvani uses `lab/agentkit/galvani/submit.sh`. Leonardo and Ferranti use
  `lab/agentkit/slurm/submit.sh`. Both scripts submit held jobs with a nonce, keep a no-clobber ledger, verify the job
  with `scontrol` and release that job only (`docs/operations/mlcloud.md`).
- **Source identity.** Every run records its method sha256, git commit and diff hash, and the remote source
  identity. Methods are staged content-addressed (`methods/<sha12>-<name>`).
- **GPU accounting.** GPU-h (Slurm elapsed × 1 GPU) go to `fused2/data/lab/gpu_ledger_<cluster>.json` (Galvani and
  Leonardo A100-h, Ferranti H100-h).
- **Clusters.** `lab run submit ... --cluster leonardo|ferranti` and `lab run route <batch> <cluster> --reason ...`
  send runs to Leonardo (`aifac_p02_1675` only, never `1636`; `guard.leonardo_account` and the controller enforce it)
  or Ferranti (H100). Both use `lab/agentkit/slurm/submit.sh` with the cluster's literal `cluster.env` (the same
  held-submit steps as Galvani), byte copies of GS1-G's engine trees and a venv whose pip freeze equals GS1-G's
  (`lab run identity --cluster C` refuses otherwise). Each extra cluster is pumped within its own caps
  (`clusters.*.lab_max_inflight`, `user_job_cap`). Routing a batch that already has jobs re-plans it as a new batch on
  the target cluster, so a batch never mixes clusters. `lab score` pairs a batch only with BASE runs on its own
  cluster: an extra cluster needs its own BASE batches (two give its own noise sigma; until then the Galvani sigma is
  used and labelled TRANSFERRED). Ferranti's H100s evaluate faster, so its horizon values are not Galvani's.
- **Holdout limit.** `lab confirm` allows at most 2 confirm calls per idea. It needs a screen that passes the gate
  at 1,200 s (or `--force` with a logged reason); a gain seen only at the 300-s filter does not qualify. Every
  request is logged in the tree before anything is submitted. `lab confirm iNNN --read` scores at 1,800 s with
  1,200 s and 300 s beside it.
- **Submission authority.** Use the toolkit for authorized cluster work. Codabench changes require separate
  approval under [AGENTS.md](../../AGENTS.md).

## Archived search microscope

Use `bin/lab microscope <run-dir> --at 10800 --window 3600` to inspect the hour before objective second 10,800.
The command reads `result.json` in the run directory and the recorder files in its sibling `<run-dir>.rec`.
With `--json`, it returns each available slot snapshot and the best feasible loss at both window boundaries.
Slot positions describe a snapshot. They do not identify a lineage across snapshots. Logged evaluation counts cover
the Objective archive. Exact replay, candidate ancestry, and private evaluation counts require instrumentation
that the current archive lacks. The microscope makes no scheduler calls.

## Literature and anti-narrowing review

- `lab lit add --title ... --ref <URL|arXiv id> --claim "<one line>" [--family f] [--idea iNNN]` records a
  source. `lab lit link L001 iNNN` attaches a source to a node, `lab idea new ... --lit L001` does the same at
  creation, and `lab lit list [--idea iNNN]` lists sources. `lab explore` and `lab review` show which families
  have literature support.
- `lab review` (run it every few nodes) prints coverage per family (nodes, longest horizon, rejections, sources)
  and advisory warnings for our failure modes:
  - `tunnelling`: the last 5 nodes descend from one non-BASE node.
  - `one-family` / `concentration`: the last 5 nodes share a family, or one family holds most nodes.
  - `noise-chasing`: lineages continued from within-noise screens.
  - `incumbent-comparison`: child-parent gains within noise, or hypotheses phrased against the parent. Judge against
    BASE.
  - `untried-families` / `short-horizon-rejections`: a short screen does not reject a four-hour family.
  - `no-literature`.
  - `basin-collapse`: lab endpoints share basins; this check needs cached bounds.
  - `gain-mostly-polish`: a recorded `lab basins` split where same-basin pairs carry most of a gain.
  - `early-polish-only`: nodes deeper beyond noise at the 300-s filter but not at 1,200 s.
  - `selection-schedule-only`: the last 5 nodes only select, prune or reschedule (racing, refinement, restarts,
    multi-fidelity) instead of changing starts or structure.

  It ends with a recommendation: **DIVERGE** (draft in an untried family, research it first, prefer ideas that
  change starts or structure), **CHECK** (a level node without a basins split: run `lab basins --record`) and/or
  **DEEPEN** (confirm a node that passes the gate when that screen fits the method). These
  are advice, not blocks. Only the cluster caps and the confirm/holdout limits (with the gate) are enforced.

## The loop

1. **Orient.** Run `lab idea tree`, `lab review`, `lab explore` and `lab gap`. Read the families' prior work and
   what is under-explored. Research the under-explored directions on the web and in the literature, and record what
   you use with `lab lit add`.
2. **Propose.** Run `lab idea new "<title>" --hypothesis "<falsifiable claim>" --family <f> [--family <g>]
   [--parent iNNN] --method <file> --lit L00k`. If no family fits, add one with `lab family add <name> --desc ...`.
3. **Run.** For authorized batches use `lab run submit iNNN [--cases ...] [--stage screen|r4]`. Try `--dry-run`
   first. Use `--seeds 1,2` for extra screen seeds. Smoke-test a few cases before running the planned panel.
4. **Wait.** Call `lab run status` (it also pumps the queue) and `lab budget`. A screen run takes about 35 min of
   wall time once it starts.
5. **Score.** Run `lab run pull --batch B`, then `lab score B --record` (1,200 s primary, 300-s filter, gate and
   label on the node), `lab basins B --record` (polish vs valley change; the gate's second route) and
   `lab convergence B`.
6. **Decide.** `lab idea note iNNN "<lesson>"`. Then branch a child for a concrete next step, or close the node:
   `lab idea close iNNN rejected|abandoned --reason "<evidence>"`. If the screen was within noise, do not keep
   tweaking constants on the same lineage. Move to another family; `lab explore` warns when you concentrate.
7. **Confirm.** Only after a screen that passes the gate: `lab confirm iNNN --reason "<why>"`. When it is done, run
   `lab confirm iNNN --read`. Close as `confirmed` only on a read confirm whose CI excludes 0.
8. **Coverage.** `lab explore --design --bounds` shows endpoint basins per topology. Add `--power` for ST1
   power-route families (slow, CPU). Use it to check whether a method finds *other* basins or only the same ones
   more often.

## Files

| what | where |
|---|---|
| idea tree (append-only) | `.journal/day-review-20261011/fused2/data/lab/ideas.jsonl` |
| agent-added families, literature | `.../data/lab/families.jsonl`, `.../data/lab/lit.jsonl` |
| run queue / submitted jobs | `.../data/lab/queue.jsonl`, `.../data/lab/runs.jsonl` |
| raw results | `.../data/lab/raw/<batch>/<case>-s<seed>/result.json` |
| GPU ledger, source identity | `.../data/lab/gpu_ledger_galvani.json`, `.../data/lab/galvani-source-identity.json` |
| remote root | Galvani `/mnt/lustre/work/gehler/gfh527/learn2design/sb/lab` |

Record the method and decision in the toolkit. Follow [AGENTS.md](../../AGENTS.md) for authorized pushes
to `origin`. Never `git stash` or reset in this shared checkout.
