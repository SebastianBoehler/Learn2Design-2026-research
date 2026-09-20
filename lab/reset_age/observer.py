"""Reconnect to one immutable controller task; never create a replacement job."""
import json
import sys
from pathlib import Path
from lab.campaigns.remote_tasks import RemoteTaskSpec
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.campaigns.mlcloud_remote_tasks import MlcloudRemoteTaskClient
from lab.campaigns.mlcloud_resilient_tasks import run_resilient_task
from lab.campaigns.mlcloud_smoke_run import validate_outcome


def main():
    local, remote = map(Path, sys.argv[1:])
    spec = SlurmJobSpec.from_dict(json.loads((local/'control/spec.json').read_text()))
    task = RemoteTaskSpec.from_dict(json.loads((local/'remote-task.json').read_text()))
    client = MlcloudRemoteTaskClient(ssh_alias='mlcloud-galvani', expected_cluster='galvani',
        expected_user='gfh527', remote_python='/usr/bin/python3', remote_root=str(remote/'repo'),
        task_root=str(remote/'observer'), local_result=local/'outcome.json')
    result = run_resilient_task(client,task,validate=lambda row:validate_outcome(row,spec),
                                poll_seconds=30,recovery_seconds=300)
    print(result,flush=True)


if __name__ == '__main__':
    main()
