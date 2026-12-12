"""D4 donor placement and name-based physical transfer for the 3x3 UIFO grid."""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
# Engine tree with symmetry.py; on the clusters cluster_entry.py points this at $R/fused2.
FUSED = Path(os.environ.get("VALLEY_FUSED", ROOT / ".journal/day-review-20261011/fused2"))
SYMMETRY = FUSED / "symmetry.py"
spec = importlib.util.spec_from_file_location("_valley_c4", SYMMETRY)
c4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c4)
REFLECT_CELL = str.maketrans("ABEF", "BAFE")
REFLECT_SIDE = str.maketrans("lr", "rl")


def reflect_pos(pos):
    return pos[0] + str(4 - int(pos[1]))


def reflect_component(name):
    match = re.fullmatch(r"(center|boundary|m[ltrb]?)(\d\d)(.*)", name)
    if not match:
        raise ValueError(f"unrecognized UIFO component {name!r}")
    prefix, pos, suffix = match.groups()
    if prefix.startswith("m"):
        prefix = prefix.translate(REFLECT_SIDE)
    return prefix + reflect_pos(pos) + suffix


def reflect_topology(topology):
    interior, boundary = topology.split("-")
    cells = {reflect_pos(p): c.translate(REFLECT_CELL) for p, c in zip(c4.INTERIOR, interior)}
    ports = {reflect_pos(p): c for p, c in zip(c4.BOUNDARY, boundary)}
    return "".join(cells[p] for p in c4.INTERIOR) + "-" + "".join(ports[p] for p in c4.BOUNDARY)


@lru_cache(maxsize=16384)
def placements(topology):
    """Identity first, then three rotations, then the reflected rotations."""
    result = []
    for mirrored in (False, True):
        current = reflect_topology(topology) if mirrored else topology
        for turns in range(4):
            result.append((current, mirrored, turns))
            current = c4.turn_topology(current)
    return tuple(result)


def placement(target, donor, reflections=False):
    """Best D4 image of the donor by same-character agreement. Reflections are off by
    default: the Dec 11 review found the mirrored transfer changes the physics (a
    -0.855 donor scored +1.61 under every tuning-sign variant), while the four
    rotations reproduce the donor loss."""
    rows = placements(donor) if reflections else placements(donor)[:4]
    return max(rows, key=lambda row: sum(a == b for a, b in zip(target, row[0])))


def _parsed(key):
    left, right = c4._parse(key)
    return (left if isinstance(left, tuple) else (left,)), right


def _rename(name, mirrored, turns):
    if mirrored:
        name = reflect_component(name)
    for _ in range(turns):
        name = c4.turn_component(name)
    return name


def _component_key(name, prop, mirrored=False, turns=0):
    if prop == "length":
        return frozenset(_rename(part, mirrored, turns) for part in name.split("_"))
    return _rename(name, mirrored, turns)


def transfer(kv, pairs, bounds, mirrored=False, turns=0):
    by_name, by_property = {}, defaultdict(list)
    for key, value in kv.items():
        names, prop = _parsed(key)
        value = float(value)
        if not np.isfinite(value):
            raise ValueError(f"nonfinite donor parameter {key}")
        by_property[prop].append(value)
        for name in names:
            by_name[_component_key(name, prop, mirrored, turns), prop] = value

    x = []
    for pair in pairs:
        pairs_in_group = [pair] if isinstance(pair[0], str) else pair
        names, prop = zip(*pairs_in_group)
        prop = prop[0]
        if prop not in by_property:
            raise ValueError(f"donor has no values for target property {prop!r}")
        matched = [by_name[k, prop] for name in names if (k := _component_key(name, prop), prop) in by_name]
        x.append(np.mean(matched or by_property[prop]))
    return np.clip(x, bounds[0], bounds[1])


def orbit(topology):
    return min(row[0] for row in placements(topology))


def _select_pool(entries, count, exclude=None):
    """Lowest-loss donors, one per D4 orbit. The paper's hidden targets are never in
    its library; ``exclude`` drops the target's own orbit so known topologies don't leak."""
    unique, seen = [], {exclude} if exclude else set()
    for entry in sorted(entries, key=lambda row: row["loss"]):
        donor = entry["topology"]
        if not re.fullmatch(r"[A-H]{9}-[LSDH]{12}", donor) or not np.isfinite(entry["loss"]):
            continue
        key = orbit(donor)
        if key not in seen:
            unique.append(entry)
            seen.add(key)
        if len(unique) == count:
            break
    if len(unique) < count:
        raise ValueError(f"library has only {len(unique)} distinct usable donor orbits; need {count}")
    return unique


def pair_key(pair):
    return "|".join(repr(part) for part in pair)


def _public_pool(path, count, exclude=None):
    import h5py
    from dataset.examples.dataset_utils import reconstruct_uifo_setup

    with h5py.File(path) as file:
        entries = file["entries"]
        index = [dict(topology=row["topology_string"].decode(), loss=float(row["loss"]), row=i,
                      source=row["unique_hash"].decode())
                 for i, row in enumerate(entries[:]) if row["size"] == 3]
        pool = _select_pool(index, count, exclude)
        params = file["bounded_params"]
        for entry in pool:
            row = entries[entry.pop("row")]
            start, length = int(row["param_offset"]), int(row["param_length"])
            _, pairs = reconstruct_uifo_setup(entry["topology"], 3)
            entry["kv"] = dict(zip(map(pair_key, pairs), params[start:start + length], strict=True))
        return pool, len(index)


