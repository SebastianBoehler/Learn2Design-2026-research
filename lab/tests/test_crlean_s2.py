"""CR-lean S2 (commit) package: identical to CR-lean until the commit, then 2 rows, then 1 row.
CPU only, with the SimObjective from test_crlean_submission (no simulator)."""
import ast
import hashlib
import importlib.util
import zipfile
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / 'run_data/day-review-20261011/crlean'
if not (BASE).exists():  # local, untracked run_data package
    pytest.skip('needs the untracked package under run_data/', allow_module_level=True)
S2 = ROOT / 'run_data/day-review-20261011/crlean-s2'


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


base = load(BASE / 'package/submission.py', 'crlean_base_for_s2')
s2 = load(S2 / 'package/submission.py', 'crlean_s2')
helpers = load(Path(__file__).with_name('test_crlean_submission.py'), 'crlean_test_helpers')
SOURCE = (S2 / 'package/submission.py').read_text()
TREE = ast.parse(SOURCE)


class RecordingSim(helpers.SimObjective):
    """SimObjective that keeps every evaluated batch; `offset` shifts the loss (offset 2 = never locked)."""

    def __init__(self, *args, offset=0.0, **kw):
        super().__init__(*args, **kw)
        self.offset, self.batches = offset, []

    def _eval(self, z, kind, dt):
        self.batches.append((kind, np.array(z, dtype=float)))
        loss, u, aux = super()._eval(z, kind, dt)
        return loss + self.offset, u, aux


def run(module, offset=0.0, max_time=3000.0):
    obj = RecordingSim(*helpers.library_problem(), max_time=max_time, offset=offset)
    alg = module.LC16Cleanroom()
    alg.optimize(obj, random_seed=0)
    return list(alg.phase_log), obj


def commit_line(log):
    lines = [line for line in log if line.startswith('commit check') and 'rows [' in line and 'rows []' not in line]
    assert len(lines) == 1, lines
    return lines[0], ast.literal_eval(lines[0].split('rows ')[1].split(' best')[0])


# pure helper ---------------------------------------------------------------------
def test_commit_rows_picks_distinct_locked_lineages():
    best_z = np.zeros((5, 4))
    best_z[0] = 3.0
    best_z[4] = 0.01  # clone of row 1 (u-distance 0.0025 < 0.05)
    best = np.array([-0.3, -0.5, 0.2, np.inf, -0.4])
    assert s2.commit_rows(best, best_z, 2, 0.05) == [1, 0]
    assert s2.commit_rows(best, best_z, 1, 0.05) == [1]
    assert s2.commit_rows(best, best_z, 3, 0.05) == [1, 0]  # row 2 is not locked (merit >= 0)
    assert s2.commit_rows(np.array([0.1, 1003.0, np.inf, np.nan]), best_z[:4], 2, 0.05) == []
    assert s2.commit_rows(np.array([np.nan, -0.2]), best_z[:2], 2, 0.05) == [1]


# trajectories ----------------------------------------------------------------------
def test_identical_until_commit_then_two_rows_then_one():
    log_ref, ref = run(base)
    log, obj = run(s2)
    line, rows = commit_line(log)
    prog = float(line.split('prog ')[1].split()[0])
    assert s2.COMMIT_CHECKS[0] <= prog < s2.COMMIT_CHECKS[0] + 0.01 and len(rows) == s2.COMMIT_ROWS
    # phase lines and every evaluated batch are identical up to the commit
    i_line = log.index(line)
    assert log[:i_line] == log_ref[:i_line]
    sizes = [len(z) for _, z in obj.batches]
    i_commit = next(i for i, n in enumerate(sizes) if n <= s2.COMMIT_ROWS and obj.batches[i][0] == 'g'
                    and i > 0 and sizes[i - 1] == base.GRAD_CHUNK_PROBE[0])
    for (k1, z1), (k2, z2) in zip(ref.batches[:i_commit], obj.batches[:i_commit]):
        assert k1 == k2 and np.array_equal(z1, z2)
    # row bookkeeping: the first committed batch is the uncommitted next batch restricted to `rows`
    full_next = np.concatenate([z for _, z in ref.batches[i_commit:i_commit + 2]])
    assert full_next.shape[0] == base.N_CHAINS
    np.testing.assert_array_equal(obj.batches[i_commit][1], full_next[rows])
    # after the commit: batch 2, then batch 1 from SOLO_PROG; no selection or kick lines
    after = sizes[i_commit:]
    i_solo = after.index(1)
    assert set(after[:i_solo]) == {2} and set(after[i_solo:]) == {1} and len(after) - i_solo > 10
    tail = log[i_line + 1:]
    assert not any(t.startswith(('selection', 'kick', 'commit check')) for t in tail)
    solo = [t for t in tail if t.startswith('solo')]
    assert len(solo) == 1 and float(solo[0].split('prog ')[1].split()[0]) >= s2.SOLO_PROG
    lead = int(solo[0].split('row ')[1].split()[0])
    last_two, first_one = obj.batches[i_commit + i_solo - 1][1], obj.batches[i_commit + i_solo][1][0]
    dist = np.abs(last_two - first_one).max(axis=1)
    assert dist[lead] < dist[1 - lead]  # the solo row continues the leader's lineage
    assert log[-1].startswith('done:')


def test_no_lock_means_no_commit_and_identical_run():
    log_ref, ref = run(base, offset=2.0)
    log, obj = run(s2, offset=2.0)
    checks = [line for line in log if line.startswith('commit check')]
    assert len(checks) == len(s2.COMMIT_CHECKS) and all(c.endswith('rows [] best none locked') for c in checks)
    assert [line for line in log if not line.startswith('commit check')] == log_ref
    assert len(obj.batches) == len(ref.batches)
    assert all(k1 == k2 and np.array_equal(z1, z2) for (k1, z1), (k2, z2) in zip(ref.batches, obj.batches))


# package contract ------------------------------------------------------------------
def test_contract_and_minimal_diff():
    classes = [n.name for n in ast.walk(TREE) if isinstance(n, ast.ClassDef)]
    assert classes == ['LC16Cleanroom']
    alg = s2.LC16Cleanroom()
    assert alg.phase_log == []
    defined = {n.name for n in TREE.body if isinstance(n, ast.FunctionDef)}
    defined |= {t.id for n in TREE.body if isinstance(n, ast.Assign) for t in ast.walk(n)
                if isinstance(t, ast.Name) and isinstance(t.ctx, ast.Store)}
    loads = {n.id for n in ast.walk(TREE) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)}
    assert not (defined - loads), defined - loads
    base_names = {n for n in dir(base) if not n.startswith('_')}
    assert {n for n in dir(s2) if not n.startswith('_')} - base_names == {
        'COMMIT_CHECKS', 'COMMIT_ROWS', 'LINEAGE_MIN_U', 'SOLO_PROG', 'commit_rows'}
    assert all(getattr(s2, n) == getattr(base, n) for n in base_names
               if n.isupper() and isinstance(getattr(base, n), (int, float, tuple, str)))
    for name in ('requirements.txt', 'assets/endpoint_library.json'):
        assert (S2 / 'package' / name).read_bytes() == (BASE / 'package' / name).read_bytes()


def test_zip_matches_package():
    zp = S2 / 'package.zip'
    with zipfile.ZipFile(zp) as z:
        assert sorted(z.namelist()) == ['assets/endpoint_library.json', 'requirements.txt', 'submission.py']
        for name in z.namelist():
            assert z.read(name) == (S2 / 'package' / name).read_bytes()
    assert len(hashlib.sha256(zp.read_bytes()).hexdigest()) == 64
