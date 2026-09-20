"""Identity, archive ancestry, honest coverage and future-only native hooks."""
import ast
import json
from types import SimpleNamespace

import numpy as np
import pytest

from lab.telemetry.trajectory import TrajectoryRecorder
from lab.telemetry.replay import read_trajectory


def fixture(tmp_path):
    obj = SimpleNamespace(time_elapsed=0., eval_count=0, problem_spec={'topology': 'test'},
                          bounds=[[0., 0.], [1., 1.]], optimization_pairs=[['a', 'b']])
    path = tmp_path / 'trajectory.jsonl'
    recorder = TrajectoryRecorder(path, dict(source_sha256='a'*64, fork_sha256='b'*64,
                                             instrumented_sha256='c'*64))
    recorder.begin(obj)
    return obj, recorder, path


def evaluate(obj, recorder, losses):
    before = obj.eval_count
    obj.eval_count += 2
    obj.time_elapsed += 1
    recorder.evaluated(obj, before, np.array([[1., 2.], [3., 4.]]), losses,
                       [True, True], [0., 0.])


def test_archive_parent_survives_slot_replacement_and_reset(tmp_path):
    obj, rec, path = fixture(tmp_path)
    evaluate(obj, rec, [1., 2.])
    rec.replace(obj, 1, 'selection', parent_slot=0)
    rec.reset(obj, [0, 1], 'selection')
    evaluate(obj, rec, [3., 4.])
    # Slot 1's retained best still belongs to its previous candidate at frame 0.
    rec.replace(obj, 0, 'selection', parent_slot=1)
    rec.close(obj, 'complete')
    replay = read_trajectory(path.read_bytes())
    parent = replay['events'][-1]['parent']
    assert parent == dict(candidate_id='candidate-1', frame=0, slot=1, evaluation_id=2)
    assert replay['frames'][1]['candidate_ids'] == ['candidate-0', 'candidate-2']
    assert replay['events'][1]['candidate_ids'] == ['candidate-0', 'candidate-2']
    assert rec.overhead_seconds > 0


def test_donor_and_cleared_archive_do_not_invent_a_parent(tmp_path):
    obj, rec, path = fixture(tmp_path)
    evaluate(obj, rec, [1., 2.])
    rec.replace(obj, 0, 'donor', donor=dict(topology='ABC', entry=2))
    rec.reset(obj, [0], 'kick', clear_archive=True)
    with pytest.raises(ValueError, match='unrecorded archive'):
        rec.replace(obj, 1, 'selection', parent_slot=0)
    rec.close(obj, 'complete')
    assert read_trajectory(path.read_bytes())['events'][0]['parent'] is None


def test_partial_batch_is_a_gap_not_fabricated_positions(tmp_path):
    obj, rec, path = fixture(tmp_path)
    obj.eval_count = 1
    rec.evaluated(obj, 0, np.ones((2, 2)), [1., 2.], [True]*2, [0.]*2)
    rec.close(obj, 'complete')
    replay = read_trajectory(path.read_bytes())
    assert not replay['frames'] and len(replay['gaps']) == 1


def test_reader_rejects_unexplained_identity_change_and_truncation(tmp_path):
    obj, rec, path = fixture(tmp_path)
    evaluate(obj, rec, [1., 2.]); evaluate(obj, rec, [2., 3.])
    rec.close(obj, 'complete')
    blob = path.read_bytes()
    with pytest.raises(ValueError, match='incomplete'):
        read_trajectory(blob[:-1])
    rows = [json.loads(line) for line in blob.splitlines()]
    rows[2]['candidate_ids'][0] = 'unexplained'
    with pytest.raises(ValueError, match='without replacement'):
        read_trajectory(('\n'.join(map(json.dumps, rows))+'\n').encode())


def test_native_instrumentation_only_adds_observation_statements():
    from lab.telemetry.native import instrument
    from lab.reset_age.patch import source_text
    from lab.public_reference.identity import ASSETS
    source = source_text((ASSETS / 'rank4_compatible.py').read_text(), False)
    tree = ast.parse(instrument(source))

    class RemoveObservation(ast.NodeTransformer):
        def visit_Expr(self, node):
            return None if 'self._recorder.' in ast.unparse(node) else node

        def visit_Assign(self, node):
            return None if ast.unparse(node).startswith('record_before =') else node

        def visit_For(self, node):
            if ast.unparse(node).startswith('for child, parent in zip(worst_s, elite_s):'):
                return None
            return self.generic_visit(node)

    assert ast.dump(RemoveObservation().visit(tree)) == ast.dump(ast.parse(source))
    with pytest.raises(ValueError, match='anchor'):
        instrument(source.replace('obj.start_logging()', 'obj.start_logging(1)'))
