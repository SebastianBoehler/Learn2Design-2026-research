"""Subprocess adapter for an on-cluster Slurm control plane."""

from __future__ import annotations

from collections.abc import Callable
import re
import subprocess
import time

from .slurm_errors import SlurmJobNotFound, SubmissionAcknowledgementLost
from .slurm_job_validation import state_is_terminal
from .slurm_spec import SlurmAccounting, SlurmJob, SlurmJobSpec, SlurmTerminal

Command = Callable[[list[str], bytes | None], str]
_SAFE_IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")


def _fixed_count(value: str, field: str) -> int:
    parts = value.split("-")
    try:
        counts = [int(part) for part in parts]
    except ValueError as error:
        raise RuntimeError(f"scontrol {field} is not numeric") from error
    if not counts or any(count != counts[0] for count in counts):
        raise RuntimeError(f"scontrol {field} is not a fixed request")
    return counts[0]


def _command(argv: list[str], stdin: bytes | None = None) -> str:
    try:
        completed = subprocess.run(
            argv,
            input=stdin,
            capture_output=True,
            check=True,
            timeout=60,
        )
    except subprocess.TimeoutExpired as error:
        if argv and argv[0] == "sbatch":
            raise SubmissionAcknowledgementLost("sbatch response timed out") from error
        raise RuntimeError(f"Slurm command timed out: {argv[0]}") from error
    except (subprocess.CalledProcessError, OSError) as error:
        detail = getattr(error, "stderr", b"") or getattr(error, "stdout", b"") or str(error).encode()
        raise RuntimeError(detail.decode(errors="replace").strip()) from error
    return completed.stdout.decode().strip()


