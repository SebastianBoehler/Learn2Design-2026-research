"""Read-only capture of the one authorized EXP092 Galvani lane; never submits jobs."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
from .measured_data import build

NAME = 'exp092-top378-20260906-133902-52cb000f'
REMOTE = '/mnt/lustre/work/gehler/gfh527/learn2design/' + NAME
SOURCE = '52cb000ff7339b2e5531d1ebff955a2b89076f7c059c5c30b5eb7e3327f28475'
JOB = '2851456'


def ssh(command):
    return subprocess.check_output(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=15',
                                    'mlcloud-galvani', command], timeout=45, text=True)


def refresh(canonical):
    owner = ssh('id -un').strip()
    accounting = ssh('sacct -X -n -P -j 2851456 --format=JobID,User,Account,Cluster,State,Start,End,Elapsed')
    rows = [line.split('|') for line in accounting.splitlines() if line.startswith(JOB+'|')]
    if owner != 'gfh527' or len(rows) != 1 or rows[0][1:4] != ['gfh527', 'gehler', 'galvani']:
        raise ValueError('exact scheduler identity mismatch')
    files = ['runtime_probe.json', 'probe_process_gate.json']
    files += [f'raw/{m}-result{s}.json' for m in ('control', 'rank14', 'rank4')
              for s in ('', '.probe', '.progress')]
    # Each read captures atomic persisted bytes; hash and content travel together.
    code = ("from pathlib import Path;import hashlib,json; "
            f"root=Path({(REMOTE+'/science')!r}); names={files!r}; "
            "rows={};\nfor name in names:\n p=root/name\n if p.is_file():\n"
            "  b=p.read_bytes();rows[name]={'sha256':hashlib.sha256(b).hexdigest(),'text':b.decode()}\n"
            "print(json.dumps(rows))")
    packets = json.loads(ssh('python3 -c ' + shlex.quote(code)))
    root = canonical/'run_data/exp092'/NAME
    hashes = {}
    for name, packet in packets.items():
        data = packet['text'].encode()
        if hashlib.sha256(data).hexdigest() != packet['sha256']:
            raise ValueError('remote/local bytes differ')
        row = json.loads(data)
        if 'source' in row and row['source'] != SOURCE:
            raise ValueError('captured source mismatch')
        target = root/'science'/name
        target.parent.mkdir(parents=True, exist_ok=True)
        temporary = target.with_suffix('.capture')
        temporary.write_bytes(data); temporary.replace(target)
        hashes['science/'+name] = packet['sha256']
    probe = json.loads((root/'science/runtime_probe.json').read_text())
    if probe['objective_evaluations'] != 0 or not probe['canonical_coverage'] or probe['corpus_overlap']:
        raise ValueError('zero-evaluation corpus probe failed')
    (root/'monitor-file-hashes.json').write_text(json.dumps(hashes, indent=2)+'\n')
    (root/'monitor-accounting.txt').write_text(accounting)
    observed = dict(observed_at=datetime.now(timezone.utc).isoformat(), job=JOB, state=rows[0][4])
    (root/'monitor-observed.json').write_text(json.dumps(observed, indent=2)+'\n')
    return observed


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--canonical', type=Path, required=True)
    parser.add_argument('--topology', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(refresh(args.canonical)))
    build(args.canonical, args.topology, Path('docs/explainer/concept-lab/data'))
