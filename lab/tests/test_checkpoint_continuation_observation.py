"""Serialized and in-memory branches must produce identical analytic continuations."""
import jax
import jax.numpy as jnp
import numpy as np
from lab.active_trajectory.checkpoint import load_checkpoint,save_checkpoint
from lab.active_trajectory.runtime import make_transform,run_prefix,run_action_window
from lab.active_trajectory.protocol import CONTINUE,ActionToken,Trajectory
from lab.tests.test_active_trajectory_runtime import FakeObjective


def test_saved_nonzero_optimizer_state_preserves_branch_continuation(tmp_path):
    clock = FakeObjective(max_time=4)
    checkpoint,_ = run_prefix(clock,jnp.array([2.,-1.]),source='a'*64,
        topology_seed=178,optimizer_seed=69101,base_hash='b'*64,total_scored_seconds=40)
    assert any(np.any(np.asarray(leaf)!=0) for leaf in jax.tree.leaves(checkpoint.optimizer_state))
    save_checkpoint(tmp_path,checkpoint)
    loaded = load_checkpoint(tmp_path,make_transform().init(checkpoint.params))
    trajectory = Trajectory((ActionToken(CONTINUE,2),))
    branches = []
    for state in (checkpoint,loaded):
        result = run_action_window(FakeObjective(max_time=3),state,
            trajectory=trajectory,micro_window_seconds=1,total_scored_seconds=40)
        assert result.fallback_reason is None
        branches.append(result)
    assert branches[0].trace==branches[1].trace
    assert branches[0].decisions==branches[1].decisions
    for name in ('params','archive_params','last_grad','last_update'):
        np.testing.assert_array_equal(getattr(branches[0].checkpoint,name),getattr(branches[1].checkpoint,name))
    for a,b in zip(jax.tree.leaves(branches[0].checkpoint.optimizer_state),
                   jax.tree.leaves(branches[1].checkpoint.optimizer_state)):
        np.testing.assert_array_equal(a,b)
    assert branches[0].checkpoint.eval_count==branches[1].checkpoint.eval_count
    assert branches[0].checkpoint.archive_loss==branches[1].checkpoint.archive_loss
