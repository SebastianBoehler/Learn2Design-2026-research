"""S2f (commit with fresh moments from each lineage's best point) and S4 (leader as CLONES jittered copies to the end).
CPU only, SimObjective from test_crlean_submission; built by .journal/day-review-20261011/debate7/build_s2_variants.py."""
import ast
import importlib.util
import re
import zipfile
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
RD = ROOT / 'run_data/day-review-20261011'
if not (RD / 'crlean/package').exists():  # local, untracked run_data package
    pytest.skip('needs the untracked package under run_data/', allow_module_level=True)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


base = load(RD / 'crlean/package/submission.py', 'crlean_base_for_variants')
s2f = load(RD / 'crlean-s2f/package/submission.py', 'crlean_s2f')
s4 = load(RD / 'crlean-s4/package/submission.py', 'crlean_s4')
s2fl = load(RD / 'crlean-s2fl/package/submission.py', 'crlean_s2fl')
s2fh = load(RD / 'crlean-s2fh/package/submission.py', 'crlean_s2fh')
s2ft = load(RD / 'crlean-s2ft/package/submission.py', 'crlean_s2ft')
s2ft3 = load(RD / 'crlean-s2ft3/package/submission.py', 'crlean_s2ft3')
helpers = load(Path(__file__).with_name('test_crlean_s2.py'), 'crlean_s2_test_helpers')


def run(module, offset=0.0):
    obj = helpers.RecordingSim(*helpers.helpers.library_problem(), max_time=3000.0, offset=offset)
    alg = module.LC16Cleanroom()
    alg.optimize(obj, random_seed=0)
    return list(alg.phase_log), obj


def committed(log):
    lines = [l for l in log if l.startswith('commit check') and 'rows [' in l and 'rows []' not in l]
    assert len(lines) == 1, lines
    return log.index(lines[0]), ast.literal_eval(lines[0].split('rows ')[1].split(' best')[0])


def split_at_commit(module, rows_after):
    log_ref, ref = run(base)
    log, obj = run(module)
    i_line, rows = committed(log)
    assert log[:i_line] == log_ref[:i_line]
    sizes = [len(z) for _, z in obj.batches]
    i_commit = next(i for i, n in enumerate(sizes) if n == rows_after and obj.batches[i][0] == 'g' and i > 0
                    and sizes[i - 1] == base.GRAD_CHUNK_PROBE[0])
    for (k1, z1), (k2, z2) in zip(ref.batches[:i_commit], obj.batches[:i_commit]):
        assert k1 == k2 and np.array_equal(z1, z2)
    return log, obj, rows, sizes, i_commit, i_line


def test_s2f_restarts_lineages_from_best_points_then_solo():
    log, obj, rows, sizes, i_commit, i_line = split_at_commit(s2f, 2)
    assert len(rows) == 2
    after = sizes[i_commit:]
    i_solo = after.index(1)
    assert set(after[:i_solo]) == {2} and set(after[i_solo:]) == {1} and len(after) - i_solo > 10
    tail = log[i_line + 1:]
    assert not any(t.startswith(('selection', 'kick', 'commit check')) for t in tail)
    assert sum(t.startswith('solo') for t in tail) == 1 and log[-1].startswith('done:')


def test_s2fl_commits_from_042_then_runs_like_s2f():
    log, obj, rows, sizes, i_commit, i_line = split_at_commit(s2fl, 2)
    assert len(rows) == 2 and float(log[i_line].split('prog ')[1].split()[0]) >= 0.42
    assert not any(l.startswith('commit check') for l in log[:i_line])
    after = sizes[i_commit:]
    i_solo = after.index(1)
    assert set(after[:i_solo]) == {2} and set(after[i_solo:]) == {1} and len(after) - i_solo > 10
    tail = log[i_line + 1:]
    assert not any(t.startswith(('selection', 'kick', 'commit check')) for t in tail)
    assert sum(t.startswith('solo') for t in tail) == 1 and log[-1].startswith('done:')


def test_hop_proposals_move_one_or_two_components():
    keys = [f"'c{i // 3}'|'p{i % 3}'" for i in range(12)]
    groups = s2fh.component_groups(keys)
    assert [g.tolist() for g in groups] == [[0, 1, 2], [3, 4, 5], [6, 7, 8], [9, 10, 11]]
    z, mate, donors = np.linspace(-9, 9, 12), np.full(12, 5.0), np.full((3, 12), -7.0)
    for m_, d_ in ((mate, donors), (None, donors), (None, np.zeros((0, 12)))):
        out = s2fh.hop_proposals(z, groups, m_, d_, np.random.default_rng(1), 64)
        changed = [{i for i, g in enumerate(groups) if not np.array_equal(row[g], z[g])} for row in out]
        assert all(1 <= len(c) <= 2 for c in changed)
        assert all(set(np.flatnonzero(row != z)) <= set(np.concatenate([groups[i] for i in c])) for row, c in zip(out, changed))
        if m_ is None and len(d_) == 0:  # only re-open / jolt moves remain
            assert not any(np.any(row == -7.0) or np.any(row == 5.0) for row in out)


