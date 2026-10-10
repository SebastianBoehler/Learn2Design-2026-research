"""Deterministic neighboring optical-block children of retained endpoint parents."""
from __future__ import annotations

import hashlib
import json
import re

import numpy as np

MAX_CHILDREN = 12
BLOCKS = tuple(frozenset((r, c) for r in range(a, a + 2) for c in range(b, b + 2))
               for a, b in ((1, 1), (1, 2), (2, 1), (2, 2)))
BLOCKS += tuple(frozenset((r, c) for c in (1, 2, 3)) for r in (1, 2, 3))
BLOCKS += tuple(frozenset((r, c) for r in (1, 2, 3)) for c in (1, 2, 3))
PROPERTIES = frozenset(('reflectivity', 'tuning', 'mass', 'length'))


def entry_id(entry):
    payload = {name: entry.get(name) for name in ('topology', 'source', 'rotation', 'kv')}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, allow_nan=False).encode()).hexdigest()


def array_id(values):
    return hashlib.sha256(np.ascontiguousarray(values, dtype=np.float64).tobytes()).hexdigest()


def pair_key(pair):
    return f'{repr(pair[0])}|{repr(pair[1])}'


def pair_members(pair):
    """Return every atom of a public optimization pair, including tied lengths."""
    if isinstance(pair[0], str):
        return [tuple(pair)]
    if not all(isinstance(item, (list, tuple)) and len(item) == 2 for item in pair):
        raise ValueError('unsupported public optimization pair')
    return [tuple(item) for item in pair]


def block_indices(pairs, block):
    indices = []
    for index, pair in enumerate(pairs):
        members = pair_members(pair)
        if any(prop not in PROPERTIES for _, prop in members):
            continue
        positions = []
        for component, _ in members:
            for atom in component.split('_'):
                match = re.fullmatch(r'(?:center|m[ltrb]?)([123])([123])(?:sus)?', atom)
                if match is None:
                    positions = []
                    break
                positions.append((int(match[1]), int(match[2])))
            if not positions:
                break
        if positions and all(position in block for position in positions):
            indices.append(index)
    return np.asarray(indices, dtype=int)


def children(context, parents, entries):
    """Keep parents immutable; copy only exact donor keys in a complete block.

    Selection uses frozen library order, not target evaluation outcomes. A distinct
    source endpoint is required for each donor. Missing donor keys stay in the
    recipient; no guessed component value or alternate donor fill is introduced.
    """
    parents = np.asarray(parents, dtype=np.float64)
    pairs = context.optimization_pairs
    if parents.shape != (len(entries), len(pairs)) or not np.isfinite(parents).all():
        raise ValueError('endpoint parents and public pair dimensions differ')
    lower, upper = [np.asarray(v, dtype=np.float64) for v in context.bounds]
    if np.any(parents < lower) or np.any(parents > upper):
        raise ValueError('endpoint parent lies outside target bounds')
    unique, sources = [], set()
    for index, entry in enumerate(entries):
        if entry['topology'] == context.topology_string:
            raise ValueError('target endpoint entered structural parent pool')
        source = entry['source']
        if source not in sources:
            unique.append(index)
            sources.add(source)
    out, origins, seen = [], [], {array_id(v) for v in parents}
    for recipient_position, recipient in enumerate(unique):
        if len(unique) < 2:
            break
        donor = unique[(recipient_position + 1) % len(unique)]
        for offset in range(len(BLOCKS)):
            block = BLOCKS[(recipient_position + offset) % len(BLOCKS)]
            mask = block_indices(pairs, block)
            copied = [int(i) for i in mask if pair_key(pairs[i]) in entries[donor]['kv']]
            if not copied:
                continue
            child = parents[recipient].copy()
            for index in copied:
                value = float(entries[donor]['kv'][pair_key(pairs[index])])
                if not np.isfinite(value) or not lower[index] <= value <= upper[index]:
                    raise ValueError('exact donor block value is invalid for target bounds')
                child[index] = value
            digest = array_id(child)
            if digest in seen:
                continue
            seen.add(digest)
            out.append(child)
            origins.append(dict(role='block-child', recipient_parent_index=recipient,
                                donor_parent_index=donor, recipient_entry=entry_id(entries[recipient]),
                                donor_entry=entry_id(entries[donor]), recipient_source=entries[recipient]['source'],
                                donor_source=entries[donor]['source'], block=sorted(block),
                                copied_indices=copied, copied_pair_keys=[pair_key(pairs[i]) for i in copied],
                                recipient_vector_sha256=array_id(parents[recipient]),
                                child_bounded_sha256=digest))
            break
        if len(out) == MAX_CHILDREN:
            break
    return (np.stack(out) if out else np.empty((0, len(pairs)))), origins
