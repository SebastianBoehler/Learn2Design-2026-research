"""One initial-bank intervention, with exact marginals and symmetric captures."""
import hashlib
from io import BytesIO
from pathlib import Path
import time
import numpy as np
from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber


def array_hash(value):
    return hashlib.sha256(np.ascontiguousarray(value).tobytes()).hexdigest()


def marginal_bits(value):
    value = np.asarray(value, dtype=np.float64)
    return np.sort(np.ascontiguousarray(value).view(np.uint64), axis=0)


def permute_bank(bank, seed):
    before = np.array(bank, dtype=np.float64, copy=True)
    if before.ndim != 2 or before.shape[0] != 16 or not before.shape[1] or not np.isfinite(before).all():
        raise ValueError('invalid native donor bank')
    rng = np.random.default_rng(seed)
    indices = np.column_stack([rng.permutation(len(before)) for _ in range(before.shape[1])])
    after = np.take_along_axis(before, indices, axis=0)
    if not np.array_equal(marginal_bits(before), marginal_bits(after)):
        raise ValueError('coordinate marginals changed')
    return after, indices


def instrument(native_class, method, permutation_seed, artifact_dir):
    if method not in ('intact', 'scrambled'):
        raise ValueError('unregistered donor method')
    artifact_dir = Path(artifact_dir)

    class DonorStructure(native_class):
        def __init__(self):
            super().__init__()
            self.diagnostic = {'method': method, 'permutation_seed': permutation_seed,
                               'initial_bank_only': True, 'artifact_hashes': {},
                               'artifact_write_seconds': 0.0}

        def _artifact(self, name, **arrays):
            started = time.monotonic()
            path = artifact_dir / (name + '.npz')
            stream = BytesIO()
            np.savez_compressed(stream, **arrays)
            encoded = stream.getvalue()
            write_bytes_durable_no_clobber(path, encoded)
            self.diagnostic['artifact_hashes'][path.name] = hashlib.sha256(encoded).hexdigest()
            self.diagnostic['artifact_write_seconds'] += time.monotonic() - started

        def _build_starts(self, obj, key, ws=None):
            if 'bank' in self.diagnostic:
                raise ValueError('initial bank hook invoked twice')
            started = time.monotonic()
            before = super()._build_starts(obj, key, ws=ws)
            after, indices = permute_bank(before, permutation_seed)
            used = after if method == 'scrambled' else before
            self._artifact('bank', before=before, scrambled=after, used=used, indices=indices)
            self.diagnostic['bank'] = {
                'before_sha256': array_hash(before), 'scrambled_sha256': array_hash(after),
                'used_sha256': array_hash(used), 'marginals_exact': True,
                'changed_entries': int(np.count_nonzero(before != after)),
                'changed_columns': int(np.count_nonzero(np.any(before != after, axis=0))),
                'shape': list(before.shape), 'seconds': float(obj.time_elapsed),
                'hook_wall_seconds': time.monotonic() - started}
            return used

        def _screen_once(self, obj, base, rng, pool, sigmas, collect_fp=False):
            if 'screen' in self.diagnostic:
                raise ValueError('unexpected second initial screen')
            before_count = int(obj.eval_count)
            started = time.monotonic()
            result = super()._screen_once(obj, base, rng, pool, sigmas, collect_fp=collect_fp)
            candidates, merits = result[:2]
            self._artifact('screen', candidates=np.asarray(candidates), merits=np.asarray(merits))
            self.diagnostic['screen'] = {
                'candidates_sha256': array_hash(candidates), 'shape': list(candidates.shape),
                'entry_eval_count': before_count, 'exit_eval_count': int(obj.eval_count),
                'seconds': float(obj.time_elapsed), 'wall_seconds': time.monotonic() - started}
            return result

        def _chunked_vg_aux(self, obj, X, chunk_size):
            if 'selected' not in self.diagnostic:
                selected = np.asarray(X)
                self._artifact('selected', parameters=selected)
                self.diagnostic['selected'] = {'sha256': array_hash(selected),
                    'shape': list(selected.shape), 'seconds': float(obj.time_elapsed)}
            return native_class._chunked_vg_aux(obj, X, chunk_size)

    return DonorStructure()
