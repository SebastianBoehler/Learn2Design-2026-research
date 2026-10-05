"""CPU analysis allocations retain exact identity without requesting GPUs."""
from dataclasses import replace

import pytest

from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.slurm_scheduler import SubprocessSlurmScheduler
from lab.tests.slurm_fixtures import slurm_spec


def test_cpu_spec_omits_gpu_request_in_both_submission_surfaces(tmp_path):
    spec = replace(slurm_spec(tmp_path, b'#!/bin/bash\n'), gpus=0)
    spec.validate()
    calls = []
    scheduler = SubprocessSlurmScheduler(command=lambda argv, stdin: calls.append(argv) or '417')
    scheduler.submit_held(spec, b'#!/bin/bash\n')
    assert not any(option.startswith('--gpus=') for option in calls[0])
    batch = render_smoke_batch(spec, remote_python='/work/python', remote_root=tmp_path)
    assert b'#SBATCH --gpus=' not in batch
    assert spec.identity('417')['gpus'] == 0


def test_negative_gpu_allocation_remains_invalid(tmp_path):
    with pytest.raises(ValueError, match='gpus'):
        replace(slurm_spec(tmp_path, b'#!/bin/bash\n'), gpus=-1).validate()


def test_scheduler_reads_cpu_only_tres_as_zero_gpu():
    def command(argv, stdin):
        if argv == ['scontrol', 'show', 'config']:
            return 'ClusterName = test-cluster'
        return ('JobId=417 JobName=cpu-nonce UserId=test-user(1234) Account=test-account '
                'QOS=normal JobState=PENDING Reason=JobHeldUser Partition=cpu-galvani '
                'Comment=cpu-nonce NumNodes=1 NumTasks=1 NumCPUs=2 '
                'ReqTRES=cpu=2,mem=8G,node=1,billing=2 TimeLimit=16:30:00 '
                'WorkDir=/work/campaign StdOut=/work/campaign/logs/417.out '
                'StdErr=/work/campaign/logs/417.err')
    row = SubprocessSlurmScheduler(command=command).inspect('417')
    assert (row.gpus, row.cpus, row.memory) == (0, 2, '8G')
