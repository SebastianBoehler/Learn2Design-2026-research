"""Zero-evaluation collision checks for all four reserved cases before scoring."""
import hashlib
import json
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.parallel_context import prepare
from lab.public_panel.context import corpus_probe
from lab.reset_age.algorithm import FreshAlgorithm
from lab.reset_age.patch import load
from .protocol import assignment


def check(root,source):
    prior_path=root/'repo/lab/proposal_followup/prior.json'
    prior=json.loads(prior_path.read_text())
    if prior['seed_matches'] or not prior['files']:raise ValueError('historical audit incomplete')
    alg=FreshAlgorithm(load(root/'package/assets/rank4_compatible.py',False))
    cases={}
    for i in (0,2,4,6):
        case=assignment(i)
        obj,_,identity=prepare(case['topology_seed'],case['optimizer_seed'],case['proposal_seed'],14400)
        topology=obj.problem_spec['params']['topology']
        if identity['base_hash'] in prior['base_hashes'] or topology in prior['topologies']:
            raise ValueError('prospective case collides with historical evidence')
        cases[str(case['topology_seed'])]=dict(identity=identity,topology=topology,**corpus_probe(obj,alg))
    if len({r['identity']['base_hash'] for r in cases.values()})!=4 or len({r['topology'] for r in cases.values()})!=4:
        raise ValueError('reserved cases duplicate each other')
    frozen(root/'freshness.json',dict(source=source,cases=cases,objective_evaluations=0,
        prior_sha256=hashlib.sha256(prior_path.read_bytes()).hexdigest()))
