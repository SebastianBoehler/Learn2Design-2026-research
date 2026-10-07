"""Validate current campaign records and render them with the frozen history."""

from __future__ import annotations

import argparse
import glob
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys

from lab.analysis.graph import build_graph, render_mermaid


ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "research_artifact/catalog/experiments.json"
RECORDS = ROOT / "research_artifact/catalog/current_campaigns.json"
GRAPH_PAGE = ROOT / "docs/research/current-experiment-evolution.md"


def _local_paths(root: Path, ref: str) -> list[Path]:
    posix = PurePosixPath(ref)
    if posix.is_absolute() or ".." in posix.parts:
        raise ValueError(f"unsafe local evidence path: {ref}")
    return [Path(path) for path in sorted(glob.glob(str(root / ref)))]


def validate_records(records: dict, catalog: dict, root: Path) -> tuple[list[str], list[str]]:
    issues: list[str] = []
    unavailable: list[str] = []
    if records.get("schema_version") != 1:
        return ["current campaign schema_version must be 1"], unavailable
    campaigns = records.get("campaigns")
    edges = records.get("edges")
    if not isinstance(campaigns, list) or not isinstance(edges, list):
        return ["current campaigns and edges must be lists"], unavailable

    historical_ids = {node.get("id") for node in catalog.get("nodes", [])}
    campaign_ids = [item.get("id") for item in campaigns]
    if any(not isinstance(item, str) or not item for item in campaign_ids):
        issues.append("every campaign requires an id")
    if len(set(campaign_ids)) != len(campaign_ids):
        issues.append("current campaign ids must be unique")
    if historical_ids.intersection(campaign_ids):
        issues.append("current campaign id duplicates a historical catalog id")

    known_ids = historical_ids | set(campaign_ids)
    for campaign in campaigns:
        identifier = campaign.get("id", "<missing>")
        for field in ("title", "state", "source_sha256", "protocol", "report", "reproduction"):
            if not isinstance(campaign.get(field), str) or not campaign[field]:
                issues.append(f"{identifier} requires {field}")
        if re.fullmatch(r"[0-9a-f]{64}", str(campaign.get("source_sha256", ""))) is None:
            issues.append(f"{identifier} source_sha256 must be lowercase SHA-256")
        state = campaign.get("state")
        if state not in {"active", "completed", "cancelled", "cancelled-before-scoring", "failed"}:
            issues.append(f"{identifier} has unsupported state {state!r}")
        decision = campaign.get("decision")
        if state == "active" and decision is not None:
            issues.append(f"{identifier} active decision must be null")
        if state != "active" and (not isinstance(decision, str) or not decision):
            issues.append(f"{identifier} closed campaign requires a decision")
        for field in ("protocol", "report"):
            ref = campaign.get(field)
            if isinstance(ref, str) and not (root / ref).is_file():
                issues.append(f"{identifier} missing repository {field}: {ref}")
        local_refs = campaign.get("local_receipts", [])
        if not isinstance(local_refs, list):
            issues.append(f"{identifier} local_receipts must be a list")
            continue
        for ref in local_refs:
            if isinstance(ref, str):
                pattern, expected = ref, None
            elif isinstance(ref, dict) and isinstance(ref.get("glob"), str):
                pattern, expected = ref["glob"], ref.get("count")
                if not isinstance(expected, int) or expected < 0:
                    issues.append(f"{identifier} receipt glob requires nonnegative count")
                    continue
            else:
                issues.append(f"{identifier} local receipt must be a path or counted glob")
                continue
            try:
                paths = _local_paths(root, pattern)
            except ValueError as error:
                issues.append(f"{identifier}: {error}")
                continue
            if not paths:
                unavailable.append(f"{identifier}: {pattern}")
                continue
            if expected is not None and len(paths) != expected:
                issues.append(
                    f"{identifier} receipt count differs for {pattern}: "
                    f"expected {expected}, found {len(paths)}"
                )
            for path in paths:
                if path.suffix == ".json":
                    try:
                        receipt = json.loads(path.read_text(encoding="utf-8"))
                    except (OSError, json.JSONDecodeError) as error:
                        issues.append(f"{identifier} invalid local receipt {path}: {error}")
                        continue
                    source = receipt.get("source", receipt.get("source_sha256"))
                    if source is not None and source != campaign.get("source_sha256"):
                        issues.append(f"{identifier} local receipt source mismatch: {path}")

    for edge in edges:
        if edge.get("source") not in known_ids or edge.get("target") not in known_ids:
            issues.append(f"current edge references unknown node: {edge}")
        if not isinstance(edge.get("relation"), str) or not edge["relation"]:
            issues.append(f"current edge requires relation: {edge}")
    return issues, unavailable


def merged_graph(catalog: dict, records: dict) -> dict:
    nodes = list(catalog["nodes"])
    for campaign in records["campaigns"]:
        nodes.append({
            "id": campaign["id"],
            "type": "campaign",
            "title": campaign["title"],
            "status": campaign["state"],
            "decision": campaign["decision"],
            "source_sha256": campaign["source_sha256"],
            "reproduction": campaign["reproduction"],
            "evidence": [campaign["protocol"], campaign["report"]],
        })
    return build_graph({
        "schema_version": 1,
        "nodes": nodes,
        "edges": [*catalog["edges"], *records["edges"]],
    })


def _write_graph(graph: dict) -> None:
    mermaid = render_mermaid(graph)
    records = json.loads(RECORDS.read_text(encoding="utf-8"))
    rows = []
    for campaign in records["campaigns"]:
        protocol = f"../../{campaign['protocol']}"
        report = f"../../{campaign['report']}"
        rows.append(
            f"| `{campaign['id']}` | {campaign['state']} | "
            f"[protocol]({protocol}) · [record]({report}) | "
            f"`{campaign['source_sha256'][:12]}` | {campaign['reproduction']} |"
        )
    table = "\n".join([
        "| Campaign | State | Protocol and result/status | Source | Reproduction scope |",
        "|---|---|---|---|---|",
        *rows,
    ])
    GRAPH_PAGE.write_text(
        "# Current experiment evolution\n\n"
        "Generated from the historical experiment catalog and the current campaign records. "
        "The frozen EXP-076 narrative snapshot and its exploration tree remain unchanged.\n\n"
        "Campaign summaries link to their preregistration and result/status record.\n\n"
        "## Current campaign records\n\n" + table + "\n\n"
        "Exact local retention paths and counts are listed in `catalog/current_campaigns.json`; "
        "some retained bytes are intentionally local and are not present in a clean clone.\n\n"
        "```mermaid\n" + mermaid + "```\n\n"
        "Machine-readable current records: "
        "[`current_campaigns.json`](../../research_artifact/catalog/current_campaigns.json).\n",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("audit", "build"))
    args = parser.parse_args()
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    records = json.loads(RECORDS.read_text(encoding="utf-8"))
    issues, unavailable = validate_records(records, catalog, ROOT)
    if args.action == "build" and not issues:
        _write_graph(merged_graph(catalog, records))
    print(json.dumps({
        "status": "invalid" if issues else "valid",
        "issues": issues,
        "local_evidence_unavailable": unavailable,
        "campaigns": len(records.get("campaigns", [])),
    }, indent=2))
    if issues:
        sys.exit(1)


if __name__ == "__main__":
    main()
