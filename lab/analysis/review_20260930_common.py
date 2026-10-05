"""Independent retained-raw helpers for the September 30 review; no evaluation."""
import hashlib
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'run_data/review-20260930'


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def save(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def relative(path):
    return str(Path(path).resolve().relative_to(ROOT))


def reconstruct(path, cutoff=14400):
    """Rebuild the per-member feasible incumbent, retaining discovery times."""
    payload = read(path)
    # Retained curve.json uses a list; generic experiment trace.json uses a wrapper.
    rows = payload if isinstance(payload, list) else payload['trace']
    best, best_at, first, previous = math.inf, None, None, -1
    values = feasible = nonfinite = late = placeholders = 0
    curve = []
    for row in rows:
        seconds = row['seconds']
        if not math.isfinite(seconds) or seconds < previous or seconds < 0:
            raise ValueError('unordered or invalid raw timestamp')
        previous = seconds
        if len(row['losses']) != len(row['feasible']):
            raise ValueError('batch feasibility is not aligned')
        for value, flag in zip(row['losses'], row['feasible'], strict=True):
            if flag is None:
                if value is not None:
                    raise ValueError('value-bearing entry has unknown feasibility')
                placeholders += 1
                continue
            if type(flag) is not bool:
                raise ValueError('feasibility is not a boolean')
            if seconds > cutoff:
                late += 1
                continue
            values += 1
            number = math.inf if value is None else float(value)
            nonfinite += not math.isfinite(number)
            if flag:
                feasible += 1
                first = seconds if first is None else first
                if number < best:
                    best, best_at = number, seconds
                    curve.append([seconds, number])
    if not math.isfinite(best):
        raise ValueError('this finite-endpoint review cannot aggregate an unresolved run')
    # All same-timestamp discoveries belong to the same admitted batch.
    unique = {}
    for seconds, value in curve:
        unique[seconds] = value
    return dict(endpoint=best, best_seconds=best_at, first_feasible_seconds=first,
                value_samples=values, feasible_samples=feasible,
                feasible_fraction=feasible / values, nonfinite_samples=nonfinite,
                late_samples=late, derivative_placeholders=placeholders,
                curve=list(unique.items()), raw_rows=len(rows), last_row_seconds=previous)


def at(curve, seconds):
    eligible = [value for t, value in curve if t <= seconds]
    return min(eligible) if eligible else None


def verify_evidence(directory):
    receipt = read(directory / 'evidence.json')['files']
    for name, expected in receipt.items():
        if sha(directory / name) != expected:
            raise ValueError('retained evidence differs: ' + str(directory / name))
    return len(receipt)
