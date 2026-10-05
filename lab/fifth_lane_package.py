"""Build a separate F5 participant; preserve every submitted and frozen package."""
import argparse
import json
from pathlib import Path
import zipfile

from lab.final_round_campaign.package import ROOT, digest, encoded

PARENT = ROOT/'run_data/final-four-sgr-20261001/frozen/packages/SG.zip'
PARENT_SHA = 'dd17e7da9408be50b3ac140a7e6d0ee8253619e17ac0b06f337cdde3a8637e24'


def build(output):
    from lab.fifth_lane_method.algorithm import fork_text
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('F5 package path already exists')
    if digest(PARENT.read_bytes()) != PARENT_SHA:
        raise ValueError('retained parent package differs')
    with zipfile.ZipFile(PARENT) as archive:
        if len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError('duplicate parent members')
        members = {name:archive.read(name) for name in archive.namelist()}
    parent = json.loads(members.pop('SCIENTIFIC_IDENTITY.json'))
    if parent['members'] != {n:digest(b) for n,b in members.items()}:
        raise ValueError('parent member hashes differ')
    for name in ('lab/reset_age/patch.py', 'lab/reset_age/state.py'):
        if (ROOT/name).read_bytes() != members[name]:
            raise ValueError('native correction dependency differs: '+name)
    entry = members['submission.py'].decode()
    anchor = 'from lab.final_round_sg.algorithm import load as _load'
    if entry.count(anchor) != 1 or entry.count("METHOD = 'SG'") != 1:
        raise ValueError('parent participant entry differs')
    entry = entry.replace(anchor,'from lab.fifth_lane_method.algorithm import load as _load',1)
    entry = entry.replace("METHOD = 'SG'", "METHOD = 'F5'",1)
    entry = entry.replace("algorithm_str = 'final_round_sg'", "algorithm_str = 'fifth_lane_method'",1)
    members['submission.py'] = entry.encode()
    paths = sorted((ROOT/'lab/fifth_lane_method').glob('*.py'))
    if not {'__init__.py','algorithm.py','policy.py'} <= {p.name for p in paths}:
        raise ValueError('F5 implementation is incomplete')
    for path in paths:
        members[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    fork = fork_text(members['assets/rank4_compatible.py'].decode())
    hashes = {n:digest(b) for n,b in sorted(members.items())}
    identity = dict(parent,method='F5',qualified=False,uploaded=False,members=hashes,
        parent_SGR_zip_sha256=PARENT_SHA,source_sha256=digest(encoded(hashes)),
        algorithm_fork_sha256=digest(fork.encode()),
        intervention='Per-slot correction clocks, feasible archive rescue, direct physical coordinate trials and validated active child continuation; combined policy, not component causality')
    members['SCIENTIFIC_IDENTITY.json'] = encoded(identity)
    output.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(members.items()):
            item = zipfile.ZipInfo(name,date_time=(2026,10,3,0,0,0))
            item.compress_type = zipfile.ZIP_DEFLATED
            item.external_attr = 0o600<<16
            archive.writestr(item,data)
    output.chmod(0o600)
    return dict(zip_sha256=digest(output.read_bytes()),scientific_identity=identity)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    result = build(args.output)
    print(json.dumps(dict(zip_sha256=result['zip_sha256'],
        source_sha256=result['scientific_identity']['source_sha256'],
        algorithm_fork_sha256=result['scientific_identity']['algorithm_fork_sha256']),indent=2))
