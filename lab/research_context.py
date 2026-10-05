"""Print current local research context; never access or launch cloud jobs."""

from __future__ import annotations

from datetime import datetime
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def render_context(root: Path, now: datetime) -> str:
    """Read the current authority files without reviving historical plan limits."""
    manifest = json.loads((root / "submissions/current/manifest.json").read_text())
    status = (root / "STATUS.md").read_text().strip()
    lines = [
        f"Learn2Design current local context — {now.isoformat()}",
        "This command does not inspect the cluster; observation dates remain historical.",
        f"Submitted artifact: {manifest['codabench_submission_id']}, SHA256 {manifest['source_sha256']}.",
        "Read docs/submission.md, docs/scoring.md, docs/agents/research-approach.md and research_artifact/catalog/README.md.",
        "Short screens do not establish four-hour performance or reject a family.",
        "Campaign gates and method settings are scoped choices; the official target is mean feasible endpoint loss.",
        "Dated plans and frozen campaign decisions do not grant current resource or submission authority.",
        "",
        status,
    ]
    return "\n".join(lines)


def main() -> None:
    print(render_context(ROOT, datetime.now().astimezone()))


if __name__ == "__main__":
    main()
