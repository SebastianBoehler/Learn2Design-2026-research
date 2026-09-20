"""Freeze exact source bytes locally and verify the same manifest after transfer."""
import hashlib
from io import BytesIO
import json
import shlex
import tarfile
from lab.public_reference.identity import ROOT, source_paths, require_source
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
from .transport import ssh, send


def freeze(local, source):
    paths = source_paths()
    contents = {p:p.read_bytes() for p in set(paths)|{ROOT/'lab/__init__.py'}}
    digest = hashlib.sha256()
    for path in paths:
        digest.update(path.relative_to(ROOT).as_posix().encode()+b'\0'+contents[path]+b'\0')
    if digest.hexdigest() != source:
        raise ValueError('source changed during confirmation freeze')
    manifest = {}
    with tarfile.open(local/'source.tar.gz','x:gz') as archive:
        for path,blob in sorted(contents.items()):
            name = path.relative_to(ROOT).as_posix()
            member = tarfile.TarInfo(name);member.size=len(blob);member.mode=0o600
            archive.addfile(member,BytesIO(blob))
            manifest[name] = hashlib.sha256(blob).hexdigest()
    save(local/'source-manifest.json',manifest)
    require_source(source)
    return hashlib.sha256((local/'source.tar.gz').read_bytes()).hexdigest()


def preflight(local):
    result = ssh('set -euo pipefail; test "$(id -un)" = gfh527; '
        'LIVE_CLUSTER=$(scontrol show config | awk -F= '\
        "'/^ClusterName/{gsub(/ /,\"\",$2); print $2}'); "
        'test "$LIVE_CLUSTER" = galvani; command -v timeout; '
        'sacctmgr show associations user=gfh527 format=Cluster,Account,User,Partition,QOS; '
        'scontrol show partition a100-galvani; sinfo -p a100-galvani; '
        'sshare -A gehler -u gfh527 -l; squeue -u gfh527')
    (local/'preflight.txt').write_bytes(result)


def upload(local, remote, source):
    directories = ['repo']+[f'{lane}/{kind}/{part}' for lane in ('a','b')
                           for kind in ('smoke','science') for part in ('control','logs')]
    ssh('set -euo pipefail; umask 077; mkdir '+shlex.quote(str(remote))+'; mkdir -p '
        +shlex.join([str(remote/name) for name in directories]))
    for name in ('source.tar.gz','source-manifest.json'):
        send(local/name,remote/name)
    code = '''from pathlib import Path
import tarfile,json,hashlib,sys
r=Path(%r)
with tarfile.open(r/'source.tar.gz') as archive:archive.extractall(r/'repo',filter='data')
for name,digest in json.loads((r/'source-manifest.json').read_text()).items():
    assert hashlib.sha256((r/'repo'/name).read_bytes()).hexdigest()==digest
sys.path.insert(0,str(r/'repo'))
from lab.public_reference.identity import require_source
require_source(%r)
''' % (str(remote),source)
    ssh('/usr/bin/python3 -c '+shlex.quote(code))
