"""One timed DIFO Metal search. Run in a fresh Python process per seed and method."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np

from lab.valley.lanes import Sample
from lab.valley.starts import pair_key
from lab.valley_next.metal_match.policy import branch, generate, lane, screen
from lab.valley_next.metal_match.renewal import OFFSET, needs_pool, source_pool, transfer_ids


class Record:
    """Only admit completed batches. Preserve the best feasible observation across every cut."""

    def __init__(self, budget):
        self.budget = budget
        self.attempted = self.queries = self.dispatches = 0
        self.best = np.inf
        self.point = None
        self.events = []
        self.improvements = []
        self.last = 0.0

    def admit(self, elapsed, ids, x, loss, feasible, dispatches):
        self.attempted += len(ids)
        if elapsed > self.budget:
            return False
        self.last = elapsed
        self.queries += len(ids)
        self.dispatches += dispatches
        scores = np.where(feasible, loss, np.inf)
        index = scores.argmin()
        if scores[index] < self.best:
            self.best = float(scores[index])
            self.point = x[index].copy()
            self.improvements.append((elapsed, self.queries, int(ids[index]), self.best))
        return True


class Search:
    def __init__(self, problem, solver, seed, budget):
        from lab.valley.chart import Chart

        self.problem = problem
        self.solver = solver
        self.seed = seed
        self.chart = Chart(problem.optimization_pairs, problem.bounds)
        self.record = Record(budget)
        self.updates = ThreadPoolExecutor(max_workers=6)

    def evaluate(self, x, active=None, *, offset=0):
        low, high = self.problem.bounds
        if not (np.isfinite(x).all() and (x >= low).all() and (x <= high).all()):
            raise ValueError("Parameter outside the stock box")
        if active is None:
            value, aux = self.solver(x)
        else:
            (value, aux), gradient = self.solver.value_and_grad_aux(x)

        limits = {"hard": 3_500_000.0, "soft": 2_000.0, "detector": 0.01}
        feasible = np.logical_and.reduce(
            [np.all(np.asarray(aux["power_values"][k]).reshape(len(x), -1) <= cap, axis=1) for k, cap in limits.items()]
        )
        if not np.array_equal(feasible, np.asarray(aux["is_feasible"]).reshape(-1)):
            raise ValueError("Stock power checks and solver feasibility disagree")
        sensitivity = np.asarray(aux["sensitivity_loss"]).reshape(-1)
        value = np.asarray(value).reshape(-1)
        if active is None:
            ids = range(offset, offset + len(x))
        else:
            lanes, queries, y = active
            ids = [l.number for l in lanes]
            dy = np.asarray(self.chart.batch_pullback(y, gradient))
            penalty = np.asarray(aux["penalty"]).reshape(-1)

            def update(i):
                l, q = lanes[i], queries[i]
                sample = Sample(
                    x[i].copy(), float(value[i]), dy[i], float(sensitivity[i]), float(penalty[i]), bool(feasible[i])
                )
                l.consume(q, sample, l.queries + 1)
                if sample is l.best:
                    l.best_y = q.y.copy()

            # Each lane owns its SR1 model and random stream. Wait for every update
            # before checking the deadline, advancing or selecting survivors.
            if len(lanes) >= 4:
                list(self.updates.map(update, range(len(lanes))))
            else:
                for i in range(len(lanes)):
                    update(i)
        admitted = self.record.admit(perf_counter() - self.start, ids, x, sensitivity, feasible, self.solver.dispatches)
        return value, admitted

    def advance(self, lanes, count):
        for _ in range(count):
            if perf_counter() - self.start >= self.record.budget:
                return False
            queries = [l.propose() for l in lanes]
            y = np.stack([q.y for q in queries])
            x = np.asarray(self.chart.batch_forward(y))
            _, admitted = self.evaluate(x, (lanes, queries, y))
            if not admitted:
                return False
        return True

    def cut(self, lanes, count):
        keep = sorted(lanes, key=lambda l: (l.best_loss, l.current.loss, l.number))[:count]
        self.record.events.append((perf_counter() - self.start, "cut", [l.number for l in keep]))
        return keep

    def shortlist(self, starts, ids, offset=0):
        chosen = ids + offset
        self.record.events.append((perf_counter() - self.start, "screen", chosen.tolist()))
        lanes = [
            lane(y, int(i), [self.seed, int(i)]) for i, y in zip(chosen, self.chart.inverse(starts[ids]), strict=True)
        ]
        if not self.advance(lanes, 128):
            return []
        lanes = self.cut(lanes, 4)
        return lanes if self.advance(lanes, 256) else []

    def renew(self, lanes, digest):
        starts = source_pool(self.problem, digest)
        # Keep new IDs separate from projected restarts numbered from 256.
        offset = OFFSET
        scores = []
        for batch in np.split(starts, 8):
            if perf_counter() - self.start >= self.record.budget:
                return []
            value, admitted = self.evaluate(batch, offset=offset + len(scores))
            if not admitted:
                return []
            scores.extend(value)
        if not np.isfinite(scores).all():
            raise ValueError("Nonfinite replacement screening loss")
        ids = np.argsort(scores, kind="stable")[:8]
        candidates = self.shortlist(starts, ids, offset)
        return self.cut(lanes + candidates, 2) if candidates else []

    def run(self, bank_path, adaptive=False):
        if adaptive and bank_path is None:
            raise ValueError("Adaptive search requires a donor bank")
        self.start = perf_counter()
        raw = bank_path.read_bytes() if bank_path else None
        bank = json.loads(raw) if raw is not None else None
        self.bank_hash = hashlib.sha256(raw).hexdigest() if raw is not None else None
        starts = generate(self.problem, self.seed, bank["entries"] if bank is not None else None)
        value, admitted = self.evaluate(starts)
        if not admitted:
            return
        ids = transfer_ids(value) if adaptive else screen(value, bank is not None)
        lanes = self.shortlist(starts, ids)
        if not lanes:
            return
        lanes = self.cut(lanes, 2)
        if adaptive and needs_pool(self.record.best):
            lanes = self.renew(lanes, bank["lib_v6"])
            if not lanes:
                return
        if not self.advance(lanes, 384):
            return
        index = 0
        while perf_counter() - self.start < self.record.budget:
            parent = self.cut(lanes, 1)[0]
            if parent.best is None:
                if not self.advance(lanes, 256):
                    return
                continue
            child = branch(parent, self.seed, index)
            if adaptive and child.number >= OFFSET:
                child.number += 832
            self.record.events.append((perf_counter() - self.start, "jump", [parent.number, child.number]))
            lanes = [parent, child]
            index += 1
            if not self.advance(lanes, 1024):
                return


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--topology-seed", type=int, required=True)
    parser.add_argument("--optimizer-seed", type=int, required=True)
    parser.add_argument("--seconds", type=float, required=True)
    parser.add_argument("--bank", type=Path, help="48-design donor bank. Omit for a donor-free run.")
    parser.add_argument("--adaptive", action="store_true", help="Advance eight transfers and reopen weak pools")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.adaptive and not args.bank:
        parser.error("--adaptive requires --bank")
    if not np.isfinite(args.seconds) or args.seconds <= 0 or args.out.exists():
        parser.error("Use a positive finite budget and a new output file")

    import difo

    difo.configure(profile="cold-fused", device="cpu")
    from difo.metal import Precise

    tick = perf_counter()
    p = difo.make_fast_problem(args.topology_seed, size=3, n_frequencies=50)
    search = Search(p, Precise(p), args.optimizer_seed, args.seconds)
    setup = perf_counter() - tick
    with search.updates:
        search.run(args.bank, args.adaptive)
    r = search.record
    result = dict(
        topology_seed=args.topology_seed,
        difo_version=difo.__version__,
        adaptive=args.adaptive,
        optimizer_seed=args.optimizer_seed,
        topology=p.topology_string,
        keys=list(map(pair_key, p.optimization_pairs)),
        bank_sha256=search.bank_hash,
        setup=setup,
        budget=args.seconds,
        elapsed=perf_counter() - search.start,
        last_admitted=r.last,
        events=r.events,
        improvements=r.improvements,
        queries=r.queries,
        attempted=r.attempted,
        metal_dispatches=r.dispatches,
        best=r.best if r.point is not None else None,
        x=r.point.tolist() if r.point is not None else None,
    )
    with args.out.open("x") as f:
        json.dump(result, f, allow_nan=False)
    if r.point is None or not r.dispatches:
        raise RuntimeError("No feasible Metal result within the budget")


if __name__ == "__main__":
    main()