def test_s2fh_identical_until_commit_then_hops_then_solo():
    log_ref, ref = run(base)
    log, obj = run(s2fh)
    i_line, rows = committed(log)
    assert len(rows) == 2 and log[:i_line] == log_ref[:i_line]
    i_div = next(i for i, ((k1, z1), (k2, z2)) in enumerate(zip(ref.batches, obj.batches))
                 if k1 != k2 or z1.shape != z2.shape or not np.array_equal(z1, z2))
    assert obj.batches[i_div][0] == 'v' and len(obj.batches[i_div][1]) == s2fh.HOP_POOL
    grads = [len(z) for kind, z in obj.batches[i_div:] if kind == 'g']
    i3, i1 = grads.index(3), grads.index(1)
    assert set(grads[:i3]) == {4} and set(grads[i3:i1]) == {3} and set(grads[i1:]) == {1} and len(grads) - i1 > 10
    tail = log[i_line + 1:]
    assert not any(t.startswith(('selection', 'kick', 'commit check')) for t in tail)
    end = [t for t in tail if t.startswith('hops end')]
    assert len(end) == 1 and int(end[0].split('tried ')[1].split(',')[0]) > 2 * s2fh.HOP_ROWS
    assert sum(t.startswith('solo') for t in tail) == 1 and log[-1].startswith('done:')


def test_tail_clones_identical_to_s2f_until_solo_then_leader_plus_clones():
    log_f, ref = run(s2f)
    i_solo_f = next(i for i, l in enumerate(log_f) if l.startswith('solo'))
    for module, rows in ((s2ft, 2), (s2ft3, 3)):
        log, obj = run(module)
        i_solo = next(i for i, l in enumerate(log) if l.startswith('solo'))
        assert i_solo == i_solo_f and log[:i_solo] == log_f[:i_solo] and log[i_solo].startswith(log_f[i_solo])
        i_div = next(i for i, ((k1, z1), (k2, z2)) in enumerate(zip(ref.batches, obj.batches))
                     if k1 != k2 or z1.shape != z2.shape or not np.array_equal(z1, z2))
        first = obj.batches[i_div][1]
        assert len(first) == rows and all(np.array_equal(first[0], r) for r in first[1:])  # exact clones at the fork
        assert np.array_equal(first[0], ref.batches[i_div][1][0])  # the leader is S2f's solo row
        assert {len(z) for _, z in obj.batches[i_div:]} == {rows} and len(obj.batches) - i_div > 10
        done = log[-1]
        assert done.startswith('done:') and len(ast.literal_eval(done.split('rows ')[1])) == rows
    assert s2ft.tail_lr(s2ft.SOLO_PROG) == s2ft.main_lr(s2ft.SOLO_PROG) and abs(s2ft.tail_lr(1.0) - s2ft.TAIL_LR_END) < 1e-15


def test_s4_runs_clones_of_the_leader_to_the_end():
    log, obj, rows, sizes, i_commit, i_line = split_at_commit(s4, s4.CLONES)
    assert len(rows) == 1
    first = obj.batches[i_commit][1]
    jitter = np.abs(first[1:] - first[0]).max(axis=1)
    assert 0 < jitter.max() < 20 * s4.CLONE_JITTER  # clones start next to the leader's best point
    assert set(sizes[i_commit:]) == {s4.CLONES} and len(sizes) - i_commit > 10
    tail = log[i_line + 1:]
    assert not any(t.startswith(('selection', 'kick', 'commit check', 'solo')) for t in tail)
    assert log[-1].startswith('done:')


def test_no_lock_means_identical_run():
    for module in (s2f, s4, s2fl, s2fh, s2ft, s2ft3):
        log_ref, ref = run(base, offset=2.0)
        log, obj = run(module, offset=2.0)
        assert [l.split(', rows ')[0] for l in log if not l.startswith('commit check')] == log_ref  # tail clones add rows to done
        assert all(k1 == k2 and np.array_equal(z1, z2) for (k1, z1), (k2, z2) in zip(ref.batches, obj.batches))


def test_packages_minimal_and_zips_match():
    for name in ('crlean-s2f', 'crlean-s4', 'crlean-s2fl', 'crlean-s2fh', 'crlean-s2ft', 'crlean-s2ft3'):
        pkg = RD / name / 'package'
        tree = ast.parse((pkg / 'submission.py').read_text())
        funcs = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        src = (pkg / 'submission.py').read_text()
        assert all(len(re.findall(r'\b' + f + r'\b', src)) >= 2 for f in funcs), 'unused module function'
        assert (pkg / 'assets/endpoint_library.json').read_bytes() == (RD / 'crlean/package/assets/endpoint_library.json').read_bytes()
        with zipfile.ZipFile(RD / name / 'package.zip') as z:
            for member in z.namelist():
                assert z.read(member) == (pkg / member).read_bytes()
