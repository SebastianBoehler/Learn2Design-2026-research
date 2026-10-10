"""Classify MAL audition admissions by start origin from the retained `ma:` phase line.

MAL4/MAL5 build the audition pool as [natives B | near donors | corpus top-64 | library
entries in file order minus same-topology entries | MAL5 extra batches]. Each chain's
Adam burst is independent, so admission is a rank over that pool. When the logged
library count equals the eligible entries, a slot maps to one exact library entry.
"""
from __future__ import annotations

import json
from pathlib import Path
import re

MA = re.compile(r"ma: natives=(\d+) near=(\d+) corpus=(\d+) lib=(\d+) rungs_done=(\d+)/(\d+)"
                r"(?: extra=(\d+))? steps=(\d+) spent=(\d+)s admitted_natives=(\d+) best ([-\d.]+) "
                r"native_best ([-\d.]+) slots=\[([\d, ]*)\]")
CORPUS_TOP = 64  # ma_corpus_top in every MAL4/MAL5 package used here


def parse(line: str) -> dict | None:
    m = MA.search(line)
    if not m:
        return None
    g = m.groups()
    return dict(natives=int(g[0]), near=int(g[1]), corpus_logged=int(g[2]), lib=int(g[3]),
                rungs_done=int(g[4]), rungs=int(g[5]), extra=None if g[6] is None else int(g[6]),
                steps=int(g[7]), spent=int(g[8]), admitted_natives=int(g[9]), best=float(g[10]),
                native_best=float(g[11]), slots=[int(x) for x in g[12].split(',') if x.strip()])


def audition_line(phase_log) -> str | None:
    return next((x for x in phase_log if isinstance(x, str) and x.startswith('ma:')), None)


def entry_key(entry: dict) -> tuple:
    kv = json.loads(entry['kv']) if isinstance(entry['kv'], str) else entry['kv']
    return entry['topology'], json.dumps({k: round(float(v), 9) for k, v in kv.items()}, sort_keys=True)


def load_entries(path) -> list:
    return json.loads(Path(path).read_text())['entries']


def classify(ma: dict, entries: list, target_topology: str | None, old_keys: set, v4_keys: set) -> dict:
    """Map each admitted slot to an origin; library slots resolve only when exact."""
    region = [i for i, e in enumerate(entries) if e['topology'] != target_topology]
    exact = len(region) == ma['lib']
    b, near = ma['natives'], ma['near']
    lib0 = b + near + CORPUS_TOP
    rows = []
    for slot in ma['slots']:
        if slot < b:
            rows.append(dict(slot=slot, origin='native'))
        elif slot < b + near:
            rows.append(dict(slot=slot, origin='near-donor'))
        elif slot < lib0:
            rows.append(dict(slot=slot, origin='corpus'))
        elif slot < lib0 + ma['lib']:
            row = dict(slot=slot, origin='library', lib_pos=slot - lib0)
            if exact:
                index = region[slot - lib0]
                key = entry_key(entries[index])
                row.update(entry_index=index, topology=entries[index]['topology'],
                           entry_loss=float(entries[index]['loss']),
                           membership=('both' if key in old_keys and key in v4_keys else
                                       'old-only' if key in old_keys else
                                       'v4-only' if key in v4_keys else 'neither'))
            rows.append(row)
        else:
            rows.append(dict(slot=slot, origin='mal5-extra-batch'))
    return dict(mapping_exact=exact, slots=rows)


def counts(classified: dict) -> dict:
    out = {}
    for row in classified['slots']:
        key = row['origin'] if row['origin'] != 'library' else 'library:' + row.get('membership', 'unmapped')
        out[key] = out.get(key, 0) + 1
    return out


def admitted_keys(classified: dict, entries: list) -> set:
    return {entry_key(entries[r['entry_index']]) for r in classified['slots'] if 'entry_index' in r}
