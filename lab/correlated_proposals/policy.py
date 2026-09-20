"""Only the first native screening distribution changes for C and Q."""
import hashlib
import time
from types import ModuleType
from .protocol import FRESH_SEEDS, PRIOR_PATH, REFINED_METHODS


def freshness(root, algorithm):
    import json
    from lab.parallel_context import prepare
    from lab.public_panel.context import corpus_probe
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
    prior_path = root / 'repo' / PRIOR_PATH
    prior = json.loads(prior_path.read_text())
    if prior['seed_matches'] or not prior['files'] or not prior.get('archive_audit_complete'):
        raise ValueError('fresh seed history coverage incomplete')
    cases = {}
    for seed in FRESH_SEEDS:
        objective, _, identity = prepare(seed, 170101 + seed - 411, 171101 + seed - 411, 14400)
        topology = objective.problem_spec['params']['topology']
        if identity['base_hash'] in prior['base_hashes'] or topology in prior['topologies']:
            raise ValueError('historical base or topology collision')
        cases[str(seed)] = dict(identity=identity, problem_spec=objective.problem_spec,
                                **corpus_probe(objective, algorithm))
    if len({row['identity']['base_hash'] for row in cases.values()}) != 4:
        raise ValueError('duplicate fresh bases')
    frozen(root / 'freshness.json', dict(cases=cases, objective_evaluations=0,
                                        prior_sha256=hashlib.sha256(prior_path.read_bytes()).hexdigest()))


def source_text(original, method):
    from lab.reset_age.patch import source_text as native
    if method not in ('C', 'Q'):
        raise ValueError('unregistered correlated proposal')
    source = native(original, False)
    anchor = '        n = base.shape[1]\n        n_jit = pool - base.shape[0]\n'
    if source.count(anchor) != 1:
        raise ValueError('native screen anchor differs')
    insertion = (
        '        if not hasattr(self, "correlated_screen"):\n'
        '            from lab.correlated_proposals.noise import ScreenNoise\n'
        '            if obj.time_elapsed <= 0 or obj.eval_count != 0:\n'
        '                raise ValueError("correlation requires first timed screen")\n'
        f'            rng = ScreenNoise(rng, base, {method!r})\n'
        '            self.correlated_screen = rng\n')
    return source.replace(anchor, insertion + anchor, 1)


def load(path, method):
    from lab.probe_allocation.variants import load as reference
    from lab.reset_age.algorithm import FreshAlgorithm
    if method in ('N', 'R', 'S'):
        return reference(path, method)
    original = path.read_text()
    source = source_text(original, method)
    module = ModuleType('correlated_proposals_' + method)
    module.__file__ = str(path)
    exec(compile(source, str(path) + ':correlation', 'exec'), module.__dict__)
    module.source_fork = dict(original_sha256=hashlib.sha256(original.encode()).hexdigest(),
                              fork_sha256=hashlib.sha256(source.encode()).hexdigest(),
                              method=method, correction_age_enabled=False)
    return FreshAlgorithm(module)


def instrument(algorithm, output, row):
    from lab.refinement_clock.telemetry import install
    from lab.public_reference.screen_audit import retain
    install(algorithm, output, row)
    original = algorithm.inner._screen_once

    def observed(objective, *args, **kwargs):
        started = time.monotonic()
        result = original(objective, *args, **kwargs)
        if row['method'] in ('C', 'Q'):
            arrays = algorithm.inner.correlated_screen.arrays()
            row['correlation'] = retain(output.with_name('correlation.npz'), arrays)
        row['screen_seconds'] = time.monotonic() - started
        return result

    algorithm.inner._screen_once = observed


def validation_summary(row):
    from lab.refinement_clock.policy import validation_summary as reference
    return dict(reference(row), screen_seconds=row['screen_seconds'],
                correlation=row.get('correlation'))
