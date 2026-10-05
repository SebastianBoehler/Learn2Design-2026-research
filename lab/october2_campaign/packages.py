"""Exact N and SGR bytes; one explicit, source-bound no-probe intervention."""
import hashlib
import json
from pathlib import Path
import zipfile

from lab.final_round_campaign.package import ROOT, encoded, digest, N_SHA256

SGR = ROOT/'run_data/final-four-sgr-20261001/frozen/packages/SG.zip'
N = ROOT/'run_data/final-four-20261001/frozen-v2/packages/N.zip'


def build(output):
    output = Path(output)
    output.mkdir(mode=0o700)
    if digest(N.read_bytes()) != N_SHA256:
        raise ValueError('exact submitted N changed')
    manifest = json.loads((SGR.parent.parent/'source-manifest.json').read_text())
    if digest(SGR.read_bytes()) != manifest['files']['packages/SG.zip']:
        raise ValueError('retained repaired SGR package differs')
    (output/'N.zip').write_bytes(N.read_bytes())
    (output/'SG.zip').write_bytes(SGR.read_bytes())
    with zipfile.ZipFile(SGR) as archive:
        members = {n:archive.read(n) for n in archive.namelist()}
    parent = json.loads(members.pop('SCIENTIFIC_IDENTITY.json'))
    if {n:digest(b) for n,b in members.items()} != parent['members']:
        raise ValueError('SGR package member hashes differ')
    entry = members['submission.py'].decode()
    anchor = 'from lab.final_round_sg.algorithm import load as _load'
    if entry.count(anchor) != 1 or entry.count("METHOD = 'SG'") != 1:
        raise ValueError('SGR entry anchors changed')
    entry = entry.replace(anchor,'from lab.final_round_no_probe.algorithm import load as _load',1)
    entry = entry.replace("METHOD = 'SG'","METHOD = 'NP'",1)
    members['submission.py'] = entry.encode()
    for path in sorted((ROOT/'lab/final_round_no_probe').glob('*.py')):
        members[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    hashes = {n:digest(b) for n,b in sorted(members.items())}
    identity = dict(parent,method='NP',members=hashes,source_sha256=digest(encoded(hashes)),
                    parent_SGR_zip_sha256=digest(SGR.read_bytes()),
                    intervention='disable all sparse probes and archive refresh; retain actual SG fork/hooks')
    members['SCIENTIFIC_IDENTITY.json'] = encoded(identity)
    with zipfile.ZipFile(output/'NP.zip','x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(members.items()):
            item=zipfile.ZipInfo(name,date_time=(2026,10,2,0,0,0))
            item.compress_type=zipfile.ZIP_DEFLATED
            item.external_attr=0o644<<16
            archive.writestr(item,data)
    return {method:digest((output/f'{method}.zip').read_bytes()) for method in ('N','SG','NP')}
