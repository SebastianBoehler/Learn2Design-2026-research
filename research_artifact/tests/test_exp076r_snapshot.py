import hashlib
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def test_exp076r_archives_terminal_rejected_gate() -> None:
    prefix = "run_data/exp076r_public_naadam"
    snapshot = ROOT / "research_artifact/evidence/raw_snapshot.zip"
    with zipfile.ZipFile(snapshot) as archive:
        names = set(archive.namelist())
        campaign = json.loads(archive.read(f"{prefix}/campaign.json"))
        gate_bytes = archive.read(f"{prefix}/stage_a_gate.json")
        gate = json.loads(gate_bytes)
        setup = json.loads(archive.read(f"{prefix}/infrastructure/setup.json"))
        probe = json.loads(
            archive.read(f"{prefix}/infrastructure/runtime_probe.json")
        )

    assert campaign["status"] == "complete"
    assert campaign["decision"] == "stop_naadam_family"
    assert campaign["completed_task_count"] == 9
    assert len(campaign["result_manifest"]) == 9
    assert campaign["failure_artifact_manifest"] == {}
    assert campaign["resource_cleanup_confirmed"] is True
    assert campaign["stage_a_gate_sha256"] == hashlib.sha256(gate_bytes).hexdigest()
    assert campaign["stage_b_gate_sha256"] is None
    assert gate["stage_b_authorized"] is False
    assert gate["selected_arm"] is None
    assert gate["public_naadam_vs_control"]["passed"] is False
    assert gate["reset_increment"]["passed"] is False
    assert setup["status"] == "success"
    assert probe["status"] == "success"
    assert probe["objective_evaluations"] == 0
    assert all(row["path"] in names for row in campaign["result_manifest"].values())
    assert f"{prefix}/stage_b_gate.json" not in names
