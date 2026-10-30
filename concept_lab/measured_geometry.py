"""Deterministic projection of saved vectors; never reconstruct missing paths."""

import numpy as np


def project_snapshots(phases):
    snapshots = []
    for name, phase in phases.items():
        first = phase["trace"][0]
        for chain, vector in enumerate(phase["initial_params"]):
            snapshots.append(
                dict(
                    phase=name,
                    chain=chain,
                    kind="start",
                    vector=vector,
                    seconds=first["seconds"],
                    loss=first["losses"][chain],
                    feasible=first["feasible"][chain],
                )
            )
        best = phase["best"]
        hits = [
            (event["seconds"], chain)
            for event in phase["trace"]
            for chain, (loss, feasible) in enumerate(zip(event["losses"], event["feasible"], strict=True))
            if feasible and loss == best["loss"]
        ]
        if not hits:
            raise ValueError("archive vector lacks matching measured loss")
        seconds, chain = hits[0]
        snapshots.append(
            dict(
                phase=name,
                chain=chain,
                kind="best archive",
                vector=best["params"],
                seconds=seconds,
                loss=best["loss"],
                feasible=True,
            )
        )
    vectors = np.asarray([p["vector"] for p in snapshots], dtype=float)
    if vectors.ndim != 2 or not np.isfinite(vectors).all():
        raise ValueError("invalid snapshot vectors")
    center = vectors.mean(axis=0)
    _, singular, basis = np.linalg.svd(vectors - center, full_matrices=False)
    basis = basis[:2]
    for axis in basis:
        if axis[np.argmax(np.abs(axis))] < 0:
            axis *= -1
    xy = (vectors - center) @ basis.T
    for point, coords in zip(snapshots, xy, strict=True):
        point["xy"] = coords.tolist()
    energy = float(np.sum(singular**2))
    return dict(
        kind="PCA of sparse saved unbounded z vectors",
        units="dimensionless z",
        center=center.tolist(),
        basis=basis.tolist(),
        dimensions=vectors.shape[1],
        explained_variance=(singular[:2] ** 2 / energy).tolist() if energy else [0.0, 0.0],
        points=snapshots,
        trajectory_available=False,
        gradients_available=False,
    )


def topology_graph(base):
    # Decoder is the installed public dfbench API, not an invented wiring model.
    from dfbench.problems.uifo import topology_from_string

    spec = base["problem_spec"]["params"]
    centers, boundaries = topology_from_string(spec["topology"], size=spec["size"])
    nodes = []
    for key, kind in {**centers, **boundaries}.items():
        nodes.append(
            dict(
                id=key,
                row=int(key[0]),
                column=int(key[1]),
                component=kind[0] if isinstance(kind, tuple) else kind,
                orientation=kind[1] if isinstance(kind, tuple) else None,
            )
        )
    edges = [
        [a["id"], b["id"]]
        for i, a in enumerate(nodes)
        for b in nodes[i + 1 :]
        if abs(a["row"] - b["row"]) + abs(a["column"] - b["column"]) == 1
    ]
    return dict(
        encoding=spec["topology"],
        nodes=nodes,
        edges=edges,
        layout="grid adjacency; schematic positions, not measured lengths",
        optimization_pairs=base["optimization_pairs"],
        bounds=base["bounds"],
    )