def load_pool(path, count, exclude=None):
    path = Path(path).resolve()
    if path.suffix in {".h5", ".hdf5"}:
        pool, size = _public_pool(path, count, exclude)
    else:
        entries = json.loads(path.read_bytes())["entries"]
        pool, size = _select_pool(entries, count, exclude), len(entries)
    with path.open("rb") as file:
        digest = hashlib.file_digest(file, "sha256").hexdigest()
    return pool, dict(path=str(path), sha256=digest, entries=size, pool_size=len(pool), excluded_orbit=exclude)


def make_starts(path, target, pairs, bounds, count, exclude_target=True):
    donors, receipt = load_pool(path, count, orbit(target) if exclude_target else None)
    designs, lineage = [], []
    for entry in donors:
        placed, mirrored, turns = placement(target, entry["topology"])
        designs.append(transfer(entry["kv"], pairs, bounds, mirrored, turns))
        lineage.append(dict(donor=entry["topology"], placed=placed, mirror=mirrored, turns=turns,
                            donor_loss=entry["loss"], source=entry.get("source")))
    return np.stack(designs), lineage, receipt


def uniform_starts(bounds, count, seed):
    """Donor-free starts: each lane uniform inside the stock parameter box (the organizers' random-search
    distribution), from a stream separate from the lanes' own generators so lane noise is unchanged."""
    lo, hi = (np.asarray(b, dtype=np.float64) for b in bounds)
    rng = np.random.default_rng([int(seed), 0x5EED])
    designs = lo + (hi - lo) * rng.uniform(0.001, 0.999, size=(count, lo.size))
    return designs, [], dict(kind="uniform", seed=int(seed), margin=0.001)


START_SCHEMA = "learn2design.valley.starts.v1"


def start_file_path(name, topology_seed, directory=None):
    """Where ``--start-file NAME`` lives. NAME is a bare name inside one fixed directory ($VALLEY_STARTS, else
    ``starts`` beside the engine tree: ``$R/starts`` on the clusters), because the cluster job flags admit no
    path separator. ``NAME.json`` is one file; any other NAME is a set with one file per topology,
    ``NAME/t<topology_seed>.json``, so that one batch flag serves every case."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", name or ""):
        raise ValueError(f"start file {name!r} must be a bare name of letters, digits, '.', '_' and '-' "
                         "(no path separators); it is looked up in the starts directory")
    root = Path(directory or os.environ.get("VALLEY_STARTS") or FUSED.parent / "starts")
    return root / name if name.endswith(".json") else root / name / f"t{int(topology_seed)}.json"


def file_starts(path, topology_seed, bounds, count, keys=None):
    """Starts read from a JSON start file (``--starts file``): {schema, topology_seed, designs, provenance},
    one bounded design per lane in lane order. Checked and never clipped: the topology seed, the shape
    (lanes, parameters), finite values strictly inside the box, and the parameter order when the file names it."""
    raw = Path(path).read_bytes()
    data = json.loads(raw)
    if not isinstance(data, dict) or data.get("schema") != START_SCHEMA:
        raise ValueError(f"{path}: expected a JSON object with schema {START_SCHEMA!r}")
    if type(data.get("topology_seed")) is not int or data["topology_seed"] != int(topology_seed):
        raise ValueError(f"{path}: topology_seed {data.get('topology_seed')!r} is not this run's {topology_seed}")
    if keys is not None and data.get("optimization_keys") not in (None, list(keys)):
        raise ValueError(f"{path}: optimization_keys differ from this topology's parameter order")
    if not isinstance(data.get("provenance"), dict):
        raise ValueError(f"{path}: provenance must be an object saying who made the starts and from what")
    lo, hi = (np.asarray(b, dtype=np.float64) for b in bounds)
    try:
        designs = np.array(data.get("designs"))
    except ValueError:
        designs = np.array(None)
    if designs.dtype.kind not in "fi" or designs.shape != (count, lo.size):
        raise ValueError(f"{path}: designs must be a {count} x {lo.size} array of numbers "
                         f"(--lanes x parameters); found shape {designs.shape}, type {designs.dtype}")
    designs = designs.astype(np.float64)
    if not np.isfinite(designs).all():
        raise ValueError(f"{path}: designs contain nonfinite values")
    outside = np.argwhere(~((designs > lo) & (designs < hi)))
    if len(outside):
        lane, column = map(int, outside[0])
        raise ValueError(f"{path}: {len(outside)} values are not strictly inside the bounds; first is lane {lane}, "
                         f"parameter {column}: {designs[lane, column]!r} outside ({lo[column]!r}, {hi[column]!r})")
    return designs, [], dict(kind="file", name=Path(path).name, path=str(path), schema=START_SCHEMA, lanes=count,
                             sha256=hashlib.sha256(raw).hexdigest(), provenance=data["provenance"])
