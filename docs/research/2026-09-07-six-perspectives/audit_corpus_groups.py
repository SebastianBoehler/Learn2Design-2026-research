"""Read-only corpus grouping audit; no simulator imports or evaluations."""
import collections
import hashlib
import json
from pathlib import Path

import h5py


def decoded(value):
    return value.decode() if isinstance(value, bytes) else str(value)


def audit(path):
    with h5py.File(path, "r") as dataset:
        rows = dataset["entries"][:]
    parents = list(range(len(rows)))

    def find(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]
            i = parents[i]
        return i

    def join(i, j):
        parents[find(i)] = find(j)

    identifiers = [decoded(row["unique_hash"]) for row in rows]
    assert all(identifiers), "Empty unique_hash makes parent identity ambiguous"
    assert len(set(identifiers)) == len(rows), "Duplicate unique_hash in corpus"
    hashes = {identifier: i for i, identifier in enumerate(identifiers)}
    topology_first = {}
    unresolved = collections.Counter()
    parent_links = 0
    for i, row in enumerate(rows):
        topology = decoded(row["topology_string"])
        if topology in topology_first:
            join(i, topology_first[topology])
        topology_first.setdefault(topology, i)
        parent = decoded(row["initialized_from"])
        if parent:
            parent_links += 1
            if parent in hashes:
                join(i, hashes[parent])
            else:
                unresolved[parent] += 1
    # An absent parent still defines a common lineage for its children.
    missing_parent_first = {}
    for i, row in enumerate(rows):
        parent = decoded(row["initialized_from"])
        if parent and parent not in hashes:
            if parent in missing_parent_first:
                join(i, missing_parent_first[parent])
            missing_parent_first.setdefault(parent, i)
    topologies = collections.Counter(decoded(row["topology_string"]) for row in rows)
    groups = collections.Counter(find(i) for i in range(len(rows)))
    with open(path, "rb") as stream:
        fingerprint = hashlib.file_digest(stream, "sha256").hexdigest()
    return {
        "input": str(path), "sha256": fingerprint, "rows": len(rows),
        "topology_strings": len(topologies),
        "top_four_topology_rows": sum(count for _, count in topologies.most_common(4)),
        "topology_plus_recorded_parent_groups": len(groups),
        "largest_group_rows": sorted(groups.values(), reverse=True)[:5],
        "rows_with_parent": parent_links,
        "unresolved_parent_rows": sum(unresolved.values()),
        "unresolved_parent_hashes": len(unresolved),
        "size_counts": dict(collections.Counter(decoded(row["size"]) for row in rows)),
        "limitation": "Recorded links only; group count is not an independent-task estimate. No physics labels were recomputed.",
    }


if __name__ == "__main__":
    import sys
    print(json.dumps(audit(Path(sys.argv[1])), indent=2))
