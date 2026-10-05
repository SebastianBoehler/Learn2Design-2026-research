"""Resource, assignment and durable deployment boundaries for the approved plan."""
from copy import deepcopy
from dataclasses import replace
import hashlib
from pathlib import Path

import pytest

from lab.final_round_campaign import deployment as d
from lab.final_round_campaign.package import N_SHA256, entry_text, frozen_members
from lab.final_round_campaign.preparation import build_plan


@pytest.fixture
def plan():
    return build_plan({m:dict(zip_sha256=N_SHA256 if m == 'N' else m.encode().hex().ljust(64,'0'))
                       for m in d.METHODS})


def test_allocation_and_sealed_repetition(plan):
    d.validate_plan(plan)
    assert 240 + 4*d.LANE_SECONDS == d.ALLOCATION_SECONDS == 76.4*3600
    sequence = plan['lanes']['R2']['sequence']
    science = [plan['assignments'][s] for s in sequence if not plan['assignments'][s]['qualification']]
    assert [(r['method'],r['case'],r['optimizer_seed']) for r in science] == [
        ('N','J1',201002),('SG','J1',201002),('SG','J2',201003),('N','J2',201003)]
    assert sum(r['stop_seconds'] for r in plan['assignments'].values() if not r['qualification']) == 16*14400


@pytest.mark.parametrize('change', [
    lambda p:p['resources'].update(max_concurrent_gpus=5),
    lambda p:p['resources'].update(max_allocated_gpu_seconds=288000),
    lambda p:p['assignments']['J2-N'].update(stop_seconds=7200),
    lambda p:p['assignments']['J2-SG'].update(optimizer_seed=101006),
    lambda p:p['assignments']['J1-SG-r2'].update(method='B'),
    lambda p:p['assignments']['J2-B'].update(topology_seed=1),
    lambda p:p['schedule'].update(allocation_latest_start='2026-10-01T12:00:00+00:00'),
    lambda p:p['authority'].update(launch_authorized=False),
    lambda p:p['authority'].update(submission_upload_authorized=True),
    lambda p:p['packages'].update(N='0'*64),
    lambda p:p['lanes']['B']['sequence'].append('J1-N'),
])
def test_modified_scope_denied(plan,change):
    changed = deepcopy(plan)
    change(changed)
    with pytest.raises(ValueError):
        d.validate_plan(changed)


@pytest.mark.parametrize('kind',d.KINDS)
def test_batch_fixed_horizon_and_identity(plan,kind):
    draft = d.draft(kind,'1'*64,plan)
    script = d.render_batch(draft,kind,plan)
    spec = replace(draft,script_sha256=hashlib.sha256(script).hexdigest())
    spec.validate()
    text = script.decode()
    assert '#SBATCH --no-requeue' in text
    assert 'unset XLA_PYTHON_CLIENT_PREALLOCATE' in text
    assert '--time-min' not in text and 'ssh' not in text
    if kind == 'manager':
        assert '#SBATCH --cpus-per-task=1' in text
        assert '#SBATCH --mem=4G' in text
        assert '#SBATCH --gpus=' not in text
        assert '#SBATCH --time=24:00:00' in text
        assert 'manager.py' in text
        assert '#SBATCH --deadline=' not in text
    elif kind == 'infra':
        assert '#SBATCH --cpus-per-task=4' in text
        assert '#SBATCH --mem=32G' in text
        assert '#SBATCH --time=00:04:00' in text
    else:
        assert '#SBATCH --cpus-per-task=4' in text
        assert '#SBATCH --mem=32G' in text
        assert '#SBATCH --time=19:05:00' in text
        assert '#SBATCH --deadline=2026-10-02T09:00:00' in text
        assert '--lane '+kind in text


def test_exact_N_and_explicit_fork_entry():
    data,members,identity = frozen_members()
    assert hashlib.sha256(data).hexdigest() == N_SHA256
    assert identity['method'] == 'N'
    for method in ('SG','B'):
        text = entry_text(method,members['submission.py']).decode()
        compile(text,'submission.py','exec')
        assert 'mechanism_failures' in text
        assert "METHOD = '"+method+"'" in text
        assert 'probe_allocation.variants' not in text
