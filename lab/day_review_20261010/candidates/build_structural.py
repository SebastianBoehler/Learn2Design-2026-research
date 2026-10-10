"""Build C/R/CR from exact MAL4-old bytes, without imports or optical evaluations."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import shutil
import zipfile

BASE = Path('run_data/structgen-20261008/mal4-v3c4/package')
BASE_SOURCE = '5377ee6f02a45cec3abe64caad0cbc77125619e43bf42625d8722f5e6fdfdc22'
BASE_LIBRARY = '23dc809717e1d1e475b4818de46ca09104e6eaddefeee7ebcf2094e5085c24f7'
ASSETS = ('requirements.txt', 'assets/dataset.h5', 'assets/canonical_index.npz',
          'assets/endpoint_library.json')
HERE = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f'expected one source anchor: {old[:90]!r}')
    return text.replace(old, new, 1)


def patch_source(source, variant):
    if variant not in ('C', 'R', 'CR'):
        raise ValueError('unregistered structural arm')
    if hashlib.sha256(source.encode()).hexdigest() != BASE_SOURCE:
        raise ValueError('MAL4-old source identity differs')
    begin = source.index('    def _merit_admission(')
    end = source.index('    def _build_starts(', begin)
    method = source[begin:end]
    method = replace_once(method, '        n_near = len(Z) - B\n',
                          '        n_near = len(Z) - B\n'
                          '        corpus_origins, library_entries, child_origins = [], [], []\n')
    method = replace_once(method, '            extra = []\n            for j in order:',
                          '            extra, corpus_ids = [], []\n            for j in order:')
    method = replace_once(method,
                          '                    extra.append(ws.transplant(ctx, ws.topo_list[j], int(ws.best_entry_idx[j])))\n',
                          '                    extra.append(ws.transplant(ctx, ws.topo_list[j], int(ws.best_entry_idx[j])))\n'
                          '                    corpus_ids.append(int(ws.best_entry_idx[j]))\n')
    method = replace_once(method,
                          '                Z = np.concatenate([Z, Zc[np.argsort(Mc, kind="stable")[: self.ma_corpus_top]]])\n',
                          '                kept = np.argsort(Mc, kind="stable")[: self.ma_corpus_top]\n'
                          '                Z = np.concatenate([Z, Zc[kept]])\n'
                          '                corpus_origins = [dict(role="public-corpus", entry_index=corpus_ids[int(j)]) for j in kept]\n')
    method = replace_once(method, '            for i, (topo, kv) in enumerate(_endpoint_library()):\n',
                          '            entries = json.loads((_HERE / "endpoint_library.json").read_text())["entries"]\n'
                          '            for i, entry in enumerate(entries):\n'
                          '                topo, kv = entry["topology"], entry["kv"]\n')
    method = replace_once(method, '                    extra.append(ws.transplant(ctx, name, -1))\n',
                          '                    extra.append(ws.transplant(ctx, name, -1))\n'
                          '                    library_entries.append(entry)\n')
    method = replace_once(method, '                    Zl = Zl[np.argsort(Ml, kind="stable")[: self.mal_top]]\n',
                          '                    kept = np.argsort(Ml, kind="stable")[: self.mal_top]\n'
                          '                    Zl = Zl[kept]\n'
                          '                    extra = [extra[int(j)] for j in kept]\n'
                          '                    library_entries = [library_entries[int(j)] for j in kept]\n')
    pool_hook = '        n_children = 0\n'
    if variant in ('C', 'CR'):
        pool_hook += ('        if library_entries:\n'
                      '            child_vectors, child_origins = _structural_children(ctx, extra, library_entries)\n'
                      '            n_children = len(child_vectors)\n'
                      '            if n_children:\n'
                      '                Z = np.concatenate([Z, np.array(to_unbounded(child_vectors), dtype=np.float64)])\n')
    pool_hook += (f'        self.candidate_trace = _structural_pool("{variant}", Z, B, n_near, corpus_origins,\n'
                 '                                                library_entries, child_origins, float(obj.time_elapsed))\n'
                 '        tuning_mask = _structural_phase_mask(obj.optimization_pairs)\n'
                 '        self.candidate_trace["phase_mask_indices"] = np.flatnonzero(tuning_mask).tolist()\n')
    method = replace_once(method, '        is_native = np.arange(len(Z)) < B\n',
                          pool_hook + '        is_native = np.arange(len(Z)) < B\n')
    method = replace_once(method, '        for keep, steps in self.ma_rungs:\n',
                          '        for rung_index, (keep, steps) in enumerate(self.ma_rungs):\n')
    method = replace_once(method, '            done = 0\n',
                          '            record = dict(index=rung_index, pre=None, post=None, updates_completed=0, completed=False)\n'
                          '            self.candidate_trace["rungs"].append(record)\n'
                          '            done = 0\n')
    method = replace_once(method, '                merit = np.where(np.isfinite(merit), merit, np.inf)\n',
                          '                observed = _structural_observation(alive, Z[alive], losses, feas, pen, merit, obj.time_elapsed)\n'
                          '                observed["completed_updates"] = step\n'
                          '                if done == 0:\n'
                          '                    record["pre"] = observed\n'
                          '                record["post"] = observed\n'
                          '                merit = np.where(np.isfinite(merit), merit, np.inf)\n')
    method = replace_once(method, '                done += 1\n',
                          '                done += 1\n'
                          '                record["updates_completed"] = done\n')
    method = replace_once(method, '            if done < steps:\n',
                          '            record["completed"] = done == steps\n'
                          '            if done < steps:\n')
    method = replace_once(method, '        spent = float(obj.time_elapsed) - clock0\n',
                          '        self.candidate_trace["updates_completed"] = step\n'
                          '        spent = float(obj.time_elapsed) - clock0\n')
    if variant in ('R', 'CR'):
        method = replace_once(method, '                g = np.where(np.isfinite(g), g, 0.0)\n',
                              '                g = np.where(np.isfinite(g), g, 0.0)\n'
                              '                g = _structural_restrict(g, tuning_mask, step)\n')
    method = replace_once(method,
                          'corpus={len(Z) - B - n_near - n_lib} lib={n_lib} rungs_done',
                          'corpus={len(Z) - B - n_near - n_lib - n_children} lib={n_lib} children={n_children} rungs_done')
    method = replace_once(method, '        return jnp.asarray(best_z[sel])',
                          '        self.candidate_trace["admitted"] = _structural_admitted(sel, best_z[sel], best_m[sel], obj.time_elapsed)\n'
                          '        return jnp.asarray(best_z[sel])')
    imports = ('from candidate_blocks import children as _structural_children\n'
               'from candidate_phase_first import (phase_mask as _structural_phase_mask,\n'
               '    restrict_gradient as _structural_restrict, pool_trace as _structural_pool,\n'
               '    observation as _structural_observation, admitted as _structural_admitted)\n')
    result = source[:begin] + method + source[end:]
    result = replace_once(result, 'import json\n\n', 'import json\n' + imports + '\n')
    ast.parse(result)
    return result


def build(variant, out):
    if out.exists():
        raise FileExistsError(f'refusing to replace prepared candidate: {out}')
    if digest(BASE / 'submission.py') != BASE_SOURCE or digest(BASE / ASSETS[-1]) != BASE_LIBRARY:
        raise ValueError('frozen MAL4-old package changed')
    base_manifest = json.loads((BASE.parent / 'build-manifest-MAL4.json').read_text())
    for member, expected in base_manifest['members'].items():
        if digest(BASE / member) != expected:
            raise ValueError(f'frozen MAL4-old member changed: {member}')
    if set(base_manifest['members']) != {'submission.py', *ASSETS}:
        raise ValueError('frozen MAL4-old member inventory differs')
    package = out / 'package'
    package.mkdir(parents=True)
    (package / 'assets').mkdir()
    (package / 'submission.py').write_text(patch_source((BASE / 'submission.py').read_text(), variant))
    for member in ASSETS:
        shutil.copyfile(BASE / member, package / member)
        if digest(BASE / member) != digest(package / member):
            raise ValueError('copied asset identity differs')
    shutil.copyfile(HERE / 'blocks.py', package / 'candidate_blocks.py')
    text = (HERE / 'phase_first.py').read_text().replace('from .blocks import entry_id',
                                                        'from candidate_blocks import entry_id')
    (package / 'candidate_phase_first.py').write_text(text)
    members = sorted(str(p.relative_to(package)) for p in package.rglob('*') if p.is_file())
    archive = out / 'package.zip'
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as handle:
        for member in members:
            info = zipfile.ZipInfo(member, (2026, 10, 10, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            handle.writestr(info, (package / member).read_bytes())
    manifest = dict(schema='learn2design.structural-package.v1', variant=variant,
                    base_source_sha256=BASE_SOURCE, base_library_sha256=BASE_LIBRARY,
                    base_manifest_sha256=digest(BASE.parent / 'build-manifest-MAL4.json'),
                    base_members=base_manifest['members'],
                    source_sha256=digest(package / 'submission.py'),
                    package_sha256=digest(archive), package_path=str(archive),
                    members={m: digest(package / m) for m in members},
                    builder_sources={p.name: digest(p) for p in (HERE / 'blocks.py', HERE / 'phase_first.py', Path(__file__))},
                    policy=dict(max_children=12 if variant != 'R' else 0,
                                donor_order='first distinct source endpoints in frozen library order; cyclic next donor',
                                phase_first_updates=20 if variant != 'C' else 0,
                                audition_cap_seconds=1800, scored_budget_seconds=14400,
                                target_topology_unchanged=True, original_pool_retained=True,
                                main_schedule_unchanged=True, charged_trace_construction=True),
                    qualification='not run; require charged GPU gate and actual trace checks before science',
                    final_winning_lineage='not inferred after main-loop kicks or selection')
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--variant', choices=('C', 'R', 'CR'), required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build(args.variant, args.out), indent=2))


if __name__ == '__main__':
    main()
