"""Freeze exactly tested source and a bounded historical collision inventory."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.probe_allocation.prepare import bundle
from lab.cma_population.protocol import WHEEL, WHEEL_SHA
from lab.landscape_search.preparation import TESTS, validate_controls
from .protocol import ROOT, HERE, RUN, FRESH_SEEDS


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit():
    if (HERE/'prior.json').exists():
        return
    hashes, topologies, records, matches = set(), set(), {}, []
    seed = re.compile(r'"(?:topology_seed|target_seed|problem_seed)"\s*:\s*('+ '|'.join(map(str,FRESH_SEEDS))+r')\b')
    base = re.compile(r'"base_hash"\s*:\s*"([a-f0-9]{64})"')
    topo = re.compile(r'"(?:topology|topology_string)"\s*:\s*"([A-Z]+-[A-Z]+)"')
    for folder in ('lab','run_data','.weco','research_artifact'):
        for path in (ROOT/folder).rglob('*.json'):
            if any(part in ('flight_search','flight-search','.venv','venv','node_modules') for part in path.parts):
                continue
            blob = path.read_bytes()
            text = blob.decode('utf-8')
            found = seed.findall(text)
            if found: matches.append(dict(path=str(path.relative_to(ROOT)),seeds=found))
            hashes.update(base.findall(text));topologies.update(topo.findall(text))
            if 'base_hash' in text or 'topology_seed' in text:
                records[str(path.relative_to(ROOT))]=hashlib.sha256(blob).hexdigest()
    if matches or not records or not hashes:
        raise ValueError('reserved seeds already used or inventory empty: '+str(matches[:5]))
    frozen(HERE/'prior.json',dict(files=records,base_hashes=sorted(hashes),
        topologies=sorted(topologies),seed_matches=matches,reserved_seeds=list(FRESH_SEEDS),
        at=datetime.now(timezone.utc).isoformat(),
        scope='local uncompressed historical JSON; exact topology/base exclusion; graph-equivalence closure unverified'))


def prepare():
    if (RUN/'deployment.json').exists():
        raise FileExistsError('existing flight deployment; reconcile, never replace')
    audit()
    controls=validate_controls(ROOT/'lab/landscape_search')
    if digest(ROOT/WHEEL)!=WHEEL_SHA:
        raise ValueError('dependency wheel drift')
    tests=sorted((ROOT/'lab/tests').glob('test_flight_*.py'))
    tests += [ROOT/f'lab/tests/test_{name}.py' for name in TESTS]
    tests += sorted((ROOT/'lab/tests').glob('test_corpus_*.py'))
    extras=[ROOT/WHEEL, ROOT/'lab/correlated_proposals/runtime.json',
            ROOT/'lab/public_reference/assets.json',ROOT/'run_data/exp092/reference/rank4_compatible.py',*tests]
    for folder in ('probe_allocation','cma_population','proposal_followup','fixed_replication',
                   'architecture_search','architecture_repair','architecture_basin_repair','landscape_search'):
        extras.extend((ROOT/'lab'/folder).glob('*.py'))
    for folder in ('architecture_search','landscape_search'):
        extras.extend((ROOT/'lab'/folder).glob('*.json'))
    extras += [ROOT/'lab/landscape_search/control-values.npz']
    extras.extend((ROOT/'lab').glob('corpus_*.py'))
    paths=set(extras)
    for folder in ('campaigns','reset_age','public_panel','public_reference'):
        paths.update((ROOT/'lab'/folder).glob('*.py'))
    for pattern in ('*.py','*.json','*.md'):
        paths.update(HERE.glob(pattern))
    paths.update(ROOT/n for n in ('lab/__init__.py','lab/parallel_context.py','lab/tests/test_probe_allocation.py'))
    manifest={str(p.relative_to(ROOT)):digest(p) for p in sorted(paths)}
    result=subprocess.run([sys.executable,'-m','pytest','-q','-o','addopts=',*map(str,tests)],
                          cwd=ROOT,capture_output=True,text=True)
    receipt=dict(exit_code=result.returncode,stdout=result.stdout,stderr=result.stderr,
                 controls=controls,tests=[str(p.relative_to(ROOT)) for p in tests])
    if result.returncode:
        RUN.mkdir(parents=True,exist_ok=True)
        frozen(RUN/('failed-tests-'+datetime.now(timezone.utc).strftime('%H%M%S%f')+'.json'),receipt)
        raise ValueError('flight local validation failed')
    if any(digest(ROOT/n)!=h for n,h in manifest.items()):
        raise ValueError('source changed during tests')
    local=bundle(here=HERE,run_dir=RUN,extra_paths=extras)
    if json.loads((local/'manifest.json').read_text())!=manifest:
        raise ValueError('tested/frozen manifest differs')
    frozen(local/'tests.json',receipt)
    return local


if __name__=='__main__':
    print(prepare())
