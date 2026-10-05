"""Audit donor sampling units and label availability, without physics evaluations."""
from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path

import h5py
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "run_data/exp092/reference/dataset.h5"
INDEX = ROOT / "run_data/exp092/reference/canonical_index.npz"
OUTPUT = ROOT / "run_data/review-20260930/optimization"


def concentration(labels):
    counts = Counter(labels)
    sizes = np.array(sorted(counts.values(), reverse=True), dtype=int)
    return dict(rows=int(sizes.sum()), groups=len(sizes),
        singleton_groups=int((sizes == 1).sum()),
        rows_in_singleton_groups=int((sizes == 1).sum()),
        largest_group_rows=sizes[:10].tolist(),
        top4_rows=int(sizes[:4].sum()), top4_fraction=float(sizes[:4].sum() / sizes.sum()),
        inverse_simpson_concentration=float(sizes.sum() ** 2 / (sizes.astype(float) ** 2).sum())), sizes


def audit():
    with h5py.File(INPUT, "r") as data:
        rows = data["entries"][:]
        pool = data["bounded_params"][:]
        attrs = {key: value.item() if isinstance(value, np.generic) else value
                 for key, value in data.attrs.items()}
        schema = {key: dict(shape=list(data[key].shape), dtype=str(data[key].dtype)) for key in data}
    identifiers = {value: i for i, value in enumerate(rows["unique_hash"])}
    assert len(identifiers) == len(rows)
    parents = [i for i in range(len(rows)) if rows[i]["initialized_from"]]
    unresolved = [i for i in parents if rows[i]["initialized_from"] not in identifiers]
    cross_topology = [i for i in parents if rows[i]["initialized_from"] in identifiers
        and rows[i]["topology_string"] != rows[identifiers[rows[i]["initialized_from"]]]["topology_string"]]
    all_topologies, counts = concentration(rows["topology_string"])
    size3 = rows[rows["size"] == 3]
    size3_topologies, _ = concentration(size3["topology_string"])
    with np.load(INDEX, allow_pickle=False) as index:
        assert np.array_equal(rows["loss"][rows["size"] == 3].astype("f4"), index["L"])
        assert np.array_equal(size3["topology_string"].astype("U"), index["topo_list"][index["T"]])
        index_schema = {key: dict(shape=list(index[key].shape), dtype=str(index[key].dtype)) for key in index}
    duplicates = {}
    for i, row in enumerate(rows):
        offset, n = int(row["param_offset"]), int(row["param_length"])
        digest = hashlib.sha256(pool[offset:offset + n].tobytes()).hexdigest()
        duplicates.setdefault((row["topology_string"], digest), []).append(i)
    duplicate_details = [dict(topology=topology.decode(), rows=len(indices),
        source_files=len(set(rows["source_file"][indices])),
        parent_linked_rows=sum(bool(v) for v in rows["initialized_from"][indices]),
        stored_loss_range=float(np.ptp(rows["loss"][indices])))
        for (topology, _), indices in duplicates.items() if len(indices) > 1]
    parent_deltas = np.array([rows[i]["loss"] - rows[identifiers[rows[i]["initialized_from"]]]["loss"]
                             for i in parents if rows[i]["initialized_from"] in identifiers])
    # This is a synthetic split of existing data, not model training or validation.
    order = np.random.default_rng(20260930).permutation(len(rows))
    train, test = order[:int(.8 * len(rows))], order[int(.8 * len(rows)):]
    train_topologies = set(rows["topology_string"][train])
    test_topologies = set(rows["topology_string"][test])
    overlapping_test_rows = sum(t in train_topologies for t in rows["topology_string"][test])
    groups = Counter()
    loss_sums = Counter()
    for row in rows:
        groups[row["topology_string"]] += 1
        loss_sums[row["topology_string"]] += float(row["loss"])
    payload = dict(input=str(INPUT.relative_to(ROOT)),
        sha256=hashlib.sha256(INPUT.read_bytes()).hexdigest(),
        canonical_sha256=hashlib.sha256(INDEX.read_bytes()).hexdigest(),
        entries_schema=str(rows.dtype), dataset_schema=schema, index_schema=index_schema,
        selection_metadata=attrs,
        all_exact_topologies=all_topologies, size3_exact_topologies=size3_topologies,
        source_file_concentration=concentration(rows["source_file"])[0],
        lineage=dict(nonempty_parent_links=len(parents), resolved=len(parents) - len(unresolved),
            unresolved=len(unresolved), cross_exact_topology=len(cross_topology),
            distinct_parent_hashes=len(set(rows["initialized_from"][parents])),
            stored_parent_child_deltas=dict(threshold=1e-7,
                improve=int((parent_deltas < -1e-7).sum()),
                tie=int((np.abs(parent_deltas) <= 1e-7).sum()),
                worsen=int((parent_deltas > 1e-7).sum()),
                quantiles={str(q): float(np.quantile(parent_deltas, q)) for q in (0, .1, .5, .9, 1)})),
        exact_bounded_design_duplicates=dict(duplicate_groups=len(duplicate_details),
            repeated_rows=sum(len(ids) - 1 for ids in duplicates.values()),
            groups=sorted(duplicate_details, key=lambda d: d["rows"], reverse=True)),
        stored_loss=dict(row_weighted_mean=float(rows["loss"].mean()),
            exact_topology_weighted_mean=float(np.mean([loss_sums[t] / n for t, n in groups.items()])),
            quantiles={str(q): float(np.quantile(rows["loss"], q)) for q in (0, .1, .5, .9, 1)}),
        illustrative_random_row_split=dict(seed=20260930, train_fraction=.8,
            train_rows=len(train), test_rows=len(test),
            train_exact_topologies=len(train_topologies), test_exact_topologies=len(test_topologies),
            overlapping_test_topologies=len(train_topologies & test_topologies),
            test_rows_with_training_topology=overlapping_test_rows,
            test_row_overlap_fraction=overlapping_test_rows / len(test)),
        label_contract=dict(available=["selected optimized bounded parameters", "stored scalar endpoint loss",
            "endpoint sensitivity vectors", "endpoint power vectors", "exact topology and declared parent identity",
            "selected parent-child endpoint differences from eleven distinct parents"],
            absent=["optimizer states and gradients along the path", "action probabilities",
                "unchosen branch outcomes", "charged continuation-time labels", "original unselected topology sampling law"]),
        limitations=["Inverse Simpson is row-concentration diversity, not an independent-task estimate.",
            "Exact strings do not establish physical graph-equivalence groups.",
            "Equal bounded designs need not be duplicate raw optimizer states or executions.",
            "Stored donor losses were not recomputed with the current Objective.",
            "Group weighting changes the empirical training law but does not identify the hidden competition law."])
    return payload, counts


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    payload, counts = audit()
    (OUTPUT / "donor-label-audit.json").write_text(json.dumps(payload, indent=2) + "\n")
    cumulative = np.cumsum(counts) / counts.sum()
    x = np.arange(1, len(counts) + 1)
    fig, ax = plt.subplots(figsize=(8, 4.5), constrained_layout=True)
    ax.semilogx(x, cumulative, color="#1d5d78", linewidth=2, label="Fraction of donor rows")
    ax.semilogx(x, x / len(counts), color="#a14628", linewidth=2,
                label="Fraction of distinct exact topology strings")
    ax.scatter([4], [cumulative[3]], color="#1d5d78")
    ax.annotate(f"Four strings: {cumulative[3]:.1%} of rows", (4, cumulative[3]),
                xytext=(8, .4), arrowprops=dict(arrowstyle="-", color="#777"))
    ax.set(xlabel="Exact topology strings, sorted by row count (log scale)",
           ylabel="Cumulative fraction", ylim=(0, 1.03),
           title="29,650 donor endpoints have uneven topology representation")
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="lower right")
    fig.savefig(OUTPUT / "donor-concentration.png", dpi=180)
    fig.savefig(OUTPUT / "donor-concentration.svg")
    plt.close(fig)
    print(json.dumps(dict(topologies=payload["all_exact_topologies"],
                         split=payload["illustrative_random_row_split"]), indent=2))


if __name__ == "__main__":
    main()
