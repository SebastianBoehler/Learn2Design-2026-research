import ast
from pathlib import Path

import pytest

N366 = Path('run_data/round3-preparation-20260929/campaign-galvani-independent/packages/N.zip')


@pytest.mark.skipif(not N366.exists(), reason='frozen N366 archive not present')
def test_clean_source_is_one_regular_documented_module(tmp_path):
    import zipfile
    from lab.submission_clean.build import build_source
    original = zipfile.ZipFile(N366).read('assets/rank4_compatible.py').decode()
    text = build_source(original)
    compile(text, 'submission.py', 'exec')  # full byte-compile, not just ast.parse
    tree = ast.parse(text)
    subclasses = [n for n in tree.body if isinstance(n, ast.ClassDef)
                  and any(getattr(b, 'id', None) == 'OptimizationAlgorithm' for b in n.bases)]
    assert [c.name for c in subclasses] == ['ParallelAdamSubmission']
    methods = {f.name for f in subclasses[0].body if isinstance(f, ast.FunctionDef)}
    assert {'optimize', '_optimize_once', '__init__'} <= methods
    for banned in ('exec(', 'compile(', 'import differometor', 'UIFOProblem(', '_optimization_pairs', 'lab.'):
        assert banned not in text
    assert 'class CorrectionAge' in text and '_HERE = Path(__file__).resolve().parent / "assets"' in text


def test_plan_renders_equivalence_job(tmp_path):
    from lab.r3_replay import plan
    repo = Path(__file__).resolve().parents[2]
    assets = tmp_path / 'assets'; assets.mkdir()
    (assets / 'rank4_compatible.py').write_text('# stub\n')
    rows = plan.plan(tmp_path / 'out', Path('/mnt/x/root'), repo, assets, [('equiv', 0, 'N', 300)], '01:00:00', 'f1')
    batch = (tmp_path / 'out/tasks/f1-equiv-c0/control/job.sbatch').read_text()
    assert rows[0]['task'] == 'f1-equiv-c0' and '--n366 /mnt/x/root/n366 --clean /mnt/x/root/clean' in batch


def test_plan_renders_basin_job(tmp_path):
    from lab.r3_replay import plan
    repo = Path(__file__).resolve().parents[2]
    assets = tmp_path / 'assets'; assets.mkdir()
    (assets / 'rank4_compatible.py').write_text('# stub\n')
    rows = plan.plan(tmp_path / 'out', Path('/mnt/x/root'), repo, assets, [('basin', 8, 'p128', 200)], '01:30:00', 'b1')
    batch = (tmp_path / 'out/tasks/b1-basin-c8-p128/control/job.sbatch').read_text()
    assert rows[0]['task'] == 'b1-basin-c8-p128'
    assert 'lab.basins.start_potential --clean /mnt/x/root/clean --case 8 --pool 128 --steps 200' in batch


@pytest.mark.skipif(not N366.exists(), reason='frozen N366 archive not present')
def test_sh_variant_replaces_only_the_initial_screen():
    import zipfile
    from lab.submission_clean.build import build_source
    original = zipfile.ZipFile(N366).read('assets/rank4_compatible.py').decode()
    n, sh = build_source(original, 'N'), build_source(original, 'SH')
    compile(sh, 'submission.py', 'exec')
    assert 'def _sh_select' in sh and 'self.sh_rungs = ((96, 50), (32, 50))' in sh
    sh2 = build_source(original, 'SH2')
    compile(sh2, 'submission.py', 'exec')
    assert 'self.sh_corpus_screen, self.sh_corpus_top = 4096, 64' in sh2 and 'self.sh_rungs = ((160, 50), (48, 50))' in sh2
    assert sh.count('X = self._sh_select(') == 1 and 'sh_rungs' not in n