class SubprocessSlurmScheduler:
    def __init__(
        self,
        *,
        command: Command = _command,
        poll_seconds: float = 5,
        terminal_timeout_seconds: float = 18_600,
        reconciliation_timeout_seconds: float = 30,
        monotonic: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        if poll_seconds <= 0 or terminal_timeout_seconds <= 0 or reconciliation_timeout_seconds <= 0:
            raise ValueError("Slurm polling intervals must be positive")
        self._command = command
        self._poll_seconds = poll_seconds
        self._terminal_timeout_seconds = terminal_timeout_seconds
        self._reconciliation_timeout_seconds = reconciliation_timeout_seconds
        self._monotonic = monotonic
        self._sleep = sleep

    def live_cluster(self) -> str:
        output = self._command(["scontrol", "show", "config"], None)
        match = re.search(r"^ClusterName\s*=\s*(\S+)$", output, re.MULTILINE)
        if match is None:
            raise RuntimeError("scontrol did not report ClusterName")
        return match.group(1)

    def live_user(self) -> str:
        user = self._command(["id", "-un"], None)
        if _SAFE_IDENTIFIER.fullmatch(user) is None:
            raise RuntimeError("id did not report a safe user identity")
        return user

    def inspect(self, job_id: str) -> SlurmJob:
        if not job_id.isdigit():
            raise ValueError("job_id must be numeric")
        try:
            output = self._command(["scontrol", "show", "job", "--oneliner", job_id], None)
        except RuntimeError as error:
            if "invalid job id specified" in str(error).lower():
                raise SlurmJobNotFound(f"Slurm job is no longer visible to scontrol: {job_id}") from error
            raise
        fields = dict(re.findall(r"(?:^|\s)([A-Za-z][A-Za-z0-9]*)=([^\s]*)", output))
        required = (
            "JobId",
            "JobName",
            "UserId",
            "Account",
            "Partition",
            "QOS",
            "Comment",
            "JobState",
            "Reason",
            "NumNodes",
            "NumTasks",
            "NumCPUs",
            "ReqTRES",
            "TimeLimit",
            "WorkDir",
            "StdOut",
            "StdErr",
        )
        if any(not fields.get(name) for name in required):
            raise RuntimeError("scontrol job identity is incomplete")
        tres = dict(item.split("=", 1) for item in fields["ReqTRES"].split(",") if "=" in item)
        if not tres.get("mem"):
            raise RuntimeError("scontrol job resource identity is incomplete")
        return SlurmJob(
            job_id=fields["JobId"],
            job_name=fields["JobName"],
            cluster=self.live_cluster(),
            user=fields["UserId"].split("(", 1)[0],
            account=fields["Account"],
            partition=fields["Partition"],
            qos=fields["QOS"],
            comment=fields["Comment"],
            state=fields["JobState"],
            held=fields["JobState"] == "PENDING" and fields["Reason"].startswith("JobHeld"),
            nodes=_fixed_count(fields["NumNodes"], "NumNodes"),
            tasks=int(fields["NumTasks"]),
            cpus=int(fields["NumCPUs"]),
            gpus=int(tres.get("gres/gpu", "0")),
            memory=tres["mem"],
            time_limit=fields["TimeLimit"],
            stdout_path=fields["StdOut"],
            stderr_path=fields["StdErr"],
            work_dir=fields["WorkDir"],
        )

    def find_by_nonce(self, user: str, nonce: str) -> tuple[SlurmJob, ...]:
        deadline = self._monotonic() + self._reconciliation_timeout_seconds
        while True:
            output = self._command(
                [
                    "squeue",
                    "--noheader",
                    "--user",
                    user,
                    "--format=%i|%u|%a|%P|%q|%k|%T|%r",
                ],
                None,
            )
            matches = []
            for line in output.splitlines():
                fields = line.split("|")
                if len(fields) != 8:
                    raise RuntimeError("squeue emitted an invalid identity row")
                job_id, row_user, _account, _partition, _qos, comment, _state, _reason = fields
                if row_user == user and comment == nonce:
                    matches.append(self.inspect(job_id))
            if matches or self._monotonic() >= deadline:
                return tuple(matches)
            self._sleep(min(self._poll_seconds, deadline - self._monotonic()))

    def nonce_exists(self, user: str, nonce: str) -> bool:
        active = self._command(
            ["squeue", "--noheader", "--user", user, "--format=%i|%u|%k"],
            None,
        )
        for line in active.splitlines():
            fields = line.split("|")
            if len(fields) != 3:
                raise RuntimeError("squeue emitted an invalid nonce row")
            if fields[1:] == [user, nonce]:
                return True
        historical = self._command(
            [
                "sacct",
                "-X",
                "--noheader",
                "--parsable2",
                f"--user={user}",
                "--format=JobIDRaw,User,JobName%128",
            ],
            None,
        )
        for line in historical.splitlines():
            fields = line.split("|")
            if len(fields) != 3:
                raise RuntimeError("sacct emitted an invalid nonce row")
            if fields[1:] == [user, nonce]:
                return True
        return False

    def accounting(self, job_id: str) -> SlurmAccounting | None:
        """Read one exact base-job accounting row without polling."""
        if not job_id.isdigit():
            raise ValueError("job_id must be numeric")
        output = self._command(
            [
                "sacct",
                "-X",
                "--noheader",
                "--parsable2",
                f"--jobs={job_id}",
                "--format=JobIDRaw,Cluster,User,Account,Partition,QOS,JobName%128,State,ExitCode,Elapsed",
            ],
            None,
        )
        matches: list[SlurmAccounting] = []
        for line in output.splitlines():
            fields = line.split("|")
            if len(fields) != 10:
                raise RuntimeError("sacct emitted an invalid exact accounting row")
            if fields[0] != job_id:
                continue
            matches.append(
                SlurmAccounting(
                    job_id=fields[0],
                    cluster=fields[1],
                    user=fields[2],
                    account=fields[3],
                    partition=fields[4],
                    qos=fields[5],
                    job_name=fields[6],
                    state=fields[7].rstrip("+"),
                    exit_code=fields[8],
                    elapsed=fields[9],
                )
            )
        if len(matches) > 1:
            raise RuntimeError("sacct returned multiple exact base-job rows")
        return matches[0] if matches else None

    def terminal(self, job_id: str) -> SlurmTerminal:
        if not job_id.isdigit():
            raise ValueError("job_id must be numeric")
        deadline = self._monotonic() + self._terminal_timeout_seconds
        while self._monotonic() < deadline:
            output = self._command(
                [
                    "sacct",
                    "-X",
                    "--noheader",
                    "--parsable2",
                    f"--jobs={job_id}",
                    "--format=JobIDRaw,State,ExitCode,Elapsed",
                ],
                None,
            )
            for line in output.splitlines():
                fields = line.split("|")
                if len(fields) != 4 or fields[0] != job_id:
                    continue
                state = fields[1].rstrip("+")
                if state_is_terminal(state):
                    return SlurmTerminal(job_id=job_id, state=state, exit_code=fields[2], elapsed=fields[3])
            self._sleep(self._poll_seconds)
        raise TimeoutError(f"Slurm terminal accounting deadline exceeded: {job_id}")

    def release(self, job_id: str) -> None:
        if not job_id.isdigit():
            raise ValueError("job_id must be numeric")
        self._command(["scontrol", "release", job_id], None)

    def cancel(self, job_id: str) -> None:
        if not job_id.isdigit():
            raise ValueError("job_id must be numeric")
        self._command(["scancel", job_id], None)

    def submit_held(self, spec: SlurmJobSpec, batch: bytes) -> str:
        output = self._command(
            [
                "sbatch",
                "--hold",
                "--parsable",
                f"--job-name={spec.job_name}",
                f"--account={spec.account}",
                f"--partition={spec.partition}",
                f"--qos={spec.qos}",
                f"--comment={spec.submission_nonce}",
                f"--nodes={spec.nodes}",
                f"--ntasks={spec.tasks}",
                *([f"--gpus={spec.gpus}"] if spec.gpus else []),
                f"--cpus-per-task={spec.cpus}",
                f"--mem={spec.memory}",
                f"--time={spec.time_limit}",
                f"--output={spec.stdout_path}",
                f"--error={spec.stderr_path}",
                f"--chdir={spec.campaign_dir}",
            ],
            batch,
        )
        job_id, separator, cluster = output.partition(";")
        if not job_id.isdigit() or (separator and cluster != spec.cluster):
            raise SubmissionAcknowledgementLost("sbatch returned an invalid job identity")
        return job_id
