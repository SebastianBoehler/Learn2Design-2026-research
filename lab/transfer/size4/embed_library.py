"""Embed a size-3 S2fTX donor library into a size-N UIFO grid (N > 3) as shifted sub-blocks.

A 3x3 donor occupies cells (1..3, 1..3). Placed at offset (di, dj) in an NxN grid, every
component name index (row, col), e.g. ``mt12``, ``m01_mt11``, ``boundary14``, moves to
(row + di, col + dj). A shifted name that is not a component of the target grid is dropped:
a donor boundary port only survives where the donor's edge lies on the target's edge, and the
donor's inner edges then face the extra target cells. Tied keys (``[a, length]|[b, length]``)
also yield their single-name parts, since the tie pattern differs between grid sizes.
Missing target keys are filled later by S2fTX's ``transplant`` (per-property donor median).

Each entry also gets a size-N topology string with the donor's cells and surviving ports in
place and ``?`` elsewhere, so S2fTX's Hamming-ranked kick pool works at size N.

    python embed_library.py IN.json OUT.json [--size 4] [--offsets all|00]
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import itertools
import json
import re

_IDX = re.compile(r"(?<=[a-z])(\d)(\d)")


def boundary_order(n: int) -> list[str]:
    """Port coordinates in topology-string order (sorted 'rc' strings, as differometor's uifo)."""
    edge = [f"0{c}" for c in range(1, n + 1)] + [f"{n + 1}{c}" for c in range(1, n + 1)]
    edge += [f"{r}0" for r in range(1, n + 1)] + [f"{r}{n + 1}" for r in range(1, n + 1)]
    return sorted(edge)


def interior_order(n: int) -> list[str]:
    return [f"{r}{c}" for r in range(1, n + 1) for c in range(1, n + 1)]


def role(r: int, c: int, n: int):
    """'cell' (1..n, 1..n), 'port' (one coordinate on the rim, not a corner) or None."""
    in_r, in_c = 1 <= r <= n, 1 <= c <= n
    if in_r and in_c:
        return "cell"
    if (r in (0, n + 1) and in_c) or (c in (0, n + 1) and in_r):
        return "port"
    return None


def shift_name(name: str, di: int, dj: int, n: int, small: int = 3):
    """Shifted component name, or None when an index leaves the target grid or changes role
    (a donor port that lands on a target cell faces the extra cells and is dropped)."""
    ok = True

    def sub(m):
        nonlocal ok
        r0, c0 = int(m.group(1)), int(m.group(2))
        r, c = r0 + di, c0 + dj
        ok &= role(r, c, n) is not None and role(r, c, n) == role(r0, c0, small)
        return f"{r}{c}"

    out = _IDX.sub(sub, name)
    return out if ok else None


def _parse_side(side: str):
    """``'mt11'`` -> ('mt11',); ``['mr11_ml12', 'length']`` -> ('mr11_ml12', 'length')."""
    v = ast.literal_eval(side)
    return tuple(v) if isinstance(v, list) else (v,)


def shift_kv(kv: dict, di: int, dj: int, n: int) -> dict:
    out = {}
    for key, value in kv.items():
        left, prop = key.split("|", 1)
        if left.startswith("["):  # tied pair: "['a', 'length']|['b', 'length']"
            parts = [_parse_side(left), _parse_side(prop)]
            shifted = [(shift_name(p[0], di, dj, n), p[1]) for p in parts]
            good = [s for s in shifted if s[0] is not None]
            if len(good) == 2:
                out[f"{list(good[0])!r}|{list(good[1])!r}"] = value
            for name, attr in good:
                out.setdefault(f"{name!r}|{attr!r}", value)
            continue
        name = shift_name(ast.literal_eval(left), di, dj, n)
        if name is not None:
            out[f"{name!r}|{prop}"] = value
    return out


def shift_topology(topology: str, di: int, dj: int, n: int, small: int = 3) -> str:
    interior, boundary = topology.split("-")
    cells = dict(zip(interior_order(small), interior))
    ports = dict(zip(boundary_order(small), boundary))
    tgt_cells = {f"{int(p[0]) + di}{int(p[1]) + dj}": t for p, t in cells.items()}
    tgt_ports = {}
    for p, t in ports.items():
        r, c = int(p[0]) + di, int(p[1]) + dj
        if role(r, c, n) == "port":
            tgt_ports[f"{r}{c}"] = t
    return ("".join(tgt_cells.get(p, "?") for p in interior_order(n)) + "-"
            + "".join(tgt_ports.get(p, "?") for p in boundary_order(n)))


def embed_entries(entries, n: int, offsets):
    out = []
    for e, (di, dj) in itertools.product(entries, offsets):
        new = dict(e)
        new["kv"] = shift_kv(e["kv"], di, dj, n)
        new["topology"] = shift_topology(e["topology"], di, dj, n)
        new["embed"] = dict(size=n, offset=[di, dj], source_topology=e["topology"])
        out.append(new)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--size", type=int, default=4)
    ap.add_argument("--offsets", default="all", help="'all' (every placement) or a list like '00,11'")
    a = ap.parse_args(argv)
    k = a.size - 3
    offsets = (list(itertools.product(range(k + 1), repeat=2)) if a.offsets == "all"
               else [(int(s[0]), int(s[1])) for s in a.offsets.split(",")])
    lib = json.load(open(a.src))
    lib["entries"] = embed_entries(lib["entries"], a.size, offsets)
    lib["embed"] = dict(src=a.src, size=a.size, offsets=offsets)
    text = json.dumps(lib, sort_keys=True, separators=(",", ":"))
    open(a.out, "w").write(text)
    print(a.out, len(lib["entries"]), hashlib.sha256(text.encode()).hexdigest()[:16])


if __name__ == "__main__":
    main()
