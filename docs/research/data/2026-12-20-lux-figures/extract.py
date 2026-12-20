"""Read numeric literals from the 20 Dec 2026 Lux figure resource, without executing JavaScript."""

import csv
import hashlib
import json
from pathlib import Path
import re
import sys

DIGEST = "75cbb20e1beb67f8334227d578ea4783552843d1df38446df2f98c99307d2371"


def extract(source, dest):
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Figure resource changed. Check captions and data schema before extracting.")
    text = raw.decode()
    dest.mkdir(exist_ok=True, parents=True)

    def obj(marker):
        return json.JSONDecoder().raw_decode(text.split(marker, 1)[1])[0]

    def save(name, cols, rows):
        with (dest / f"{name}.csv").open("w") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(cols.split())
            writer.writerows(rows)

    def data(name, value):
        (dest / f"{name}.json").write_text(json.dumps(value, separators=(",", ":")) + "\n")

    rally = obj("const RALLY=")
    rows = [(n, t, y, "measured") for n, seq in rally.items() for t, y in seq]
    t0, y0 = rally["2"][-1]
    extension = json.loads(text.split("const room2x2BenchmarkLosses=")[1].split(";")[0].replace(",\n]", "]"))
    for i, y in enumerate(extension[1:], 1):
        rows.append(("2", t0 + i * 900, y0 + (y - extension[0]), "estimated"))
    save("grid", "size seconds mean_loss status", sorted(rows))
    save("extension", "seconds separate_15_run_mean", ((t0 + i * 900, y) for i, y in enumerate(extension)))
    components = obj("const PS=")
    save(
        "components",
        "hours configuration mean_loss",
        ((t, k, v) for k, seq in components["series"].items() for t, v in zip(components["t"], seq, strict=True)),
    )
    data("p01", obj("const P01="))
    bank = obj("const DATA=")
    save("library", "library hours mean_loss sem", ((k, *pt) for k in ("with", "without") for pt in bank.pop(k)))
    data("generations", bank)
    restart = obj("const M=/*MEASURED-BEGIN*/")
    save(
        "restart",
        "hours series mean lo95 hi95",
        (
            (t, k, seq["mean"][i], seq["lo"][i], seq["hi"][i])
            for k, seq in restart.items()
            if isinstance(seq, dict)
            for i, t in enumerate(restart["hours"])
        ),
    )
    sweep = re.search(r"const SWEEP=\{ps:(.*?),df:(.*?)\};", text)
    save(
        "h100",
        "solver batch eval_per_second",
        ((k, *pt) for k, seq in zip(("Lux", "Differometor"), sweep.groups(), strict=True) for pt in json.loads(seq)),
    )
    official = re.findall(r'"m": (-?[.\d]+), "e": ([.\d]+)', text.split('const ROWS=[{"label":')[1].split(";")[0])
    save("round4", "entry mean_loss sem", ((k, *pt) for k, pt in zip(("Lux", "1", "2", "3"), official, strict=True)))

    # Decorative settings in the opening and closing illustrations. These are not measurements.
    def mapping(marker):
        pairs = re.findall(r"'([^']+)':(-?[\d.]+)", text.split(marker, 1)[1].split("};")[0])
        return {key: float(v) for key, v in pairs}

    data(
        "illustration",
        dict(
            cell_percent=mapping("const cellRatios="),
            phase_rad=mapping("const linkPhases="),
            laser_mW=12,
            squeezing_dB=5.8,
            detector_percent=94,
            field_seed=9031,
            component_seed=4471,
            room_seeds=[4134, 4151, 4168],
            coordinate_demo=dict(steps=22, angle_rad=0.52, scales=[0.30, 0.05], rates=dict(diagonal=0.1, coupled=0.07)),
        ),
    )
    assert t0 == 28800 and len(extension) == 65 and len(rows) == 572
    assert len(restart["hours"]) == 234 and len(bank["runs"]) == 15


if __name__ == "__main__":
    extract(Path(sys.argv[1]), Path(sys.argv[2]))
