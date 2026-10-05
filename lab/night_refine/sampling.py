"""Deterministic public-context sampling; never evaluate an instance."""
import hashlib
import json
import re
import zipfile
from types import SimpleNamespace
import numpy as np
from lab.probe_allocation.prepare import audit
from lab.parallel_context import prepare
from lab.followup_wave.power_operator import context
from lab.public_panel.context import corpus_probe
from lab.reset_age.mixed import load
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from .protocol import ROOT, HERE, RUN


def sample():
    if not (HERE/'prior.json').exists():
        audit(here=HERE, seeds=(2147483646,), excluded=('night_refine', 'night-refine'))
    prior = json.loads((HERE/'prior.json').read_text())
    historical_seeds = set()
    for name in prior['files']:
        historical_seeds.update(map(int, re.findall(r'"(?:topology_seed|target_seed|problem_seed)"\s*:\s*(\d+)',
                                                    (ROOT/name).read_text())))
    manifest = json.loads((ROOT/'submissions/current/manifest.json').read_text())
    archive = ROOT/manifest['zip_path']
    if hashlib.sha256(archive.read_bytes()).hexdigest() != manifest['zip_sha256']:
        raise ValueError('submitted package changed')
    package = RUN/'metadata-package'
    if not package.exists():
        package.mkdir()
        with zipfile.ZipFile(archive) as data:
            data.extractall(package)
    alg = SimpleNamespace(module=load(package/'assets/rank4_compatible.py'))
    bases = json.loads((ROOT/'lab/fresh_panel/bases.json').read_text())['cases']
    cases = {'C2': bases['2'], 'C3': bases['3']}
    seen_topologies = set(prior['topologies'])
    seen_hashes = set(prior['base_hashes'])
    rng = np.random.default_rng(2026092718)
    attempts = []
    for _ in range(100):
        seeds = rng.integers(1, 2**31-1, size=3).tolist()
        if seeds[0] == 428 or seeds[0] in historical_seeds:
            continue
        obj, _, identity = prepare(*seeds, 14400)
        params = obj.problem_spec['params']
        row = dict(topology_seed=seeds[0], topology_string=params['topology'],
                   size=params['size'], objective_evaluations=int(obj.eval_count))
        attempts.append(row)
        if params['size'] != 3 or params['topology'] in seen_topologies or identity['base_hash'] in seen_hashes:
            row['accepted'] = False
            continue
        from lab.corpus_transfer import role_key
        count = sum({prop for _, prop in role_key(pair)} == {'power'} for pair in obj.optimization_pairs)
        if not 1 <= count <= 8:
            row.update(accepted=False, reason='source_power_count', source_power_count=count)
            continue
        ctx = context(obj)
        corpus = corpus_probe(obj, alg)
        row.update(identity, source_power_count=len(ctx['power']), **corpus, accepted=True,
                   n_params=len(ctx['pairs']))
        cases[f'N{len(cases)-1}'] = row.copy()
        seen_topologies.add(params['topology'])
        seen_hashes.add(identity['base_hash'])
        if len(cases) == 6:
            break
    if len(cases) != 6:
        raise ValueError('fresh context census incomplete')
    frozen(HERE/'bases.json', dict(cases=cases, generator_seed=2026092718,
        objective_evaluations=0, attempts=attempts, graph_equivalence_closure_verified=False,
        history_scope=prior['scope'], prior_sha256=hashlib.sha256((HERE/'prior.json').read_bytes()).hexdigest()))
    return cases


if __name__ == '__main__':
    print(json.dumps(sample(), indent=2))
