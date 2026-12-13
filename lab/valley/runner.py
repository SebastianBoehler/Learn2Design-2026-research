"""Research runner for a paper-based, VALLEY-inspired Learn2Design pilot."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import sys
from time import perf_counter

if not __package__:  # Lab runner methods are also launched by script path.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import jax
import numpy as np

from lab.valley.evaluator import Evaluator, chunk_limit, make_objective
from lab.valley.branch import BRANCH, BranchingAllocation, branch_problem
from lab.valley.chart import chart_uniform
from lab.valley.lanes import Allocation, Lane, RecyclingAllocation, Sample
from lab.valley.probe import PROBE, ProbeAllocation, probe_problem
from lab.valley.secular import FALLBACKS
from lab.valley.starts import FUSED, SYMMETRY, file_starts, make_starts, pair_key, start_file_path, uniform_starts
from lab.valley.step import ADAM_LRS, ADAM_MODES, AdamStep, ValleyStep


def scalar(value):
    return float(value) if value is not None and np.isfinite(value) else None


def now():
    return datetime.now(timezone.utc).isoformat()


RECYCLE = dict(slots=24, settle_window=16000, settle_tolerance=3e-4)  # Dec 12 replay: window 16k, tolerance 3e-4
MAX_LANES = 1536  # the paper uses 48; wider arms spend a fast core's extra queries on more starts


def parse_rungs(value):
    if value == "none":
        return ()
    # ':' is the cluster form: sbatch --export splits on ',' and would drop every rung after the first (b164, b165)
    values = tuple(map(int, value.replace(":", ",").split(",")))
    if not values or values[0] <= 0 or tuple(sorted(set(values))) != values:
        raise argparse.ArgumentTypeError("rungs must be increasing positive integers (',' or ':' separated), or 'none'")
    return values


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--topology-seed", type=int, required=True)
    p.add_argument("--optimizer-seed", type=int, required=True)
    p.add_argument("--budget", type=float, required=True, help="seconds on the scored Objective clock")
    p.add_argument("--max-evals", type=int, help="maximum number of Objective rows, including starts and probes")
    p.add_argument("--out", type=Path, required=True, help="directory for result.json and queries.jsonl.gz")
    p.add_argument("--library", type=Path, default=FUSED / "data/assets/lib-v6.json",
                   help="named donor JSON or public dataset.h5")
    p.add_argument("--starts", choices=("donors", "uniform", "chart-uniform", "file"), default="donors",
                   help="donors: library transplants (paper); uniform: donor-free draws inside the parameter box; "
                        "chart-uniform: donor-free draws uniform in chart coordinates (mirror and squeezer pairs uniform in "
                        "polar radius and angle); file: one bounded design per lane from --start-file")
    p.add_argument("--start-file", metavar="NAME",
                   help="file: bare name in the starts directory ($VALLEY_STARTS, else starts/ beside the engine "
                        "tree). NAME.json is one file; any other NAME is a set, NAME/t<topology-seed>.json")
    p.add_argument("--allocation", choices=("halving", "recycle", "probe", "branch"), default="halving",
                   help="halving: the paper's rungs; recycle: one cut at the single --rungs value, --slots "
                        "finalists, settled finalists hand their slot to the best paused lane; probe: coarse-grid "
                        "descents pick basins, fresh full-grid lanes refine them under --rungs (lab/valley/probe.py); branch: recycle "
                        "plus periodic copies of the best finalists into the worst slots (lab/valley/branch.py)")
    p.add_argument("--probe-queries", type=int,
                   help=f"probe: coarse queries per surviving probe lane (default {PROBE['probe_queries']})")
    p.add_argument("--probe-rungs", type=parse_rungs,
                   help="probe: coarse halving rungs, ':' separated or 'none' (default 500:1000)")
    p.add_argument("--probe-seconds", type=float,
                   help="probe: scored-clock limit of the probe stage (default a quarter of --budget)")
    p.add_argument("--basins", type=int, help=f"probe: distinct endpoints refined (default {PROBE['basins']})")
    p.add_argument("--per-basin", type=int, help="probe: full-grid lanes per basin (default 1)")
    p.add_argument("--basin-jitter", type=float,
                   help="probe: chart-coordinate Gaussian jitter for the extra lanes of a basin (default 0)")
    p.add_argument("--basin-separation", type=float,
                   help=f"probe: minimum RMS distance between basins in the unit box (default {PROBE['basin_separation']})")
    p.add_argument("--slots", type=int, help=f"recycle: finalist slots after the cut (default {RECYCLE['slots']}; "
                                            "a multiple of --chunk keeps every call full)")
    p.add_argument("--settle-window", type=int,
                   help=f"recycle: queries over which a finalist must gain (default {RECYCLE['settle_window']})")
    p.add_argument("--settle-tolerance", type=float,
                   help=f"recycle: minimum gain over the window (default {RECYCLE['settle_tolerance']}); a finalist "
                        "with no feasible point after a full window also leaves its slot")
    p.add_argument("--branch-every", type=int,
                   help=f"branch: queries per finalist between rounds (default {BRANCH['branch_every']})")
    p.add_argument("--branch-kill", type=int,
                   help=f"branch: worst finalists replaced per round (default {BRANCH['branch_kill']}; 0 is recycle)")
    p.add_argument("--branch-jitter", type=float,
                   help=f"branch: chart-coordinate Gaussian jitter of a copy (default {BRANCH['branch_jitter']})")
    p.add_argument("--branch-cap", type=int,
                   help=f"branch: most slots one family may hold (default {BRANCH['branch_cap']})")
    p.add_argument("--step", choices=("valley", "adam"), default="valley")
    p.add_argument("--core", choices=("reference", "difo"), default="reference")
    p.add_argument("--nfreq", type=int, choices=(50, 10), default=50)
    p.add_argument("--lanes", type=int, default=48, help=f"paper: 48; up to {MAX_LANES} for wide arms on fast cores")
    p.add_argument("--chunk", type=int, help="defaults to 4 on macOS CPU and 12 elsewhere")
    p.add_argument("--eig-update", choices=("secular", "fresh"), default="secular")
    p.add_argument("--rungs", type=parse_rungs, default=(500, 1000, 2000, 4000))
    p.add_argument("--finalist-queries", type=int, default=0,
                   help="per-lane cap; 0 (default) runs finalists to the clock, which gave ~20k on the paper's H100")
    p.add_argument("--finalist-queries-mode", choices=("total", "additional"), default="total")
    p.add_argument("--roughness-scatter", type=float, default=3e-8, help="0 disables roughness probes")
    p.add_argument("--beamsplitter-gamma", type=float, default=np.sqrt(2.))
    p.add_argument("--penalty-weight", type=float, default=1.)
    p.add_argument("--allow-target-donor", action="store_true",
                   help="keep the target's own D4 orbit in the donor pool (leaks on library topologies)")
    p.add_argument("--adam-lr", type=float, default=ADAM_LRS[1], help=f"development grid {ADAM_LRS}; default 0.01")
    p.add_argument("--adam-clip", type=float, default=1., help="global gradient norm before moment update")
    p.add_argument("--adam-mode", choices=ADAM_MODES, default="plain",
                   help="plain: Adam moves on every finite trial; trust: inside VALLEY's acceptance and radius")
    p.add_argument("--k-steps", type=int, default=32, help=argparse.SUPPRESS)
    p.add_argument("--commit-rows", type=int, default=4, help=argparse.SUPPRESS)
    p.add_argument("--eval-equivalent", action="store_true", help=argparse.SUPPRESS)
    return p


class Run:
    def __init__(self, args, result):
        self.args, self.result = args, result
        self.obj = self.chart = self.coarse = self.coarse_obj = None
        self.lanes = []
        self.evaluated = self.coarse_evaluated = self.batches = 0
        self.setup_s = self.scored_wall = 0.
        self.best = None
        self.timing = dict(evaluator_seconds=0., optimizer_seconds=0., chart_seconds=0., compilation_seconds=0.,
                           coarse_evaluator_seconds=0.)
        self.phase_log = result["phase_log"]
        self.curve, self.curve_queries = result["curve"], result["curve_queries"]

    def setup(self):
        started = perf_counter()
        a = self.args
        self.obj, core = make_objective(a.topology_seed, a.core, a.nfreq, a.budget, a.max_evals, a.penalty_weight)
        self.evaluator = Evaluator(self.obj, a.beamsplitter_gamma)
        self.chart = self.evaluator.chart
        target = self.obj._problem.topology_string
        pairs = self.obj.optimization_pairs
        if a.starts == "chart-uniform":
            coordinates = chart_uniform(self.chart, a.lanes, a.optimizer_seed)
            lineage, library = [], dict(kind="chart-uniform", seed=a.optimizer_seed)
        else:
            if a.starts == "uniform":
                starts, lineage, library = uniform_starts(self.obj.bounds, a.lanes, a.optimizer_seed)
            elif a.starts == "file":
                starts, lineage, library = file_starts(a.start_path, a.topology_seed, self.obj.bounds, a.lanes,
                                                       list(map(pair_key, pairs)))
            else:
                starts, lineage, library = make_starts(a.library, target, pairs, self.obj.bounds, a.lanes,
                                                       not a.allow_target_donor)
            coordinates = self.chart.inverse(starts)
        ids = np.random.SeedSequence(a.optimizer_seed).spawn(a.lanes)
        fidelity = "coarse" if a.allocation == "probe" else "full"
        for i, (y, seed) in enumerate(zip(coordinates, ids, strict=True)):
            self.add_lane(y, np.random.default_rng(seed), fidelity)
        self.result.update(core=core, library=library, topology=target, donors=lineage,
                           optimization_keys=list(map(pair_key, pairs)), devices=[str(d) for d in jax.devices()],
                           initial_y_sha256=hashlib.sha256(coordinates.tobytes()).hexdigest())
        if a.allocation == "probe":
            # Same topology, bounds and pairs on the 10-frequency grid; no budget of its own, the wall clock is shared.
            self.coarse_obj, coarse_core = make_objective(a.topology_seed, a.core, 10, None, None, a.penalty_weight)
            self.coarse = Evaluator(self.coarse_obj, a.beamsplitter_gamma)
            if not (np.array_equal(self.coarse.chart.low, self.chart.low) and
                    list(map(pair_key, self.coarse_obj.optimization_pairs)) == list(map(pair_key, pairs))):
                raise RuntimeError("coarse and full objectives disagree on the parameter space")
            self.result["coarse_core"] = coarse_core
            self.allocation = ProbeAllocation(self.lanes, a.probe_queries, a.probe_rungs, a.basins,
                                              a.basin_separation, a.per_basin, self.obj.bounds, self.spawn,
                                              lambda lanes: Allocation(lanes, a.rungs, a.finalist_queries,
                                                                       a.finalist_queries_mode),
                                              deadline=a.probe_seconds)
        elif a.allocation == "recycle":
            self.allocation = RecyclingAllocation(self.lanes, a.rungs[0], a.slots, a.settle_window,
                                                  a.settle_tolerance)
        elif a.allocation == "branch":
            self.allocation = BranchingAllocation(self.lanes, a.rungs[0], a.slots, a.settle_window,
                                                  a.settle_tolerance, a.branch_every, a.branch_kill, a.branch_cap,
                                                  self.branch)
        else:
            self.allocation = Allocation(self.lanes, a.rungs, a.finalist_queries, a.finalist_queries_mode)
        self.setup_s = perf_counter() - started

    def add_lane(self, y, rng, fidelity):
        a = self.args
        step = ValleyStep(len(y), a.eig_update) if a.step == "valley" else AdamStep(len(y), a.adam_lr, a.adam_clip, a.adam_mode)
        lane = Lane(len(self.lanes), np.asarray(y, dtype=np.float64), step, rng, a.roughness_scatter)
        lane.fidelity = fidelity
        self.lanes.append(lane)
        return lane

    def spawn(self, sources):
        """Fresh full-grid lanes (new curvature) at coarse endpoints; copies after the first are jittered."""
        a = self.args
        made = []
        for source, x, copy in sources:
            y = np.asarray(self.chart.inverse(np.asarray(x)[None]))[0]
            rng = np.random.default_rng([a.optimizer_seed, 0xBA51, source.number, copy])
            if copy:
                y = y + a.basin_jitter * rng.normal(size=y.shape)
            lane = self.add_lane(y, rng, "full")
            lane.source = [source.number, copy]
            made.append(lane)
        return made

    def branch(self, parent, x, copy):
        """A fresh full-grid lane (new curvature) at a parent's best design, jittered in chart coordinates."""
        a = self.args
        y = np.asarray(self.chart.inverse(np.asarray(x)[None]))[0]
        rng = np.random.default_rng([a.optimizer_seed, 0xB4A7C4, parent.number, copy])
        y = y + a.branch_jitter * rng.normal(size=y.shape)
        lane = self.add_lane(y, rng, "full")
        lane.source = [parent.number, copy]
        return lane

    def execute(self, log):
        obj = self.obj
        started = perf_counter()
        obj.start_logging()
        if self.coarse is not None:
            self.coarse_obj.start_logging()
        try:
            self.phase_log.append(dict(phase="starts", t=0., lanes=len(self.lanes)))
            while self.allocation.active and not obj.budget_exceeded:
                active = self.allocation.active
                for offset in range(0, len(active), self.args.chunk):
                    if obj.budget_exceeded:
                        break
                    lanes = active[offset:offset + self.args.chunk]
                    if self.args.max_evals is not None and lanes[0].fidelity == "full":
                        lanes = lanes[:obj.evals_left]
                    self.query(lanes, log)
                self.phase_log.extend(self.allocation.advance(obj.time_elapsed))
        finally:
            self.scored_wall = perf_counter() - started
            self.phase_log.append(dict(phase="return", t=obj.time_elapsed))

    def query(self, lanes, log):
        start = perf_counter()
        proposals = [lane.propose() for lane in lanes]
        coordinates = np.stack([query.y for query in proposals])
        proposal_seconds = perf_counter() - start
        fidelity = lanes[0].fidelity
        if any(lane.fidelity != fidelity for lane in lanes):
            raise RuntimeError("a call mixes coarse and full lanes")
        full = fidelity == "full"
        batch = (self.evaluator if full else self.coarse).evaluate(coordinates)
        if full:
            self.evaluated += len(lanes)
        else:
            self.coarse_evaluated += len(lanes)
        counter = self.evaluated if full else self.coarse_evaluated
        self.batches += 1
        self.timing["evaluator_seconds" if full else "coarse_evaluator_seconds"] += batch.evaluation_seconds
        self.timing["chart_seconds"] += batch.chart_seconds
        self.timing["compilation_seconds"] += batch.compilation_seconds
        self.timing["optimizer_seconds"] += proposal_seconds
        for i, (lane, query) in enumerate(zip(lanes, proposals, strict=True)):
            row = counter - len(lanes) + i + 1
            sample = Sample(batch.bounded[i], float(batch.losses[i]), batch.gradients[i],
                            float(batch.sensitivity[i]), float(batch.penalties[i]), bool(batch.feasible[i]))
            start = perf_counter()
            logged = batch.logged_at is not None
            accepted, rho = lane.consume(query, sample, row) if logged else (None, None)
            algebra = perf_counter() - start
            self.timing["optimizer_seconds"] += algebra
            if full and logged and lane.best_query == row and lane.best_loss < (self.best.sensitivity if self.best else np.inf):
                self.best = sample
                # A batch completes on one Objective timestamp. The query
                # curve uses the row's stable position within that batch.
                self.curve.append([batch.logged_at, sample.sensitivity])
                self.curve_queries.append([row, sample.sensitivity])
            count = len(lanes)
            # Coarse rows have their own counter and are never scored; their clock is the shared wall clock.
            record = dict(query=row if full else None, coarse_query=None if full else row, fidelity=fidelity,
                          lane=lane.number, lane_queries=lane.queries, batch=self.batches,
                          phase=query.kind, scored=full and logged,
                          objective_seconds=batch.logged_at if full else self.obj.time_elapsed,
                          returned_seconds=batch.elapsed,
                          evaluator_seconds=batch.evaluation_seconds / count,
                          chart_seconds=batch.chart_seconds / count,
                          compilation_seconds=batch.compilation_seconds / count,
                          optimizer_seconds=proposal_seconds / count + algebra,
                          loss=scalar(sample.loss), sensitivity=scalar(sample.sensitivity),
                          penalty=scalar(sample.penalty), feasible=sample.feasible, accepted=accepted,
                          rho=scalar(rho), radius=lane.radius, best=scalar(self.best.sensitivity if self.best else None))
            log.write(json.dumps(record, allow_nan=False) + "\n")

    def finish(self, error):
        r = self.result
        counted = self.obj.eval_count if self.obj is not None else 0
        endpoints = []
        for lane in self.lanes:
            final = lane.current
            best = lane.best
            if final is None:
                unqueried = np.asarray(self.chart.forward(lane.y)).tolist()
            endpoints.append(dict(
                lane=lane.number, fidelity=lane.fidelity, source=getattr(lane, "source", None), family=getattr(lane, "family", None), state=lane.state, queries=lane.queries, trials=lane.trials, probes=lane.probes,
                rejected=lane.rejections, radius=lane.radius, final_loss=scalar(final.loss) if final else None,
                final_feasible=final.feasible if final else None,
                final_bounded=final.x.tolist() if final else unqueried,
                best_query=lane.best_query, best_loss=scalar(lane.best_loss),
                best_bounded=best.x.tolist() if best else None))
        if error is None and counted != sum(lane.queries for lane in self.lanes if lane.fidelity == "full"):
            error = "Objective and lane query accounting disagree"
        coarse_counted = self.coarse_obj.eval_count if self.coarse is not None else 0
        if error is None and coarse_counted != sum(lane.queries for lane in self.lanes if lane.fidelity == "coarse"):
            error = "coarse Objective and lane query accounting disagree"
        if error is None and self.best is None:
            error = ("the clock ended in the probe stage" if self.evaluated == 0 and self.coarse_evaluated
                     else "no finite feasible evaluation")
        r["secular_fallbacks"] = dict(FALLBACKS)
        r.update(status="failed" if error else "success", error=error, finished_utc=now(),
                 best=self.best.sensitivity if self.best else None,
                 best_bounded=self.best.x.tolist() if self.best else None,
                 eval_count=counted, log_call_count=self.obj.log_call_count if self.obj else 0,
                 evaluations_total=self.evaluated, coarse_evaluations_total=self.coarse_evaluated, lanes=endpoints, setup_seconds=self.setup_s,
                 objective_seconds_at_return=self.scored_wall, timing=self.timing,
                 evals_per_second=self.evaluated / max(self.scored_wall, 1e-9),  # full rows over the whole clock
                 coarse_evals_per_second=self.coarse_evaluated / max(self.scored_wall, 1e-9))


