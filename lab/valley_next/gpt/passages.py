"""Audit scored first passages under the actual halving schedule. Run as a module from the root."""
import gzip
import json
import math
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from statistics import mean, stdev

ROOT = Path(".journal/day-review-20261011/fused2")
RAW = ROOT / "data/lab/raw"
OUT = ROOT / "valley-20261212/gpt"
HORIZONS = (1, 100, 250, 500, 1000, 2000, 4000, 8000, 16000, 32000)
LEVELS = (math.inf, 0, -.5, -.9)
PANELS = {"r4": ("b173", "b163", 2), "h7": ("b178", "b167", 5)}


def read_run(path):
    result = json.loads(path.read_bytes())
    assert result["status"] == "success" and result["budget"] == 14400
    lanes = result["lanes"]
    counts = [0] * len(lanes)
    best = [math.inf] * len(lanes)
    first = [[None] * len(LEVELS) for _ in lanes]
    with gzip.open(path.with_name("queries.jsonl.gz")) as stream:
        for line in stream:
            row = json.loads(line)
            if not row["scored"]:
                continue
            i = row["lane"]
            counts[i] += 1
            assert row["lane_queries"] == counts[i]
            value = row["sensitivity"]
            if row["feasible"] and value is not None and math.isfinite(value) and value < best[i]:
                best[i] = value
                for j, level in enumerate(LEVELS):
                    if value < level and first[i][j] is None:
                        first[i][j] = counts[i]
    assert sum(counts) == result["eval_count"] and min(best) == result["best"]
    for lane in lanes:
        i = lane["lane"]
        assert counts[i] == lane["queries"]
        assert (best[i] if math.isfinite(best[i]) else None) == lane["best_loss"]

    def snapshot(q):
        hits = [sum(n is not None and n <= q for n in column) for column in zip(*first)]
        return dict(funded=sum(n >= q for n in counts), hits=hits,
                    fractions=[n / len(lanes) for n in hits])

    data = {k: result[k] for k in ("topology_seed", "optimizer_seed", "topology", "sources_sha256",
                                   "core", "eval_count", "best")}
    data.update(path=str(path), starts=len(lanes), donors=len(result["donors"]),
                counts=counts, first=first, snapshots={q: snapshot(q) for q in HORIZONS},
                final_hits=snapshot(max(counts))["hits"])
    print(path.parent.name, path.parent.parent.name, data["final_hits"], flush=True)
    return data


def panel_paths(panel):
    uniform, donor, n = PANELS[panel]
    for i in range(1, n + 1):
        for batch in (uniform, donor):
            path, = RAW.glob(f"{batch}-*/{panel}-c{i}-s*/result.json")
            yield path


def summarize(rows):
    gaps = []
    for u, d in zip(rows[::2], rows[1::2], strict=True):
        assert all(u[k] == d[k] for k in ("topology", "topology_seed", "optimizer_seed"))
        assert not u["donors"] and d["donors"] == d["starts"]
        gaps.append(u["best"] - d["best"])
    return dict(gaps=gaps, mean=mean(gaps), se=stdev(gaps)/math.sqrt(len(gaps)), runs=rows)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    with ProcessPoolExecutor(max_workers=3) as pool:
        for panel in PANELS:
            summary = summarize(list(pool.map(read_run, panel_paths(panel))))
            (OUT / f"{panel}.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
