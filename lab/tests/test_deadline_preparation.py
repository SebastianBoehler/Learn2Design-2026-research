"""Offline script bounds, frozen sources and interruption behavior."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

from lab.deadline_panel.allocation import bounded, verify_source
from lab.deadline_panel.preparation import ROOT, render, render_selected, WORK
from lab.campaigns.slurm_spec import SlurmJobSpec


@pytest.mark.parametrize(('allocation', 'clock'), [(16200, '04:30:00'), (1800, '00:30:00')])
def test_render_uses_exact_identity_and_bounded_allocation(tmp_path, allocation, clock):
    case = dict(method='C', topology_seed=1276646315, optimizer_seed=928101,
                allocation_seconds=allocation, stop_seconds=600 if allocation == 1800 else 14400)
    spec = render(tmp_path / 'arm-0', WORK / 'deadline-test', 'deadline-test', 'a' * 64,
                  '/usr/bin/python3', 'arm-0', case)
    assert spec.time_limit == clock and spec.gpus == 1
    assert (spec.cluster, spec.user, spec.account, spec.partition, spec.qos) == (
        'galvani', 'gfh527', 'gehler', 'a100-galvani', 'normal')
    batch = (tmp_path / 'arm-0/job.sbatch').read_bytes()
    assert hashlib.sha256(batch).hexdigest() == spec.script_sha256
    assert b'--assignment-sha256' in batch and b'--no-requeue' in batch
    assert b'sbatch ' not in batch
    subprocess.run(['bash', '-n', str(tmp_path / 'arm-0/job.sbatch')], check=True)


def test_unresolved_w_cannot_be_rendered(tmp_path):
    with pytest.raises(ValueError, match='durable selection'):
        render(tmp_path / 'arm-14', WORK / 'deadline-test', 'deadline-test', 'a' * 64,
               '/usr/bin/python3', 'arm-14', {'method': 'W'})
    assert not (tmp_path / 'arm-14').exists()


def test_source_verification_detects_changed_member(tmp_path):
    (tmp_path / 'source.py').write_text('x = 1\n')
    files = {'source.py': hashlib.sha256((tmp_path / 'source.py').read_bytes()).hexdigest()}
    source = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    (tmp_path / 'source-manifest.json').write_text(json.dumps(dict(source_sha256=source, files=files)))
    assert verify_source(tmp_path) == source
    (tmp_path / 'source.py').write_text('x = 2\n')
    with pytest.raises(ValueError, match='executed source differs'):
        verify_source(tmp_path)


def test_timeout_interrupts_only_owned_child_and_reports_outcome(tmp_path):
    marker = tmp_path / 'interrupted'
    program = ('import signal,time,pathlib,sys\n'
               'def end(*args):\n'
               ' pathlib.Path(sys.argv[1]).write_text("retained")\n'
               ' raise SystemExit(7)\n'
               'signal.signal(signal.SIGINT,end)\n'
               'time.sleep(10)\n')
    code, timed_out = bounded([sys.executable, '-c', program, str(marker)], .5)
    assert timed_out and code == 7 and marker.read_text() == 'retained'


def test_selected_arm_requires_all_six_raw_receipts(tmp_path):
    (tmp_path / 'proposal.json').write_text(json.dumps({'source_sha256': 'a' * 64}))
    (tmp_path / 'plan.json').write_text('{}')
    with pytest.raises(FileNotFoundError):
        render_selected(tmp_path, tmp_path / 'missing')
    assert not (tmp_path / 'selection.json').exists()
    assert not (tmp_path / 'arm-14').exists()