def recycle_problem(a):
    """Fill the recycle defaults in place; return an error message or None."""
    keys = tuple(RECYCLE)
    if a.allocation not in ("recycle", "branch"):
        given = [k for k in keys if getattr(a, k) is not None]
        return f"--{given[0].replace('_', '-')} applies only to --allocation recycle or branch" if given else None
    for key in keys:
        if getattr(a, key) is None:
            setattr(a, key, RECYCLE[key])
    if not (len(a.rungs) == 1 and 1 <= a.slots < a.lanes and a.settle_window >= 8
            and a.settle_tolerance >= 0 and np.isfinite(a.settle_tolerance) and a.finalist_queries == 0):
        return (f"--allocation {a.allocation} needs exactly one --rungs value, 1 <= --slots < --lanes, --settle-window >= 8, "
                "a finite nonnegative --settle-tolerance and --finalist-queries 0")
    return None


def label(path, root):
    """Repo-relative name of a hashed source; absolute outside the tree (cluster engine trees)."""
    path = path.resolve()
    return str(path.relative_to(root)) if path.is_relative_to(root) else str(path)


def main(argv=None):
    p = parser()
    a = p.parse_args(argv)
    max_chunk = chunk_limit()
    if a.chunk is None:
        a.chunk = max_chunk
    if not (a.budget > 0 and np.isfinite(a.budget) and a.optimizer_seed >= 0 and
            1 <= a.lanes <= MAX_LANES and 1 <= a.chunk <= max_chunk and
            (a.max_evals is None or a.max_evals >= 1) and a.finalist_queries >= 0):
        p.error(f"require positive finite budget, nonnegative optimizer seed, 1–{MAX_LANES} lanes and 1–{max_chunk} rows per call")
    if min(a.roughness_scatter, a.penalty_weight) < 0 or min(a.adam_lr, a.adam_clip) <= 0 or not np.isfinite(
        [a.roughness_scatter, a.penalty_weight, a.adam_lr, a.adam_clip, a.beamsplitter_gamma]
    ).all():
        p.error("roughness scatter and penalty weight must be nonnegative; Adam LR and clip must be positive")
    problem = recycle_problem(a) or branch_problem(a) or probe_problem(a, MAX_LANES)
    if problem:
        p.error(problem)
    if (a.starts == "file") != (a.start_file is not None):
        p.error("--starts file and --start-file NAME go together")
    if a.starts == "file":
        try:
            a.start_path = start_file_path(a.start_file, a.topology_seed)
        except ValueError as error:
            p.error(str(error))
        if not a.start_path.is_file():
            p.error(f"start file missing: {a.start_path}")
    if (a.k_steps, a.commit_rows) != (32, 4):
        p.error("--k-steps and --commit-rows accept only the standard agentkit runner values")
    a.out.mkdir(parents=True, exist_ok=True)
    result_path = a.out / "result.json"
    if result_path.exists():
        p.error(f"{result_path} already exists")
    sources = [*sorted(Path(__file__).parent.glob("*.py")), SYMMETRY]
    root = Path(__file__).resolve().parents[2]
    result = dict(schema="learn2design.valley-inspired.v1", task=a.out.name, topology_seed=a.topology_seed,
                  optimizer_seed=a.optimizer_seed, optimizer=a.step, budget=a.budget, started_utc=now(),
                  phase_log=[], curve=[], curve_queries=[], adam_lr_grid=ADAM_LRS,
                  config={k: str(v) if isinstance(v, Path) else v for k, v in vars(a).items()},
                  sources_sha256={label(path, root): hashlib.sha256(path.read_bytes()).hexdigest()
                                  for path in sources})
    run = Run(a, result)
    started = perf_counter()
    error = None
    try:
        with gzip.open(a.out / "queries.jsonl.gz", "xt", compresslevel=6) as log:
            run.setup()
            run.execute(log)
    except BaseException as exc:
        error = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        run.finish(error)
        result["wall_seconds"] = perf_counter() - started
        with result_path.open("x") as handle:
            json.dump(result, handle, allow_nan=False, default=str)
        print(json.dumps({key: result[key] for key in ("status", "best", "eval_count", "timing", "error")}), flush=True)
    return int(result["status"] != "success")


if __name__ == "__main__":
    raise SystemExit(main())
