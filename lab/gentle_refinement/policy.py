"""Only refinement's multiplier changes; main optimization is untouched."""
import hashlib
import json
from types import ModuleType
from .protocol import FRESH_SEEDS,PRIOR_PATH,REFINED_METHODS


def refine(algorithm,objective,candidates,merits,chunk_size,method):
    from lab.probe_allocation.variants import refine as reference
    if method not in REFINED_METHODS:
        raise ValueError('unregistered refinement method')
    original = algorithm.lr
    if original!=.2:
        raise ValueError('unexpected main learning rate')
    try:
        algorithm.lr = original*(.5 if method=='D' else 1.)
        return reference(algorithm,objective,candidates,merits,chunk_size,'R')
    finally:
        algorithm.lr = original


def source_text(original,method):
    from lab.reset_age.mixed import source_text as mixed
    source = mixed(original)
    anchor = '            if self.screen_diverse > B:\n'
    if method not in REFINED_METHODS or source.count(anchor)!=1:
        raise ValueError('refinement contract differs')
    return source.replace(anchor,
        '            from lab.gentle_refinement.policy import refine\n'
        f'            C, merits, fps = refine(self,obj,C,merits,cs,{method!r})\n'+anchor,1)


def load(path,method):
    from lab.probe_allocation.variants import load as baseline
    from lab.reset_age.algorithm import FreshAlgorithm
    if method in ('N','S'):
        return baseline(path,method)
    original = path.read_text()
    source = source_text(original,method)
    module = ModuleType('gentle_'+method)
    module.__file__ = str(path)
    exec(compile(source,str(path)+':gentle','exec'),module.__dict__)
    module.source_fork = dict(original_sha256=hashlib.sha256(original.encode()).hexdigest(),
        fork_sha256=hashlib.sha256(source.encode()).hexdigest(),method=method,
        correction_age_enabled='mixed')
    return FreshAlgorithm(module)


def freshness(root,algorithm):
    from lab.parallel_context import prepare
    from lab.public_panel.context import corpus_probe
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
    prior = json.loads((root/'repo'/PRIOR_PATH).read_text())
    if prior['seed_matches'] or not prior['files']:
        raise ValueError('history audit invalid')
    rows = {}
    for seed in FRESH_SEEDS:
        optimizer = 160101+seed-408
        objective,_,identity = prepare(seed,optimizer,optimizer,14400)
        topology = objective.problem_spec['params']['topology']
        if identity['base_hash'] in prior['base_hashes'] or topology in prior['topologies']:
            raise ValueError('fresh base/topology collision')
        rows[str(seed)] = dict(identity=identity,problem_spec=objective.problem_spec,
            **corpus_probe(objective,algorithm))
    if len({row['identity']['base_hash'] for row in rows.values()})!=3:
        raise ValueError('duplicate fresh bases')
    frozen(root/'freshness.json',dict(cases=rows,objective_evaluations=0,
        prior_sha256=hashlib.sha256((root/'repo'/PRIOR_PATH).read_bytes()).hexdigest()))


def instrument(algorithm,output,row):
    from lab.refinement_clock.telemetry import install
    install(algorithm,output,row)


def validation_summary(row):
    from lab.refinement_clock.policy import validation_summary as summary
    return summary(row)
