from pathlib import Path

from lab.experiments.exp082 import protocol
from lab.experiments.exp082.mlcloud_plan import prepare_plan


def test_frozen_matrices_are_distinct_and_counterbalanced() -> None:
    short = protocol.short_matrix()
    assert len(short) == 9
    assert len(set(short)) == len(short)
    assert set(protocol.SCREEN_TOPOLOGIES).isdisjoint(protocol.FULL_TOPOLOGIES)
    assert {protocol.arm_order(*task) for task in short} == {
        protocol.ARMS,
        tuple(reversed(protocol.ARMS)),
    }
    assert protocol.PREFIX_SECONDS + protocol.TAIL_SECONDS == 3_600
    assert protocol.FULL_SECONDS == 4 * 60 * 60


def test_mlcloud_plan_freezes_one_gpu_and_long_science_window(tmp_path: Path) -> None:
    spec = prepare_plan(
        tmp_path / "plan",
        stage="science",
        task_id="exp082-science-test",
        submission_nonce="exp082-science-test-nonce",
        remote_root=Path("/mnt/lustre/work/gehler/gfh527/learn2design/exp082-test"),
        source="a" * 64,
    )
    assert spec.gpus == 1
    assert spec.time_limit == "2-00:00:00"
    assert spec.controller_timeout_seconds > 48 * 60 * 60
    batch = (tmp_path / "plan/job.sbatch").read_text()
    assert "lab.experiments.exp082.runner" in batch
    assert "#SBATCH --time=2-00:00:00" in batch
