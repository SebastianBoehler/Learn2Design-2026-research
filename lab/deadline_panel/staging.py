"""Install registered start guards without changing frozen scientific source."""
import argparse
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import zipfile

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_remote_tasks import SSH_OPTIONS
from .launch import SOURCE, read
from .start_guard import prepare, validate


INSTALL = r'''
from pathlib import Path
import hashlib, json, os, sys, zipfile
os.umask(0o077)
root, fingerprint = Path(sys.argv[1]), sys.argv[2]
archive = root / 'control-uploads' / (fingerprint + '.zip')
assert hashlib.sha256(archive.read_bytes()).hexdigest() == fingerprint
with zipfile.ZipFile(archive) as z:
    request = json.loads(z.read('request.json'))
    assert request['remote_root'] == str(root)
    assert request['source_sha256'] == json.loads((root/'source-manifest.json').read_text())['source_sha256']
    pending = []
    for key in request['keys']:
        assert key.startswith('arm-') and key[4:].isdigit() and 0 <= int(key[4:]) < 15
        files = {name: z.read(key+'/'+name) for name in ('spec.json','job.sbatch','registration.json','assignment.json')}
        spec, registration = json.loads(files['spec.json']), json.loads(files['registration.json'])
        assert spec['source_sha256'] == request['source_sha256']
        assert spec['campaign_dir'] == str(root/key)
        assert hashlib.sha256(files['job.sbatch']).hexdigest() == spec['script_sha256']
        directory = root/key
        control = directory/'control'
        if control.exists() and all((control/n).exists() and (control/n).read_bytes() == files[n]
                for n in ('spec.json','job.sbatch','registration.json')):
            assert (directory/'assignment.json').read_bytes() == files['assignment.json']
            continue
        assert not (root/'observer'/spec['task_id']/'request.json').exists(), 'controller already exists'
        assert not any((directory/n).exists() for n in ('attempt.json','submission.json','identity.json','process.json'))
        if control.exists():
            assert hashlib.sha256((control/'spec.json').read_bytes()).hexdigest() == registration['original_spec_sha256']
            assert hashlib.sha256((control/'job.sbatch').read_bytes()).hexdigest() == registration['original_script_sha256']
            assert not (directory/'proposed-control').exists()
        else:
            assert key == 'arm-14' and not directory.exists(), 'unexpected missing original control'
        if (directory/'assignment.json').exists():
            assert (directory/'assignment.json').read_bytes() == files['assignment.json']
        pending.append((directory, files))
    for directory, files in pending:
        directory.mkdir(mode=0o700, exist_ok=True)
        (directory/'logs').mkdir(mode=0o700, exist_ok=True)
        temporary = directory/'control-new'
        temporary.mkdir(mode=0o700)
        for name in ('spec.json','job.sbatch','registration.json'):
            with (temporary/name).open('xb') as stream:
                stream.write(files[name]); stream.flush(); os.fsync(stream.fileno())
        if not (directory/'assignment.json').exists():
            with (directory/'assignment.json').open('xb') as stream:
                stream.write(files['assignment.json']); stream.flush(); os.fsync(stream.fileno())
        if (directory/'control').exists():
            (directory/'control').rename(directory/'proposed-control')
        temporary.rename(directory/'control')
    for key in request['keys']:
        for name in ('spec.json','job.sbatch','registration.json'):
            assert (root/key/'control'/name).read_bytes() == z.read(key+'/'+name)
    print(json.dumps(dict(status='verified', archive_sha256=fingerprint, **request)))
'''


def upload(prepared, keys):
    proposal, authority = read(prepared / 'proposal.json'), read(prepared / 'authorization.json')
    if not authority.get('authorized') or authority['source_sha256'] != SOURCE:
        raise ValueError('exact campaign authorization missing')
    if proposal['source_sha256'] != SOURCE or read(prepared / 'uploaded.json')['source_sha256'] != SOURCE:
        raise ValueError('frozen source upload differs')
    request = dict(remote_root=proposal['remote_root'], source_sha256=SOURCE, keys=keys)
    members = {'request.json': json.dumps(request, sort_keys=True).encode()}
    for key in keys:
        directory = prepare(prepared, key)
        validate(prepared, key)
        for name in ('spec.json', 'job.sbatch', 'registration.json'):
            members[key + '/' + name] = (directory / name).read_bytes()
        members[key + '/assignment.json'] = (prepared / key / 'assignment.json').read_bytes()
    identity = hashlib.sha256(b''.join(name.encode() + members[name] for name in sorted(members))).hexdigest()
    directory = prepared / 'execution/control-uploads' / identity
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    archive = directory / 'payload.zip'
    if not archive.exists():
        with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED) as z:
            for name, content in members.items():
                z.writestr(name, content)
    with zipfile.ZipFile(archive) as z:
        if set(z.namelist()) != set(members) or any(z.read(n) != b for n, b in members.items()):
            raise ValueError('existing control upload bytes differ')
    fingerprint = hashlib.sha256(archive.read_bytes()).hexdigest()
    remote = proposal['remote_root']
    ssh = ['ssh', *SSH_OPTIONS, 'mlcloud-galvani']
    subprocess.run([*ssh, 'set -euo pipefail; umask 077; mkdir -p ' + shlex.quote(remote + '/control-uploads')],
                   check=True, timeout=60)
    subprocess.run(['rsync', '-rt', '--timeout=60', '-e', shlex.join(['ssh', *SSH_OPTIONS]),
                    str(archive), f'mlcloud-galvani:{remote}/control-uploads/{fingerprint}.zip'],
                   check=True, timeout=120)
    command = shlex.join(['/usr/bin/python3', '-', remote, fingerprint])
    result = subprocess.run([*ssh, 'set -euo pipefail; umask 077; ' + command], input=INSTALL,
                            check=True, capture_output=True, text=True, timeout=120)
    row = json.loads(result.stdout)
    if row != dict(status='verified', archive_sha256=fingerprint, **request):
        raise ValueError('remote control upload readback differs')
    receipt = directory / 'receipt.json'
    if receipt.exists():
        if read(receipt) != row:
            raise ValueError('existing upload receipt differs')
    else:
        frozen(receipt, row)
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', type=Path, required=True)
    parser.add_argument('--keys', nargs='+', required=True)
    args = parser.parse_args()
    print(json.dumps(upload(args.prepared.resolve(), args.keys), indent=2))
