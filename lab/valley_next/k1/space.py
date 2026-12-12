"""What K1 needs from a finished uniform run, read from result.json alone (no evaluator): the parameter space
and the lanes rejected at the first cut."""
import ast
import hashlib
import json
from pathlib import Path

import numpy as np

from lab.valley.chart import Chart
from lab.valley_next.gpt.faces import BOUNDS
from lab.valley_next.gpt.launch import EDGE

ANGULAR = {"angle": (-360., 360.), "tuning": (-360., 360.)}  # dfbench 0.3.3; periodic in the chart
LOG = ("length", "mass")
OUT = Path(".journal/day-review-20261011/fused2/valley-20261212/k1")
RESULT_SCHEMA = "learn2design.valley-inspired.v1"
PROBE_LANES, CUT_QUERIES, REJECTS = 192, 500, 96  # the K1 job flags run exactly 96 lanes


class Space:
    """Parameter order, bounds and chart pairing rebuilt from ``optimization_keys``. The bounds are dfbench
    0.3.3's; the runner checks every start against the live objective again."""

    def __init__(self, keys, beamsplitter_gamma):
        self.keys = list(keys)
        self.pairs = [tuple(ast.literal_eval(part) for part in key.split("|")) for key in self.keys]
        self.props = [pair[1] if isinstance(pair[0], str) else pair[0][1] for pair in self.pairs]
        box = {**BOUNDS, **ANGULAR}
        unknown = sorted(set(self.props) - set(box))
        if unknown:
            raise ValueError(f"no bounds known for properties {unknown}")
        self.lo, self.hi = np.array([box[prop] for prop in self.props], dtype=np.float64).T
        self.angular = np.array([prop in ANGULAR for prop in self.props])
        self.logs = np.array([prop in LOG for prop in self.props])
        self.gamma_setting = float(beamsplitter_gamma)
        chart = Chart(self.pairs, (self.lo, self.hi), self.gamma_setting)
        if not np.array_equal(chart.logs, np.flatnonzero(self.logs)):
            raise ValueError("log coordinates disagree with the runner's chart")
        # Polar pairs of the chart: (reflectivity, tuning) and (db, angle). The physical angle is the chart
        # angle in degrees divided by gamma (sqrt(2) on beamsplitters, 2 on mirrors and squeezers).
        self.radius = np.concatenate([chart.optics[0], chart.squeezers[0]])
        self.angle = np.concatenate([chart.optics[1], chart.squeezers[1]])
        self.gamma = np.concatenate([chart.gamma, np.full(len(chart.squeezers[0]), 2.)])
        self.free = np.flatnonzero(self.angular & ~np.isin(np.arange(len(self.keys)), self.angle))
        self.chart = chart

    def fractions(self, x):
        """Position in the unit box of the nonangular columns, in log units for masses and lengths."""
        x = np.asarray(x, dtype=np.float64)
        f = (x - self.lo) / (self.hi - self.lo)
        logs = self.logs
        f[:, logs] = np.log(x[:, logs] / self.lo[logs]) / np.log(self.hi[logs] / self.lo[logs])
        return f[:, ~self.angular]

    def occupancy(self, x):
        """Share of nonangular coordinates within EDGE of the lower and of the upper bound, per property."""
        f = self.fractions(x)
        props = np.array(self.props)[~self.angular]
        out = {}
        for name in ["all", *sorted(set(props))]:
            g = f if name == "all" else f[:, props == name]
            out[name] = dict(lower=float((g < EDGE).mean()), upper=float((g > 1 - EDGE).mean()))
        return out

    def parameters(self):
        partner = {int(r): int(a) for r, a in zip(self.radius, self.angle)}
        partner.update({a: r for r, a in partner.items()})
        gamma = {int(a): float(g) for a, g in zip(self.angle, self.gamma)}
        return [dict(index=i, key=key, property=prop, low=float(self.lo[i]), high=float(self.hi[i]),
                     scale="angular" if self.angular[i] else "log" if self.logs[i] else "linear",
                     polar_partner=partner.get(i), chart_gamma=gamma.get(i))
                for i, (key, prop) in enumerate(zip(self.keys, self.props))]


def load_cut(run):
    """(result, rejected lanes in lane order, source identity) of a physical-uniform halving run.

    The rejects are the lanes named in the first halving event's ``cut`` list. They are never resumed (only
    the last cut feeds replacements), so their ``final_*`` fields are their state at the cut."""
    path = Path(run) / "result.json"
    raw = path.read_bytes()
    result = json.loads(raw)
    config = result.get("config", {})
    if result.get("schema") != RESULT_SCHEMA or result.get("status") != "success":
        raise ValueError(f"{path}: not a successful VALLEY-inspired result")
    if config.get("starts") != "uniform" or config.get("allocation", "halving") != "halving":
        raise ValueError(f"{path}: K1 takes its rejects from a --starts uniform, --allocation halving run")
    event = next((e for e in result["phase_log"] if e["phase"] == "halving"), None)
    if event is None or not event["cut"]:
        raise ValueError(f"{path}: the run has no halving cut")
    lanes = {lane["lane"]: lane for lane in result["lanes"]}
    cut = [lanes[i] for i in sorted(event["cut"])]
    rung = event["queries_per_lane"]
    wrong = [lane["lane"] for lane in cut if lane["queries"] != rung or lane["state"] != "paused"
             or lane.get("fidelity", "full") != "full"]
    if wrong:
        raise ValueError(f"{path}: lanes {wrong[:5]} of the first cut were queried after it")
    if (len(lanes), rung, len(cut)) != (PROBE_LANES, CUT_QUERIES, REJECTS):
        raise ValueError(f"{path}: K1 needs {REJECTS} rejects of {PROBE_LANES} lanes at {CUT_QUERIES} queries; "
                         f"found {len(cut)} of {len(lanes)} at {rung}")
    source = dict(task=result["task"], run_out=config.get("out"), topology=result["topology"],
                  topology_seed=result["topology_seed"],
                  optimizer_seed=result["optimizer_seed"], lanes=len(lanes), cut_queries=rung,
                  cut_lanes=[lane["lane"] for lane in cut], result_sha256=hashlib.sha256(raw).hexdigest(),
                  core_source_sha256=result["core"].get("source_sha256"),
                  dfbench_version=result["core"].get("dfbench_version"))
    return result, cut, source


def write_once(path, text, force=False):
    """Write a generated file; an existing file with other bytes is kept unless forced."""
    path = Path(path)
    if path.exists() and path.read_text() != text and not force:
        raise SystemExit(f"{path} exists with different content; pass --force to replace it")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    return hashlib.sha256(text.encode()).hexdigest()
