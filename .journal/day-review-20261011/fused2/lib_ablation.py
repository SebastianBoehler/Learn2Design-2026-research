"""Library-ablation packages for the final method (crlean-s2ft, sha 2cf29dd9...): predeclared Oct 28.

    .venv/bin/python fused2/lib_ablation.py PACKAGE.zip OUTDIR

Writes OUTDIR/crlean-s2ft-lib0.zip (no entries) and OUTDIR/crlean-s2ft-lib50.zip (a seeded half of the
C4 orbits, every entry of a chosen orbit kept, so rotations never split across halves). submission.py and
requirements.txt are copied byte-identical; only assets/endpoint_library.json changes. Prints sha256s.
"""
import hashlib, importlib.util, json, sys, zipfile
from pathlib import Path

SEED = 20261028
LIB = "assets/endpoint_library.json"


def own_orbit_fn(src: bytes):
    """own_orbit from the package's own submission.py (no dfbench import needed for these helpers)."""
    code = src.decode()
    head = code[:code.index("class ")]  # helpers only; the algorithm class needs dfbench
    ns = {"__file__": "submission.py"}
    exec(compile(head.replace("from dfbench", "# from dfbench"), "submission_helpers", "exec"), ns)
    return ns["own_orbit"]


def write(pkg: zipfile.ZipFile, out: Path, entries: list) -> str:
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for info in pkg.infolist():
            data = pkg.read(info.filename)
            if info.filename == LIB:
                data = json.dumps({"entries": entries}).encode()
            z.writestr(info.filename, data)
    return hashlib.sha256(out.read_bytes()).hexdigest()


def main(pkg_path: str, outdir: str) -> None:
    import numpy as np
    pkg = zipfile.ZipFile(pkg_path)
    entries = json.loads(pkg.read(LIB))["entries"]
    own_orbit = own_orbit_fn(pkg.read("submission.py"))
    key = {t: min(own_orbit(t)) for t in {e["topology"] for e in entries}}
    orbits = sorted(set(key.values()))
    keep = set(np.random.default_rng(SEED).permutation(orbits)[: len(orbits) // 2].tolist())
    half = [e for e in entries if key[e["topology"]] in keep]
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    rep = {"source_sha256": hashlib.sha256(Path(pkg_path).read_bytes()).hexdigest(), "seed": SEED,
           "entries": len(entries), "orbits": len(orbits),
           "lib0": {"entries": 0, "sha256": write(pkg, out / "crlean-s2ft-lib0.zip", [])},
           "lib50": {"entries": len(half), "orbits": len(keep),
                     "sha256": write(pkg, out / "crlean-s2ft-lib50.zip", half)}}
    (out / "lib_ablation.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
