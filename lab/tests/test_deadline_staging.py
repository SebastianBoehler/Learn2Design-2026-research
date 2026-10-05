"""Execute the actual remote installer locally; never invoke SSH or Slurm."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

from lab.deadline_panel.launch import SOURCE
from lab.deadline_panel.staging import INSTALL
from lab.deadline_panel.start_guard import amended


def encoded(row):
    return json.dumps(row, sort_keys=True).encode()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def archive(root, keys, *, existing=True):
    root.mkdir(exist_ok=True)
    (root / 'source-manifest.json').write_bytes(encoded({'source_sha256': SOURCE}))
    members = {'request.json': encoded(dict(remote_root=str(root), source_sha256=SOURCE, keys=keys))}
    originals = {}
    for key in keys:
        directory = root / key
        task_id = 'test-' + key
        old_script = b'#!/usr/bin/env bash\nset -euo pipefail\nexec /bin/true\n'
        old_spec = dict(source_sha256=SOURCE, campaign_dir=str(directory), task_id=task_id,
                        script_sha256=sha(old_script))
        new_script = amended(old_script.decode(), old_spec).encode()
        registration = dict(original_spec_sha256=sha(encoded(old_spec)),
                            original_script_sha256=sha(old_script))
        assignment = encoded({'method': 'R' if key == 'arm-14' else 'S'})
        originals[key] = {'spec.json': encoded(old_spec), 'job.sbatch': old_script}
        if existing:
            control = directory / 'control'
            control.mkdir(parents=True)
            for name, data in originals[key].items():
                (control / name).write_bytes(data)
            (directory / 'assignment.json').write_bytes(assignment)
        for name, data in dict(**{'spec.json': encoded(dict(old_spec, script_sha256=sha(new_script))),
                                  'job.sbatch': new_script, 'registration.json': encoded(registration),
                                  'assignment.json': assignment}).items():
            members[key + '/' + name] = data
    staging = root / 'control-uploads'
    staging.mkdir()
    payload = staging / 'writing.zip'
    with zipfile.ZipFile(payload, 'w') as z:
        for name, data in members.items():
            z.writestr(name, data)
    fingerprint = sha(payload.read_bytes())
    payload.rename(staging / (fingerprint + '.zip'))
    return fingerprint, originals, members


def install(root, fingerprint):
    return subprocess.run([sys.executable, '-', str(root), fingerprint], input=INSTALL,
                          capture_output=True, text=True, timeout=10)


def files(root):
    return {str(path.relative_to(root)): path.read_bytes() for path in root.rglob('*') if path.is_file()}


def test_preserve_original_and_idempotent_registered_controls(tmp_path):
    fingerprint, originals, members = archive(tmp_path, ['arm-0', 'arm-1'])
    result = install(tmp_path, fingerprint)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)['status'] == 'verified'
    for key in originals:
        for name, data in originals[key].items():
            assert (tmp_path / key / 'proposed-control' / name).read_bytes() == data
        for name in ('spec.json', 'job.sbatch', 'registration.json'):
            assert (tmp_path / key / 'control' / name).read_bytes() == members[key + '/' + name]
        assert (tmp_path / key / 'logs').is_dir()
    before = files(tmp_path)
    again = install(tmp_path, fingerprint)
    assert again.returncode == 0, again.stderr
    assert files(tmp_path) == before


@pytest.mark.parametrize('marker', ['attempt.json', 'submission.json', 'identity.json', 'process.json', 'observer'])
def test_known_attempt_or_controller_refuses_all_amendments(tmp_path, marker):
    fingerprint, _, _ = archive(tmp_path, ['arm-0', 'arm-1'])
    path = (tmp_path / 'observer/test-arm-1/request.json' if marker == 'observer'
            else tmp_path / 'arm-1' / marker)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text('{}')
    before = files(tmp_path)
    result = install(tmp_path, fingerprint)
    assert result.returncode != 0
    assert files(tmp_path) == before  # Prevalidate all arms before changing even arm-0.


def test_creates_only_selected_w_arm14(tmp_path):
    fingerprint, _, members = archive(tmp_path, ['arm-14'], existing=False)
    result = install(tmp_path, fingerprint)
    assert result.returncode == 0, result.stderr
    assert (tmp_path / 'arm-14/assignment.json').read_bytes() == members['arm-14/assignment.json']
    assert (tmp_path / 'arm-14/control/job.sbatch').read_bytes() == members['arm-14/job.sbatch']
    assert (tmp_path / 'arm-14/logs').is_dir()


def test_missing_original_for_non_w_refused(tmp_path):
    fingerprint, _, _ = archive(tmp_path, ['arm-0'], existing=False)
    result = install(tmp_path, fingerprint)
    assert result.returncode != 0 and 'unexpected missing original control' in result.stderr
    assert not (tmp_path / 'arm-0').exists()


def test_archive_corruption_refused_before_install(tmp_path):
    fingerprint, _, _ = archive(tmp_path, ['arm-0'])
    path = tmp_path / 'control-uploads' / (fingerprint + '.zip')
    with path.open('ab') as stream:
        stream.write(b'corruption')
    before = files(tmp_path)
    assert install(tmp_path, fingerprint).returncode != 0
    assert files(tmp_path) == before
