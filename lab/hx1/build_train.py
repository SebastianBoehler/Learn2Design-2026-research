"""Build HX1's offline training set: lib-v4 donors plus the public dataset's 3x3 designs with saved loss below 0,
keyed like lib-v4 (pair keys), with the C4 orbits of all 20 Round 3 / Round 4 case topologies removed.

    .venv/bin/python -m lab.hx1.build_train OUT.json
The dataset (organizers' repository, MIT) saved losses at 50 frequency points; they are a quality label only.
"""
import hashlib, json, sys
from pathlib import Path

import h5py
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
CASES = ["CGDGCHGHD-LLSLLSDLLLLL", "FDHBBHADF-SSSSSLLSLDLS", "AAGGDCBFG-LHSLSSLSLLLL", "HDCGECBFA-SSLLSLLSLSHS",
         "BAFACDCEC-SLSSLSHSLSSL", "FGEGHAGDG-SDSSLLLSSSSL", "AFAFHHDDH-SSSLLHLSSLSS", "FAGEHCFAG-LLLDLLSSSLLL",
         "FDFFFFAAB-LLSDSLLLSSLL", "BDHGBDBFE-LSSSSLSLLLDL",  # Round 3 c1..c10 (r3cases.txt order)
         "FADFCCFFA-DLLLLLSLSSSS", "DFABFCEAB-DSLLLLLLLSLL", "DECCEGEFG-LSSSLDSLLLLS", "FHFDBEFEA-LLLSSSLSSLSD",
         "EHHEFDGEB-LSLLLHLLSLSS", "HCCDDECEE-SSSSLLLHLSSL", "BHCDFEHAF-SLSDSLLSLSLL", "CAHBGCABE-LSSSLLSSLLHL",
         "FDDADCABE-SSSLSSHLSSSL", "EFFHHGHDC-LLSLSLHLLSSL"]  # Round 4 c1..c10


def turn(t):
    """C4 rotation of a 3x3 topology string (same convention as s2ft_base.turn_topology, checked in tests)."""
    sys.path.insert(0, str(F2))
    import symmetry  # noqa: E402
    return symmetry.turn_topology(t) if hasattr(symmetry, "turn_topology") else None


def orbit(t):
    sys.path.insert(0, str(F2))
    from s2ft_base import own_orbit  # noqa: E402
    return own_orbit(t)


def main(out):
    banned = set().union(*(orbit(t) for t in CASES))
    lib = json.loads((F2 / "assets/lib-v4.json").read_text())["entries"]
    rows = [dict(topology=e["topology"], kv=e["kv"], loss=float(e["loss"]), source="lib-v4")
            for e in lib if e["topology"] not in banned]
    sys.path.insert(0, str(ROOT / "dataset/examples"))
    from dataset_utils import reconstruct_uifo_setup  # noqa: E402
    h = h5py.File(ROOT / "dataset/dataset.h5", "r")
    E, P = h["entries"][:], h["bounded_params"]
    cache = {}
    for e in E[(E["loss"] < 0) & (E["size"] == 3)]:
        t = e["topology_string"].decode() if isinstance(e["topology_string"], bytes) else str(e["topology_string"])
        if t in banned:
            continue
        if t not in cache:
            _, pairs = reconstruct_uifo_setup(t, 3)
            cache[t] = [f"{repr(p[0])}|{repr(p[1])}" for p in pairs]
        x = np.asarray(P[int(e["param_offset"]):int(e["param_offset"]) + int(e["param_length"])], float)
        if len(x) != len(cache[t]):
            continue
        rows.append(dict(topology=t, kv=dict(zip(cache[t], x.tolist())), loss=float(e["loss"]), source="dataset"))
    Path(out).write_text(json.dumps(dict(
        schema="learn2design.hx1.train.v1", excluded_orbits_of=CASES, n_excluded_topologies=len(banned),
        lib_sha256=hashlib.sha256((F2 / "assets/lib-v4.json").read_bytes()).hexdigest(),
        dataset_sha256=hashlib.sha256((ROOT / "dataset/dataset.h5").read_bytes()).hexdigest(), entries=rows)))
    print(f"{len(rows)} entries ({sum(r['source'] == 'dataset' for r in rows)} dataset), {len(banned)} banned topologies")


if __name__ == "__main__":
    main(sys.argv[1])
