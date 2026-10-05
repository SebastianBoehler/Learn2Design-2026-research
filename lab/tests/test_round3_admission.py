"""Controller-created output directories must preserve one-use driver admission."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import hashlib
from pathlib import Path
import sys
import threading
from types import SimpleNamespace

import pytest

from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.slurm_job_validation import validate_inputs
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.round3_campaign import driver
from lab.tests.test_round3_driver import Clock, Runner, campaign, run


@pytest.fixture
def admitted(campaign):
    root, _, source = campaign
    spec = SlurmJobSpec(task_id='round3-admission-test', experiment=driver.CAMPAIGN,
        submission_nonce='round3-admission-test', job_name='round3-admission-test',
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani',
        qos='normal', campaign_dir=root, stdout_path=root / 'logs/%j.out',
        stderr_path=root / 'logs/%j.err', result_path=root / 'driver/complete.json',
        source_sha256=source, script_sha256='0' * 64, nodes=1, tasks=3, gpus=3,
        cpus=4, memory='96G', time_limit='09:45:00', controller_timeout_seconds=86400)
    batch = render_smoke_batch(spec, remote_python=sys.executable, remote_root=root / 'repo')
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
    scheduler = SimpleNamespace(live_cluster=lambda: 'galvani', live_user=lambda: 'gfh527')
    validate_inputs(scheduler, spec, batch, root / 'controller')
    assert (root / 'driver').is_dir() and not list((root / 'driver').iterdir())
    return campaign


def evidence(root):
    return {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}


def test_controller_prepared_directory_allows_exactly_one_driver_start(admitted):
    root, _, _ = admitted
    frozen = driver.verify_source(root)
    clock = Clock()
    runner = Runner(admitted, clock)
    run(admitted, clock, runner)
    assert len(runner.calls) == 6 and (root / 'driver/complete.json').is_file()
    before = evidence(root)
    with pytest.raises(FileExistsError):
        run(admitted, clock, runner)
    assert len(runner.calls) == 6 and evidence(root) == before
    assert driver.verify_source(root) == frozen


@pytest.mark.parametrize('name', ['started.json', '.started.json.1.tmp', 'mechanics-S.out'])
def test_existing_driver_evidence_refuses_admission_without_mutation(admitted, name):
    root, _, _ = admitted
    (root / 'driver' / name).write_bytes(b'preserved prior attempt\n')
    before = evidence(root)
    clock = Clock()
    runner = Runner(admitted, clock)
    with pytest.raises(FileExistsError):
        run(admitted, clock, runner)
    assert not runner.calls and evidence(root) == before


def test_concurrent_admission_has_one_atomic_marker_winner(admitted, monkeypatch):
    barrier = threading.Barrier(2)
    save = driver.save

    def concurrent_save(path, row):
        if Path(path).name == 'started.json':
            barrier.wait(timeout=5)
        return save(path, row)

    monkeypatch.setattr(driver, 'save', concurrent_save)

    def attempt():
        clock = Clock()
        runner = Runner(admitted, clock)
        try:
            run(admitted, clock, runner)
            return 'completed', len(runner.calls)
        except FileExistsError:
            return 'refused', len(runner.calls)

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(lambda _: attempt(), range(2)))
    assert sorted(outcomes) == [('completed', 6), ('refused', 0)]
    assert (admitted[0] / 'driver/started.json').is_file()
    assert (admitted[0] / 'driver/complete.json').is_file()
