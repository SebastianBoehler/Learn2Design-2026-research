from __future__ import annotations

from pathlib import Path

import pytest

from lab.campaigns.slurm_controller import SubmissionAcknowledgementLost
from lab.campaigns.slurm_scheduler import SlurmJobNotFound, SubprocessSlurmScheduler
from lab.tests.slurm_fixtures import slurm_spec as _spec


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def monotonic(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


def test_sbatch_receives_exact_bytes_and_all_frozen_fields(tmp_path: Path) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\nprintf done\n"
    spec = _spec(tmp_path, batch)
    calls: list[tuple[list[str], bytes | None]] = []

    def command(argv: list[str], stdin: bytes | None = None) -> str:
        calls.append((argv, stdin))
        return "417;test-cluster"

    job_id = SubprocessSlurmScheduler(command=command).submit_held(spec, batch)

    assert job_id == "417"
    argv, submitted = calls[0]
    assert argv[0] == "sbatch"
    assert submitted == batch
    for option in (
        "--hold",
        "--parsable",
        "--job-name=smoke-nonce",
        "--account=test-account",
        "--partition=test-a100",
        "--qos=normal",
        "--comment=smoke-nonce",
        "--nodes=1",
        "--ntasks=1",
        "--gpus=1",
        "--cpus-per-task=2",
        "--mem=8G",
        "--time=00:05:00",
        f"--output={spec.stdout_path}",
        f"--error={spec.stderr_path}",
    ):
        assert option in argv


@pytest.mark.parametrize("response", ["not-a-job", "417;different-cluster"])
def test_invalid_sbatch_acknowledgement_requires_nonce_reconciliation(
    tmp_path: Path,
    response: str,
) -> None:
    batch = b"#!/bin/bash\nset -euo pipefail\n"
    spec = _spec(tmp_path, batch)

    def command(argv: list[str], stdin: bytes | None = None) -> str:
        return response

    with pytest.raises(SubmissionAcknowledgementLost):
        SubprocessSlurmScheduler(command=command).submit_held(spec, batch)


def test_inspect_parses_scheduler_owned_identity_and_hold_state() -> None:
    def command(argv: list[str], stdin: bytes | None = None) -> str:
        if argv[:3] == ["scontrol", "show", "config"]:
            return "ClusterName             = test-cluster\nSlurmctldHost = login"
        assert argv == ["scontrol", "show", "job", "--oneliner", "417"]
        return (
            "JobId=417 JobName=smoke-nonce UserId=test-user(1234) "
            "Account=test-account QOS=normal JobState=PENDING Reason=JobHeldUser "
            "Partition=test-a100 Comment=smoke-nonce NumNodes=1-1 NumTasks=4 NumCPUs=8 "
            "ReqTRES=cpu=8,mem=8G,node=1,billing=8,gres/gpu=1 TimeLimit=00:05:00 "
            "WorkDir=/work/campaign StdOut=/work/campaign/logs/417.out "
            "StdErr=/work/campaign/logs/417.err"
        )

    job = SubprocessSlurmScheduler(command=command).inspect("417")

    assert job.job_id == "417"
    assert job.job_name == "smoke-nonce"
    assert job.cluster == "test-cluster"
    assert job.user == "test-user"
    assert job.account == "test-account"
    assert job.partition == "test-a100"
    assert job.qos == "normal"
    assert job.comment == "smoke-nonce"
    assert job.state == "PENDING"
    assert job.held is True
    assert (job.nodes, job.tasks, job.cpus, job.gpus, job.memory) == (1, 4, 8, 1, "8G")
    assert job.time_limit == "00:05:00"
    assert job.work_dir == "/work/campaign"
    assert job.stdout_path == "/work/campaign/logs/417.out"
    assert job.stderr_path == "/work/campaign/logs/417.err"


def test_inspect_signals_a_job_that_aged_out_of_scontrol() -> None:
    def command(argv: list[str], stdin: bytes | None = None) -> str:
        raise RuntimeError("slurm_load_jobs error: Invalid job id specified")

    with pytest.raises(SlurmJobNotFound, match="417"):
        SubprocessSlurmScheduler(command=command).inspect("417")


def test_live_user_reads_the_effective_cluster_identity() -> None:
    def command(argv: list[str], stdin: bytes | None = None) -> str:
        assert argv == ["id", "-un"]
        return "test-user"

    assert SubprocessSlurmScheduler(command=command).live_user() == "test-user"


@pytest.mark.parametrize("output", ["", "two users", "-option"])
def test_live_user_rejects_an_unsafe_identity(output: str) -> None:
    def command(argv: list[str], stdin: bytes | None = None) -> str:
        return output

    with pytest.raises(RuntimeError, match="user identity"):
        SubprocessSlurmScheduler(command=command).live_user()


def test_find_by_nonce_returns_only_exact_user_and_comment() -> None:
    def command(argv: list[str], stdin: bytes | None = None) -> str:
        if argv[0] == "squeue":
            return (
                "417|test-user|test-account|test-a100|normal|smoke-nonce|PENDING|JobHeldUser\n"
                "418|test-user|test-account|test-a100|normal|different|PENDING|JobHeldUser\n"
                "419|other-user|test-account|test-a100|normal|smoke-nonce|PENDING|JobHeldUser"
            )
        if argv[:4] == ["scontrol", "show", "job", "--oneliner"]:
            return (
                "JobId=417 JobName=smoke-nonce UserId=test-user(1234) Account=test-account QOS=normal "
                "JobState=PENDING Reason=JobHeldUser Partition=test-a100 Comment=smoke-nonce "
                "NumNodes=1 NumTasks=1 NumCPUs=2 ReqTRES=cpu=2,mem=8G,node=1,gres/gpu=1 "
                "TimeLimit=00:05:00 WorkDir=/campaign StdOut=/campaign/logs/417.out "
                "StdErr=/campaign/logs/417.err"
            )
        return "ClusterName = test-cluster"

    jobs = SubprocessSlurmScheduler(command=command).find_by_nonce("test-user", "smoke-nonce")

    assert [job.job_id for job in jobs] == ["417"]
    assert jobs[0].cluster == "test-cluster"
    assert jobs[0].held is True


def test_find_by_nonce_tolerates_scheduler_visibility_delay() -> None:
    clock = Clock()
    squeue_rows = iter(("", "417|test-user|test-account|test-a100|normal|smoke-nonce|PENDING|JobHeldUser"))

    def command(argv: list[str], stdin: bytes | None = None) -> str:
        if argv[0] == "squeue":
            return next(squeue_rows)
        if argv[:4] == ["scontrol", "show", "job", "--oneliner"]:
            return (
                "JobId=417 JobName=smoke-nonce UserId=test-user(1234) Account=test-account QOS=normal "
                "JobState=PENDING Reason=JobHeldUser Partition=test-a100 Comment=smoke-nonce "
                "NumNodes=1 NumTasks=1 NumCPUs=2 ReqTRES=cpu=2,mem=8G,node=1,gres/gpu=1 "
                "TimeLimit=00:05:00 WorkDir=/campaign StdOut=/campaign/logs/417.out "
                "StdErr=/campaign/logs/417.err"
            )
        return "ClusterName = test-cluster"

    jobs = SubprocessSlurmScheduler(
        command=command,
        poll_seconds=1,
        reconciliation_timeout_seconds=3,
        monotonic=clock.monotonic,
        sleep=clock.sleep,
    ).find_by_nonce("test-user", "smoke-nonce")

    assert [job.job_id for job in jobs] == ["417"]
    assert clock.now == 1


def test_nonce_collision_checks_terminal_accounting_as_well_as_queue() -> None:
    calls: list[list[str]] = []

    def command(argv: list[str], stdin: bytes | None = None) -> str:
        calls.append(argv)
        if argv[0] == "squeue":
            return ""
        assert argv == [
            "sacct",
            "-X",
            "--noheader",
            "--parsable2",
            "--user=test-user",
            "--format=JobIDRaw,User,JobName%128",
        ]
        return "284|test-user|smoke-nonce\n284.batch|test-user|smoke-nonce"

    scheduler = SubprocessSlurmScheduler(command=command)

    assert scheduler.nonce_exists("test-user", "smoke-nonce") is True
    assert calls[0][0] == "squeue"
    assert calls[1][0] == "sacct"


def test_accounting_reads_one_exact_base_job_identity() -> None:
    def command(argv: list[str], stdin: bytes | None = None) -> str:
        assert argv[-1] == (
            "--format=JobIDRaw,Cluster,User,Account,Partition,QOS," "JobName%128,State,ExitCode,Elapsed"
        )
        return (
            "417|test-cluster|test-user|test-account|test-a100|normal|"
            "smoke-nonce|COMPLETED|0:0|00:00:03\n"
            "417.batch|test-cluster|test-user|test-account|test-a100|normal|"
            "batch|COMPLETED|0:0|00:00:03"
        )

    row = SubprocessSlurmScheduler(command=command).accounting("417")

    assert row is not None
    assert row.job_id == "417"
    assert row.cluster == "test-cluster"
    assert row.user == "test-user"
    assert row.job_name == "smoke-nonce"
    assert row.state == "COMPLETED"


def test_terminal_polls_exact_base_job_until_accounting_is_final() -> None:
    clock = Clock()
    rows = iter(
        (
            "417|RUNNING|0:0|00:00:02\n417.batch|RUNNING|0:0|00:00:02",
            "417|COMPLETED|0:0|00:00:03\n417.batch|COMPLETED|0:0|00:00:03",
        )
    )

    def command(argv: list[str], stdin: bytes | None = None) -> str:
        assert argv == [
            "sacct",
            "-X",
            "--noheader",
            "--parsable2",
            "--jobs=417",
            "--format=JobIDRaw,State,ExitCode,Elapsed",
        ]
        return next(rows)

    terminal = SubprocessSlurmScheduler(
        command=command,
        poll_seconds=1,
        terminal_timeout_seconds=5,
        monotonic=clock.monotonic,
        sleep=clock.sleep,
    ).terminal("417")

    assert terminal.job_id == "417"
    assert terminal.state == "COMPLETED"
    assert terminal.exit_code == "0:0"
    assert terminal.elapsed == "00:00:03"


def test_release_and_cancel_are_scoped_to_one_numeric_job_id() -> None:
    calls: list[list[str]] = []

    def command(argv: list[str], stdin: bytes | None = None) -> str:
        calls.append(argv)
        return ""

    scheduler = SubprocessSlurmScheduler(command=command)
    scheduler.release("417")
    scheduler.cancel("417")

    assert calls == [["scontrol", "release", "417"], ["scancel", "417"]]
