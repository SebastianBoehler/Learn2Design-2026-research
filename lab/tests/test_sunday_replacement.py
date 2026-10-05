"""Approved replacement scope and fresh serial dependency are fail-closed."""
import json
from pathlib import Path

import pytest

from lab import sunday_replacement as driver
from lab.sunday_power.plan import prepare


def fixture(tmp_path, monkeypatch):
    monkeypatch.setattr(driver, 'LOCAL', tmp_path)
    source = 'a' * 64
    plan = dict(name='sunday-power-replacement-test', source=source, archive_sha256='b'*64,
        local_root=str(tmp_path), remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/sunday-power-replacement-test',
        replaces=driver.REPLACES, logical_indices=[2, 6], maximum_concurrency=1,
        maximum_campaign_concurrency=4, exclude_node='galvani-cn205',
        full_scored_seconds_each=14400, methods=['A', 'A'], cases=[2, 0], no_automatic_retry=True)
    (tmp_path / 'plan.json').write_text(json.dumps(plan))
    approval = dict(approved=True, source=source, logical_indices=[2, 6],
        replaces=driver.REPLACES, plan_sha256=driver.digest(tmp_path / 'plan.json'))
    original = dict(source=source, jobs=driver.REPLACES)
    prep = dict(source=source, archive_sha256='b'*64)
    return plan, approval, original, prep


@pytest.mark.parametrize('change', ['unapproved', 'wrong_source', 'extra_arm', 'scored_horizon', 'concurrency'])
def test_authorization_scope_rejects_drift(tmp_path, monkeypatch, change):
    plan, approval, original, prep = fixture(tmp_path, monkeypatch)
    driver.gate(plan, approval, original, prep)
    if change == 'unapproved':
        approval['approved'] = False
    elif change == 'wrong_source':
        approval['source'] = 'c'*64
    elif change == 'extra_arm':
        plan['logical_indices'] = [2, 6, 7]
    elif change == 'scored_horizon':
        plan['full_scored_seconds_each'] = 600
    else:
        plan['maximum_concurrency'] = 2
    with pytest.raises(ValueError):
        driver.gate(plan, approval, original, prep)


def test_real_specs_preserve_exclusion_and_fresh_afterok(tmp_path, monkeypatch):
    from dataclasses import replace
    plan, _, _, _ = fixture(tmp_path, monkeypatch)
    row = dict(plan, jobs={})
    for index in (2, 6):
        target = tmp_path / f'arm-{index}' / 'control'
        spec = prepare(target, Path(plan['remote_root']), plan['name']+f'-arm-{index}',
                       plan['source'], '/python', index)
        script = target / 'job.sbatch'
        script.write_text(script.read_text().replace('set -euo pipefail',
            '#SBATCH --exclude=galvani-cn205\nset -euo pipefail'))
        spec = replace(spec, script_sha256=driver.digest(script))
        (target / 'spec.json').write_text(json.dumps(spec.as_dict()))
    monkeypatch.setattr(driver, 'reserve', lambda row: None)
    submitted = []

    def submit(local, remote, spec):
        job = '4002' if local.name == 'arm-2' else '4006'
        submitted.append(local.name)
        return dict(job_id=job, cluster=spec.cluster, user=spec.user,
                    account=spec.account, job_name=spec.job_name)

    monkeypatch.setattr(driver, 'submit', submit)
    result = driver.dispatch(row)
    assert submitted == ['arm-2', 'arm-6']
    assert result['jobs'] == {'arm-2': '4002', 'arm-6': '4006'}
    first = (tmp_path/'arm-2/control/job.sbatch').read_text()
    second = (tmp_path/'arm-6/control/job.sbatch').read_text()
    assert '--dependency=' not in first
    assert '#SBATCH --dependency=afterok:4002' in second
    assert '#SBATCH --exclude=galvani-cn205' in first and '#SBATCH --exclude=galvani-cn205' in second
    assert json.loads((tmp_path/'deployment.json').read_text())['jobs'] == result['jobs']