def test_plan_renders_package_arm(tmp_path):
    from lab.r3_replay import plan
    repo = Path(__file__).resolve().parents[2]
    assets = tmp_path / 'assets'; assets.mkdir()
    (assets / 'rank4_compatible.py').write_text('# stub\n')
    rows = plan.plan(tmp_path / 'out', Path('/mnt/x/root'), repo, assets, [('pkg', 4, 'sh.s1', 14400)], '04:45:00', 's1')
    batch = (tmp_path / 'out/tasks/s1-c4-sh.s1/control/job.sbatch').read_text()
    assert rows[0]['task'] == 's1-c4-sh.s1'
    assert 'lab.submission_clean.arm --package /mnt/x/root/sh --case 4 --seconds 14400 --seed-offset 1' in batch


@pytest.mark.skipif(not N366.exists(), reason='frozen N366 archive not present')
def test_protected_tournament_keeps_native_screen():
    import zipfile
    from lab.submission_clean.build import build_source
    original = zipfile.ZipFile(N366).read('assets/rank4_compatible.py').decode()
    n = build_source(original, 'N')
    for variant, cap in (('PT', '900.0'), ('PTC', '1200.0'), ('PTC2', '1800.0')):
        text = build_source(original, variant)
        compile(text, 'submission.py', 'exec')
        assert text.count('X = self._protected_tournament(') == 1
        assert f'self.pt_native, self.pt_seconds = 8, {cap}' in text
        # the ordinary screen is untouched: every line of N's screen block survives
        start = n.index('        if resume_state is None and self.screen_pool > B:')
        end = n.index('        m = jnp.zeros_like(X)\n        v = jnp.zeros_like(X)')
        assert n[start:end] in text


def test_plan_renders_prospective_arm(tmp_path):
    from lab.r3_replay import plan
    repo = Path(__file__).resolve().parents[2]
    assets = tmp_path / 'assets'; assets.mkdir()
    (assets / 'rank4_compatible.py').write_text('# stub\n')
    rows = plan.plan(tmp_path / 'out', Path('/mnt/x/root'), repo, assets,
                     [('pkgx', -1, 'clean@796244237@20261007', 14400)], '04:45:00', 'x1')
    batch = (tmp_path / 'out/tasks/x1-clean-796244237-20261007/control/job.sbatch').read_text()
    assert rows[0]['task'] == 'x1-clean-796244237-20261007'
    assert '--package /mnt/x/root/clean --topology-seed 796244237 --optimizer-seed 20261007' in batch


@pytest.mark.skipif(not N366.exists(), reason='frozen N366 archive not present')
def test_merit_admission_keeps_native_screen():
    import zipfile
    from lab.submission_clean.build import build_source
    original = zipfile.ZipFile(N366).read('assets/rank4_compatible.py').decode()
    n, ma = build_source(original, 'N'), build_source(original, 'MA')
    compile(ma, 'submission.py', 'exec')
    assert ma.count('X = self._merit_admission(') == 1 and 'self.ma_native_min, self.ma_seconds = 4, 1800.0' in ma
    start = n.index('        if resume_state is None and self.screen_pool > B:')
    end = n.index('        m = jnp.zeros_like(X)\n        v = jnp.zeros_like(X)')
    assert n[start:end] in ma


def test_compare_pairs_by_topology_and_seed(tmp_path):
    import json
    from lab.submission_clean.compare import load, summarize
    def put(name, **r):
        d = tmp_path / 'root' / 'tasks' / name; d.mkdir(parents=True)
        (d / 'result.json').write_text(json.dumps(r))
    put('a', case=1, seed_offset=0, variant='clean', best_feasible_loss=0.3)
    put('b', case=1, seed_offset=0, variant='ma', best_feasible_loss=0.1)
    put('c', case=None, topology_seed=7, optimizer_seed=5, variant='clean', best_feasible_loss=0.2)
    put('d', case=None, topology_seed=7, optimizer_seed=5, variant='ma', best_feasible_loss=0.25)
    s = summarize(load(tmp_path))
    assert s[('ma', 'R3')]['mean'] == pytest.approx(-0.2) and s[('ma', 'fresh')]['mean'] == pytest.approx(0.05)
