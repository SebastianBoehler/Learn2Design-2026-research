"""Verify immutable source and exact submitted package identities."""
import hashlib
import json
import zipfile
from .protocol import ZIP_SHA


def digest_manifest(manifest):
    return hashlib.sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest()


def verify(root):
    manifest = json.loads((root/'manifest.json').read_text())
    for name,digest in manifest.items():
        if hashlib.sha256((root/'repo'/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('frozen source differs: '+name)
    return digest_manifest(manifest)


def package(root):
    path = root/'submission213.zip'
    if hashlib.sha256(path.read_bytes()).hexdigest()!=ZIP_SHA:
        raise ValueError('submitted package differs')
    with zipfile.ZipFile(path) as archive:
        identity = json.loads(archive.read('SCIENTIFIC_IDENTITY.json'))
        for name,digest in identity['members'].items():
            if hashlib.sha256(archive.read(name)).hexdigest()!=digest:
                raise ValueError('ZIP member mismatch')
            if name.startswith('lab/') and name.endswith('.py') and not name.endswith('__init__.py'):
                if (root/'repo'/name).read_bytes()!=archive.read(name):
                    raise ValueError('submitted scientific dependency differs')
        archive.extractall(root/'package')


def freshness(root,algorithm):
    from lab.parallel_context import prepare
    from lab.public_panel.context import corpus_probe
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
    prior = json.loads((root/'repo/lab/probe_allocation/prior.json').read_text())
    if prior['seed_matches'] or not prior['files']:
        raise ValueError('historical seed audit failed')
    rows = {}
    for seed in (401,402,403,404):
        objective,_,identity = prepare(seed,130101,130101,14400)
        topology = objective.problem_spec['params']['topology']
        if identity['base_hash'] in prior['base_hashes'] or topology in prior['topologies']:
            raise ValueError('fresh case collides with historical base or topology')
        rows[str(seed)] = dict(identity=identity,problem_spec=objective.problem_spec,
            **corpus_probe(objective,algorithm))
    if len({row['identity']['base_hash'] for row in rows.values()})!=4:
        raise ValueError('fresh cases duplicate each other')
    frozen(root/'freshness.json',dict(cases=rows,objective_evaluations=0,
        prior_sha256=hashlib.sha256((root/'repo/lab/probe_allocation/prior.json').read_bytes()).hexdigest()))
