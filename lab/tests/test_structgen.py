import hashlib
import json
import zipfile
from pathlib import Path

import pytest

N366 = Path('run_data/round3-preparation-20260929/campaign-galvani-independent/packages/N.zip')
needs_n366 = pytest.mark.skipif(not N366.exists(), reason='frozen N366 archive not present')


def _original():
    return zipfile.ZipFile(N366).read('assets/rank4_compatible.py').decode()


@needs_n366
def test_existing_builds_stay_byte_identical():
    from lab.submission_clean.build import build_source
    sha = lambda s: hashlib.sha256(s.encode()).hexdigest()
    assert sha(build_source(_original(), 'N')).startswith('f9838fc7b3ea')
    assert sha(build_source(_original(), 'MA')).startswith('b0521a621d4b')


@needs_n366
def test_mal_adds_library_to_the_ma_audition_only():
    from lab.submission_clean.build import build_source
    ma, mal = build_source(_original(), 'MA'), build_source(_original(), 'MAL')
    compile(mal, 'submission.py', 'exec')
    assert mal.count('def _endpoint_library():') == 1 and mal.count('_endpoint_library()') == 2
    assert 'if topo == ctx.topology_string:' in mal and 'self.mal_top = 48' in mal
    # everything MA does before the audition pool is closed stays verbatim
    head = ma[ma.index('    def _merit_admission('):ma.index('        is_native = np.arange(len(Z)) < B\n')]
    assert head in mal


def test_library_select_keeps_best_distinct_per_topology():
    from lab.structgen.library import select
    rows = [(-0.3, 1, 'a', [0]), (-0.295, 1, 'b', [0]), (-0.1, 1, 'c', [0]), (0.2, 1, 'd', [0]),
            (0.4, 2, 'e', [0]), (0.1, 2, 'f', [0])]
    picked = select(sorted(rows), max_loss=0.25, per_topology=2)
    assert [r[2] for r in picked] == ['a', 'c', 'f']


def _load_mal(tmp_path, entries):
    """Exec the MAL module with its assets dir pointed at tmp_path."""
    from lab.submission_clean.build import build_source
    (tmp_path / 'endpoint_library.json').write_text(json.dumps(dict(entries=entries)))
    text = build_source(_original(), 'MAL').replace(
        '_HERE = Path(__file__).resolve().parent / "assets"\n', f'_HERE = Path({str(tmp_path)!r})\n')
    scope = {'__name__': 'mal_test', '__file__': str(tmp_path / 'submission.py')}
    exec(compile(text, 'submission.py', 'exec'), scope)
    return scope


@needs_n366
def test_library_loader_reads_assets(tmp_path):
    scope = _load_mal(tmp_path, [dict(topology='T', kv={"'center11'|'reflectivity'": 0.9})])
    assert scope['_endpoint_library']() == [('T', {"'center11'|'reflectivity'": 0.9})]


@needs_n366
def test_malm_adds_light_mass_mutants_after_the_library():
    from lab.submission_clean.build import build_source
    mal, malm = build_source(_original(), 'MAL'), build_source(_original(), 'MALM')
    compile(malm, 'submission.py', 'exec')
    assert 'self.lm_count, self.lm_mass = 32, 0.05' in malm and 'lm={n_lm}' in malm
    assert malm.index('n_lib = 0') < malm.index('n_lm = 0') < malm.index('is_native = np.arange(len(Z)) < B')
    from lab.structgen.variants import LIBRARY_BLOCK
    assert LIBRARY_BLOCK in mal and LIBRARY_BLOCK in malm


def test_plan_renders_mutant_test(tmp_path):
    from lab.r3_replay import plan
    repo = Path(__file__).resolve().parents[2]
    assets = tmp_path / 'assets'; assets.mkdir()
    (assets / 'rank4_compatible.py').write_text('# stub\n')
    rows = plan.plan(tmp_path / 'out', Path('/mnt/x/root'), repo, assets,
                     [('lmtest', -1, 'endpoints-all-v1.json', 1500)], '01:30:00', 'x6')
    assert rows[0]['task'] == 'x6-lmtest-endpoints-all-v1'
    batch = (tmp_path / 'out/tasks/x6-lmtest-endpoints-all-v1/control/job.sbatch').read_text()
    assert 'lab.structgen.mutant_test --library /mnt/x/root/endpoints-all-v1.json --steps 1500' in batch


def test_mutant_arms_intervene_on_masses_only():
    import numpy as np
    from lab.structgen.mutant_test import HEAVY, LIGHT, arms_for
    prop = np.array(['mass', 'power', 'reflectivity', 'mass'])
    x = np.array([100.0, 50.0, 0.9, 20.0])
    rng = np.random.default_rng(0)
    plateau = dict(arms_for(0.5, x, prop, rng))
    assert list(plateau) == ['control', 'light', 'half', 'light_power']
    assert plateau['light'].tolist() == [LIGHT, 50.0, 0.9, LIGHT]
    assert plateau['light_power'][1] == 105.0 and (plateau['half'][[0, 3]] == LIGHT).sum() == 1
    deep = dict(arms_for(-0.2, x, prop, rng))
    assert deep['heavy'].tolist() == [HEAVY, 50.0, 0.9, HEAVY] and list(deep) == ['control', 'heavy', 'light']
    assert list(dict(arms_for(0.2, x, prop, rng))) == ['control']


