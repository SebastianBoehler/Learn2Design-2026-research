"""Charged bounded phase alignment of four fixed public library donors."""
import numpy as np


def phase_relock(algorithm, obj, ws, to_unbounded, context, entries):
    """Retain improved phase-only copies; never change the original donor pool."""
    started = float(obj.time_elapsed)
    trace = dict(schema="phase-relock-v1", started_seconds=started,
                 cap_seconds=300.0, candidate_limit=4, direction_degrees=0.25,
                 grid_degrees=2.0, grid_points=17, samples=[], candidates=[],
                 admissions=[], skipped=[], status="running")
    algorithm.relock_trace = trace
    bounds = np.asarray(obj.bounds, dtype=np.float64)
    if bounds.shape != (2, int(obj.n_params)):
        raise ValueError("phase relock public bounds shape differs")
    tunings = [i for i, pair in enumerate(context.optimization_pairs)
               if repr(pair[1]).strip("'") == "tuning"]
    if len(context.optimization_pairs) != int(obj.n_params):
        raise ValueError("phase relock public parameter identity differs")
    chosen = sorted((i for i, e in enumerate(entries)
                     if e["topology"] != context.topology_string),
                    key=lambda i: (float(entries[i]["loss"]), i))[:4]
    largest_batch_seconds = 0.0
    repaired = []

    def available():
        elapsed = float(obj.time_elapsed) - started
        return not obj.budget_exceeded and elapsed + largest_batch_seconds < 300.0

    def scalar(value):
        value = float(value)
        return value if np.isfinite(value) else None

    def bounded(z, index):
        u = 1.0 / (1.0 + np.exp(-np.clip(z[index], -709.0, 709.0)))
        return float(bounds[0, index] + (bounds[1, index] - bounds[0, index]) * u)

    def proposal(z, index, offset):
        value = np.clip(bounded(z, index) + offset, bounds[0, index], bounds[1, index])
        unit = np.clip((value - bounds[0, index]) /
                       (bounds[1, index] - bounds[0, index]), 1e-12, 1.0 - 1e-12)
        point = z.copy()
        point[index] = np.log(unit / (1.0 - unit))
        return point

    def evaluate(points, records):
        nonlocal largest_batch_seconds
        results = []
        for offset in range(0, len(points), 8):
            if not available():
                break
            block = points[offset:offset + 8]
            info = records[offset:offset + 8]
            count = len(block)
            padded = block + [block[-1]] * (8 - count)
            begin = float(obj.time_elapsed)
            losses, aux = obj.vmap_value_aux(np.asarray(padded, dtype=np.float64))
            loss, feas, pen = (np.asarray(losses), np.asarray(aux["is_feasible"]),
                               np.asarray(aux["penalty"]))
            end = float(obj.time_elapsed)  # NumPy conversion synchronizes returned device arrays.
            if any(a.shape != (8,) for a in (loss, feas, pen)):
                raise ValueError("phase relock Objective batch cardinality differs")
            largest_batch_seconds = max(largest_batch_seconds, end - begin)
            timely = end - started <= 300.0 and not obj.budget_exceeded
            for j in range(8):
                record = dict(info[min(j, count - 1)])
                record.update(sample_id=len(trace["samples"]), padded=j >= count,
                              loss=scalar(loss[j]), feasible=bool(feas[j]),
                              penalty=scalar(pen[j]), started_seconds=begin,
                              ended_seconds=end, timely_for_admission=timely)
                trace["samples"].append(record)
                if j < count:
                    results.append((block[j], record))
                if bool(feas[j]) and np.isfinite(loss[j]):
                    algorithm.best_feasible_loss_algo = min(
                        algorithm.best_feasible_loss_algo, float(loss[j]))
        return results

    def useful(record):
        return (record["timely_for_admission"] and record["feasible"]
                and record["loss"] is not None)

    def probe_record(slot, stage, parent, index, point):
        return dict(slot=slot, stage=stage, parent_state=parent,
                    parameter_index=index, parameter_id=repr(context.optimization_pairs[index]),
                    bounded_value=bounded(point, index), unbounded_value=float(point[index]))

    for entry_index in chosen:
        if not available():
            break
        entry = entries[entry_index]
        name = f"endpoint-library:{entry_index}"
        ws._donor_cache[name] = (None, entry["kv"])
        # Transplant failures must surface; this candidate is not a silent fallback.
        raw = ws.transplant(context, name, -1)
        initial = np.asarray(to_unbounded(np.asarray([raw])), dtype=np.float64)[0]
        if initial.shape != (int(obj.n_params),) or not np.isfinite(initial).all():
            raise ValueError("phase relock initial donor coordinates invalid")
        slot = len(trace["candidates"])
        candidate = dict(slot=slot, library_index=entry_index, origin=name,
                         source_topology=entry["topology"], source_loss=float(entry["loss"]),
                         initial_unbounded=initial.tolist(), tuning_indices=tunings)
        trace["candidates"].append(candidate)
        baseline = evaluate([initial], [dict(slot=slot, stage="baseline", parent_state=None)])
        if not baseline:
            break
        current, best = baseline[0]
        original_loss = best["loss"] if useful(best) else np.inf
        current_loss = original_loss
        parent_id = best["sample_id"]
        points, records = [], []
        for index in tunings:
            seen = set()
            for delta in (-0.25, 0.25):
                point = proposal(initial, index, delta)
                signature = float(point[index])
                if signature == float(initial[index]) or signature in seen:
                    continue
                seen.add(signature)
                points.append(point)
                records.append(probe_record(slot, "direction", parent_id, index, point))
        directions = evaluate(points, records)
        by_coordinate = {}
        for point, record in directions:
            if useful(record) and record["loss"] < original_loss:
                index = record["parameter_index"]
                if index not in by_coordinate or record["loss"] < by_coordinate[index][1]["loss"]:
                    by_coordinate[index] = (point, record)
        ranked = sorted(by_coordinate, key=lambda i: (by_coordinate[i][1]["loss"], i))[:2]
        for number, index in enumerate(ranked):
            if number == 0:
                current, best = by_coordinate[index]
                current_loss = best["loss"]
                parent_id = best["sample_id"]
                trace["admissions"].append(dict(slot=slot, stage="direction",
                                                 sample_id=parent_id, loss=current_loss))
            if not available():
                break
            points, records, seen = [], [], set()
            for delta in np.linspace(-2.0, 2.0, 17):
                if delta == 0:
                    continue
                point = proposal(current, index, delta)
                signature = float(point[index])
                if signature == float(current[index]) or signature in seen:
                    continue
                seen.add(signature)
                points.append(point)
                records.append(probe_record(slot, "grid", parent_id, index, point))
            for point, record in evaluate(points, records):
                if useful(record) and record["loss"] < current_loss:
                    current, best = point, record
                    current_loss = record["loss"]
                    parent_id = record["sample_id"]
                    trace["admissions"].append(dict(slot=slot, stage="grid",
                                                     sample_id=parent_id, loss=current_loss))
        if current_loss < original_loss and np.isfinite(current_loss):
            candidate.update(repair_index=len(repaired), final_unbounded=current.tolist(),
                             final_sample_id=parent_id, final_loss=current_loss)
            repaired.append(current)
        else:
            trace["skipped"].append(dict(slot=slot, reason="no timely feasible improvement"))
    ended = float(obj.time_elapsed)
    trace.update(status="complete", ended_seconds=ended, spent_seconds=ended - started,
                 call_count=len(trace["samples"]) // 8, actual_samples=len(trace["samples"]),
                 unpadded_samples=sum(not s["padded"] for s in trace["samples"]),
                 accepted_repairs=len(repaired), cap_overrun_seconds=max(0.0, ended - started - 300.0))
    algorithm.phase_log.append(f"relock: candidates={len(trace['candidates'])} "
                               f"samples={len(trace['samples'])} repairs={len(repaired)} "
                               f"spent={ended - started:.3f}s")
    return np.asarray(repaired, dtype=np.float64).reshape((-1, int(obj.n_params)))
