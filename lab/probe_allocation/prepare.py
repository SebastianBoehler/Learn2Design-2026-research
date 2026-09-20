"""Retain historical metadata audit and a compact source-only deployment bundle."""
from datetime import datetime,timezone
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import tarfile
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable
from .identity import digest_manifest
from .protocol import ROOT,HERE,RUN_DIR


def audit(here=HERE,seeds=(401,402,403,404),excluded=('probe_allocation','exp121')):
    rows,hashes,topologies,matches = {},set(),set(),[]
    seed = re.compile(r'"(?:topology_seed|target_seed|problem_seed)"\s*:\s*('+ '|'.join(map(str,seeds))+r')\b')
    base = re.compile(r'"base_hash"\s*:\s*"([a-f0-9]{64})"')
    topology = re.compile(r'"(?:topology|topology_string)"\s*:\s*"([A-Z]+-[A-Z]+)"')
    for folder in ('lab','run_data','.weco','research_artifact'):
        for path in sorted((ROOT/folder).rglob('*.json')):
            if (any(part in excluded for part in path.parts)
                    or any(part in ('venv','.venv','node_modules') for part in path.parts)):
                continue
            blob = path.read_bytes()
            text = blob.decode('utf-8')
            found = seed.findall(text)
            if found:
                matches.append(dict(path=str(path.relative_to(ROOT)),seeds=found))
            hashes.update(base.findall(text))
            topologies.update(topology.findall(text))
            if 'base_hash' in text or 'topology_seed' in text or 'target_seed' in text:
                rows[str(path.relative_to(ROOT))] = hashlib.sha256(blob).hexdigest()
    if matches or not rows or not hashes:
        raise ValueError('fresh seed audit failed or historical inventory empty')
    frozen(here/'prior.json',dict(files=rows,base_hashes=sorted(hashes),
        topologies=sorted(topologies),seed_matches=matches,
        scope='Local uncompressed JSON including frozen captures; prior terminal remote receipts checked separately',
        utc=datetime.now(timezone.utc).isoformat()))


def bundle(here=HERE,run_dir=RUN_DIR,extra_paths=()):
    if not (here/'prior.json').exists():
        if here!=HERE:
            raise ValueError('campaign-specific prior audit required')
        audit()
    paths = sorted(set(list((ROOT/'lab/campaigns').glob('*.py'))
        +list((ROOT/'lab/reset_age').glob('*.py'))+list((ROOT/'lab/public_panel').glob('*.py'))
        +list((ROOT/'lab/public_reference').glob('*.py'))+list(here.glob('*.py'))
        +list(here.glob('*.json'))+list(here.glob('*.md'))+list(extra_paths)
        +[ROOT/'lab/__init__.py',ROOT/'lab/parallel_context.py',
          ROOT/'lab/tests/test_probe_allocation.py']))
    manifest = {str(path.relative_to(ROOT)):hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    source = digest_manifest(manifest)
    local = run_dir/('prepared-'+source[:12])
    local.mkdir(parents=True,exist_ok=False,mode=0o700)
    with tarfile.open(local/'source.tar.gz','x:gz') as archive:
        for path in paths:
            blob = path.read_bytes()
            member = tarfile.TarInfo(str(path.relative_to(ROOT)))
            member.size,member.mode = len(blob),0o600
            archive.addfile(member,BytesIO(blob))
    frozen(local/'manifest.json',manifest)
    receipt = dict(source=source,local_root=str(local),
        archive_sha256=hashlib.sha256((local/'source.tar.gz').read_bytes()).hexdigest())
    frozen(local/'preparation.json',receipt)
    write_json_durable(run_dir/'preparation.json',receipt)
    return local


if __name__=='__main__':
    print(bundle())
