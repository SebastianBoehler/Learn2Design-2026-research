"""One scientific change: native rather than mixed clocks after fixed refinement."""
import hashlib
import json
from types import ModuleType
from .protocol import FRESH_SEEDS,PRIOR_PATH,REFINED_METHODS


def source_text(original):
    from lab.reset_age.patch import source_text as native_text
    source = native_text(original,False)
    anchor = '            if self.screen_diverse > B:\n'
    if source.count(anchor)!=1:
        raise ValueError('refinement anchor differs')
    return source.replace(anchor,
        '            from lab.probe_allocation.variants import refine\n'
        "            C, merits, fps = refine(self,obj,C,merits,cs,'R')\n"+anchor,1)


def load(path,method):
    from lab.probe_allocation.variants import load as reference_load
    from lab.reset_age.algorithm import FreshAlgorithm
    if method in ('R','N','S'):
        return reference_load(path,method)
    if method!='F':
        raise ValueError('unregistered refinement-clock policy')
    original = path.read_text()
    source = source_text(original)
    module = ModuleType('native_clock_refinement')
    module.__file__ = str(path)
    exec(compile(source,str(path)+':native-refinement','exec'),module.__dict__)
    module.source_fork = dict(original_sha256=hashlib.sha256(original.encode()).hexdigest(),
        fork_sha256=hashlib.sha256(source.encode()).hexdigest(),method=method,
        correction_age_enabled=False)
    return FreshAlgorithm(module)


def freshness(root,algorithm):
    from lab.parallel_context import prepare
    from lab.public_panel.context import corpus_probe
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
    prior = json.loads((root/'repo'/PRIOR_PATH).read_text())
    if prior['seed_matches'] or not prior['files']:
        raise ValueError('freshness audit missing or failed')
    rows = {}
    for seed in FRESH_SEEDS:
        optimizer = {405:150101,406:150102,407:150103}[seed]
        objective,_,identity = prepare(seed,optimizer,optimizer,14400)
        topology = objective.problem_spec['params']['topology']
        if identity['base_hash'] in prior['base_hashes'] or topology in prior['topologies']:
            raise ValueError('fresh topology/base collision')
        rows[str(seed)] = dict(identity=identity,problem_spec=objective.problem_spec,
            **corpus_probe(objective,algorithm))
    if len({entry['identity']['base_hash'] for entry in rows.values()})!=len(FRESH_SEEDS):
        raise ValueError('fresh bases duplicate')
    frozen(root/'freshness.json',dict(cases=rows,objective_evaluations=0,
        prior_sha256=hashlib.sha256((root/'repo'/PRIOR_PATH).read_bytes()).hexdigest()))


def instrument(algorithm,output,row):
    from .telemetry import install
    install(algorithm,output,row)


def validation_summary(row):
    return dict(identity=row['identity'],eval_count=row['eval_count'],
        initial_screen=row['screen_audit']['screens'][0]['arrays'],
        selected_starts=row['screen_audit']['selected_starts']['arrays'],
        gradient_prefix=row['gradient_prefix'],checkpoints=row['checkpoints'])