def test_hr_arms_touch_only_high_reflectivity_masses():
    import numpy as np
    from lab.structgen.mutant_test import FLOOR, HEAVY, arms_hr, hr_masses
    keys = ["'ml11'|'reflectivity'", "'ml11sus'|'mass'", "'mr11'|'reflectivity'", "'mr11sus'|'mass'",
            "'boundary10'|'power'"]
    prop = np.array(['reflectivity', 'mass', 'reflectivity', 'mass', 'power'])
    x = np.array([0.9999, 100.0, 0.5, 80.0, 10.0])
    assert hr_masses(keys, x).tolist() == [1]
    plateau = dict(arms_hr(0.5, x, keys, prop))
    assert plateau['light_hr'].tolist() == [0.9999, FLOOR, 0.5, 80.0, 10.0]
    assert plateau['light_hr_power'][4] == 25.0
    assert dict(arms_hr(-0.1, x, keys, prop))['heavy_hr'][1] == HEAVY


def test_plan_renders_validator_run_local(tmp_path):
    from lab.r3_replay import plan
    repo = Path(__file__).resolve().parents[2]
    assets = tmp_path / 'assets'; assets.mkdir()
    (assets / 'rank4_compatible.py').write_text('# stub\n')
    rows = plan.plan(tmp_path / 'out', Path('/mnt/x/root'), repo, assets, [('runlocal', -1, 'ma.zip', 14400)],
                     '05:00:00', 'f1')
    batch = (tmp_path / 'out/tasks/f1-runlocal-ma/control/job.sbatch').read_text()
    assert rows[0]['task'] == 'f1-runlocal-ma'
    assert ('lab.submission_clean.runlocal --validator /mnt/x/root/tools/validate_submission.py '
            '--zip /mnt/x/root/ma.zip --seconds 14400') in batch


@needs_n366
def test_mal3_trims_near_donors_and_auditions_whole_library():
    from lab.submission_clean.build import build_source
    mal, mal3 = build_source(_original(), 'MAL'), build_source(_original(), 'MAL3')
    compile(mal3, 'submission.py', 'exec')
    assert 'self.mal_top = 512\n        self.ma_near = 32\n' in mal3
    assert mal3.count('starts = self._build_starts(obj, key, ws=ws)[: self.ma_near]') == 1
    assert mal.replace('self.mal_top = 48\n', '') == mal3.replace('self.mal_top = 512\n        self.ma_near = 32\n', '').replace(
        '_build_starts(obj, key, ws=ws)[: self.ma_near]', '_build_starts(obj, key, ws=ws)')


def test_quarter_turns_are_a_group_action():
    from lab.structgen.symmetry import turn_component, turn_pos, turn_topology
    topo = 'FDHBBHADF-SSSSSLLSLDLS'
    t = topo
    for _ in range(4):
        t = turn_topology(t)
    assert t == topo and turn_topology(topo) != topo
    assert turn_pos('10') == '03' and turn_pos('01') == '14'  # clockwise: left -> top, top -> right
    assert turn_component('ml11sus') == 'mt13sus' and turn_component('boundary20bhbs') == 'boundary02bhbs'
    name = 'mr11'
    for _ in range(4):
        name = turn_component(name)
    assert name == 'mr11'


@needs_n366
def test_mal4_uses_three_rungs():
    from lab.submission_clean.build import build_source
    mal4 = build_source(_original(), 'MAL4')
    compile(mal4, 'submission.py', 'exec')
    assert 'self.ma_rungs = ((512, 20), (96, 30), (32, 40))' in mal4 and 'self.ma_near = 32' in mal4


@needs_n366
def test_mal5_adds_adaptive_batches_after_the_mal4_audition():
    from lab.submission_clean.build import build_source
    mal4, mal5 = build_source(_original(), 'MAL4'), build_source(_original(), 'MAL5')
    compile(mal5, 'submission.py', 'exec')
    assert mal5.count('def _ma5_rungs(') == 1 and mal5.count('self._ma5_rungs(obj, Zb, cs, clock0)') == 1
    assert 'self.ma5_seconds, self.ma5_hit, self.ma5_batch = 3600.0, 0.35, 128' in mal5
    assert 'corpus_rest = Zc[np.argsort(Mc, kind="stable")][self.ma_corpus_top:]' in mal5
    # the first audition round is MAL4's, unchanged
    head = mal4[mal4.index('        is_native = np.arange(len(Z)) < B\n'):mal4.index('        spent = float(obj.time_elapsed) - clock0\n')]
    assert head in mal5


@needs_n366
def test_mal5x_is_exhaustive_and_traced():
    from lab.submission_clean.build import build_source
    text = build_source(_original(), 'MAL5X')
    compile(text, 'submission.py', 'exec')
    assert 'self.ma5_seconds, self.ma5_hit, self.ma5_batch = 14400.0, -1000000000.0, 128' in text
    assert text.count('self.phase_log.append(f"ma5: batch') == 1
