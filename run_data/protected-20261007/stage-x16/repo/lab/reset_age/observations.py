"""Exact patched-source and initial-state parity checks for correction-age arms."""
from lab.public_reference.identity import ASSETS
from lab.public_reference.screen_audit import verify_arrays
from .patch import fork_identity


def verify_screen(row, output, original_sha256):
    from .protocol import correction_policy
    if row['method'] == 'rank4_mixed_age':
        from .mixed import fork_identity as mixed_identity
        expected = mixed_identity(ASSETS/'rank4_compatible.py')
    else:
        expected = fork_identity(ASSETS/'rank4_compatible.py', correction_policy(row['method']))
    if row['algorithm_source'] != expected or expected['original_sha256'] != original_sha256:
        raise ValueError('reset-age algorithm fork differs from frozen source')
    return verify_arrays(row, output, original_sha256)


def compare_pair(rows):
    candidate = 'rank4_mixed_age' if 'rank4_mixed_age' in rows else 'rank4_reset_age'
    a, b = (rows[k]['screen_audit'] for k in ('rank4', candidate))
    if a['screens'][0]['arrays']['candidates'] != b['screens'][0]['arrays']['candidates']:
        raise ValueError('reset-age complete proposal pools differ')
    if a['selected_starts']['arrays'] != b['selected_starts']['arrays']:
        raise ValueError('reset-age initial selected starts differ')
    return dict(complete_candidate_pool_equal=True, selected_starts_equal=True,
                full_state_or_trajectory_equivalence_established=False)
