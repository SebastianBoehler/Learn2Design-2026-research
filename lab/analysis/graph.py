"""Validate and render the normalized Learn2Design decision graph."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from pathlib import PurePosixPath
import re
import zipfile


ARCHIVE_PREFIX = "archive:"


def _evidence_exists(reference: str, repo_root: Path, archive_names: set[str]) -> bool:
    if reference.startswith(ARCHIVE_PREFIX):
        member = reference.removeprefix(ARCHIVE_PREFIX)
        path = PurePosixPath(member)
        return (
            bool(member)
            and not path.is_absolute()
            and ".." not in path.parts
            and member in archive_names
        )
    root = repo_root.resolve()
    candidate = (root / reference).resolve()
    return candidate.is_relative_to(root) and candidate.is_file()


def validate_catalog(catalog: dict, repo_root: Path) -> None:
    if catalog.get("schema_version") != 1:
        raise ValueError("catalog schema_version must be 1")
    nodes = catalog.get("nodes")
    edges = catalog.get("edges")
    if not isinstance(nodes, list) or not isinstance(edges, list):
        raise ValueError("catalog nodes and edges must be lists")
    identifiers = [node.get("id") for node in nodes]
    if any(not isinstance(identifier, str) or not identifier for identifier in identifiers):
        raise ValueError("every node requires an id")
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("node ids must be unique")
    snapshot = repo_root / "research_artifact/evidence/raw_snapshot.zip"
    archive_names: set[str] = set()
    if snapshot.is_file():
        with zipfile.ZipFile(snapshot) as archive:
            archive_names = set(archive.namelist())
    for node in nodes:
        for field in ("type", "title", "status"):
            if not isinstance(node.get(field), str) or not node[field]:
                raise ValueError(f"node {node['id']} requires {field}")
        evidence = node.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            raise ValueError(f"node {node['id']} requires evidence")
        for relative in evidence:
            if not isinstance(relative, str) or not _evidence_exists(
                relative, repo_root, archive_names
            ):
                raise ValueError(f"missing evidence for {node['id']}: {relative}")
    current = [node for node in nodes if node["type"] == "submission" and node.get("current")]
    if len(current) != 1:
        raise ValueError("catalog must contain exactly one current submission")
    known = set(identifiers)
    for edge in edges:
        if edge.get("source") not in known or edge.get("target") not in known:
            raise ValueError(f"edge references unknown node: {edge}")
        if not isinstance(edge.get("relation"), str) or not edge["relation"]:
            raise ValueError("edge relation is required")


def build_graph(catalog: dict) -> dict:
    return {
        "schema_version": 1,
        "nodes": sorted(catalog["nodes"], key=lambda node: node["id"]),
        "edges": sorted(
            catalog["edges"],
            key=lambda edge: (edge["source"], edge["relation"], edge["target"]),
        ),
    }


def _identifier(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", value)


def _label(value: str) -> str:
    return value.replace('"', "'")


def render_mermaid(graph: dict) -> str:
    lines = ["flowchart TD"]
    for node in graph["nodes"]:
        label = _label(f"{node['id']}: {node['title']}\\n{node['status']}")
        lines.append(f'  {_identifier(node["id"])}["{label}"]')
    for edge in graph["edges"]:
        lines.append(
            f"  {_identifier(edge['source'])} -->|{_label(edge['relation'])}| "
            f"{_identifier(edge['target'])}"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("catalog", type=Path)
    parser.add_argument("repo_root", type=Path)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    catalog = json.loads(args.catalog.read_text(encoding="utf-8"))
    validate_catalog(catalog, args.repo_root)
    graph = build_graph(catalog)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "experiment_graph.json").write_text(
        json.dumps(graph, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    (args.output_dir / "experiment_graph.mmd").write_text(
        render_mermaid(graph), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
