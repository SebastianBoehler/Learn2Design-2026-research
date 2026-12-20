"""Reconstruct the exact mixed-start study bank from the archived b167 designs."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

from lab.valley.starts import FUSED

STUDY = Path(__file__).resolve().parents[3] / "docs/research/data/2026-12-20-lux-matched"
BANK_SHA256 = "b9cf22a43e5bca4a9f0875e1a7aa035078919ae6b03672e012b033c6b1026143"


def rebuild():
    root = FUSED / "data"
    library = sha256((root / "assets/lib-v6.json").read_bytes()).hexdigest()
    entries = []
    with (STUDY / "bank.csv").open() as manifest:
        for row in csv.DictReader(manifest):
            raw = (root / row["source"]).read_bytes()
            if sha256(raw).hexdigest() != row["sha256"]:
                raise ValueError(f"Harvest record changed: {row['source']}")
            d = json.loads(raw)
            if d["library"]["sha256"] != library:
                raise ValueError("Source library mismatch")
            entries.append(
                dict(
                    topology=d["topology"],
                    seed=d["topology_seed"],
                    loss=d["best"],
                    kv=dict(zip(d["optimization_keys"], d["best_bounded"], strict=True)),
                    source=row["source"],
                    sha256=row["sha256"],
                )
            )
    payload = json.dumps(dict(lib_v6=library, entries=entries), allow_nan=False).encode()
    if sha256(payload).hexdigest() != BANK_SHA256:
        raise ValueError("Reconstructed bank differs from the timed study")
    return payload


if __name__ == "__main__":
    data = rebuild()
    with Path(sys.argv[1]).open("xb") as output:
        output.write(data)
