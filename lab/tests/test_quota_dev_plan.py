"""Freeze the Q development dependency and resource shape without Slurm calls."""
from pathlib import Path

from lab.reset_age.transport import dependent_plan
from lab.proposal_followup.deploy import prior as predecessor
from lab.quota_dev.deploy import validate_plan
from lab.quota_dev.plan import prepare, smoke_plan
from lab.quota_dev.protocol import assignment


def test_three_quota_arms_share_one_pilot_gate(tmp_path):
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/quota-dev-test')
    source = 'a'*64
    pilot = dict(job_id='2912339', cluster='galvani', user='gfh527',
                 account='gehler', job_name='next-search-pilot')
    for index in range(3):
        assert assignment(index)['topology_seed'] == (423, 425, 426)[index]
        key = f'smoke-{index}'
        target = tmp_path/key/'control'
        smoke = smoke_plan(target, task_id=key, submission_nonce=key,
            cluster='galvani', user='gfh527', account='gehler',
            partition='a100-galvani', qos='normal',
            remote_campaign=remote/key, remote_root=remote/'repo',
            remote_python='/usr/bin/python3', source_sha256=source)
        smoke = dependent_plan(target, smoke, predecessor(pilot))
        validate_plan(target, smoke, source, pilot, True)
        assert '#SBATCH --no-requeue' in (target/'job.sbatch').read_text()
        parent = dict(job_id=str(3000000+index), cluster='galvani',
                      user='gfh527', account='gehler', job_name=key)
        target = tmp_path/f'lane-{index}'/'control'
        science = prepare(target, remote, f'lane-{index}', source,
                          '/usr/bin/python3', index)
        science = dependent_plan(target, science, predecessor(parent))
        validate_plan(target, science, source, parent, False)
        assert '#SBATCH --no-requeue' in (target/'job.sbatch').read_text()
