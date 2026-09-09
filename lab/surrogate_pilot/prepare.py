"""Zero-evaluation label recovery with whole-topology validation and test sets."""
import collections
import hashlib
import json
from pathlib import Path
import h5py
import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem
from lab.corpus_bounds import prepare_bounded_donor
from lab.corpus_transfer import role_key
from .data import power_ratios


def main():
    source = Path('dataset/dataset.h5'); out = Path('run_data/exp099/input-transfer')
    out.mkdir(exist_ok=False)
    with h5py.File(source) as f:
        all_entries = f['entries'][:]
        topologies = [t for t, _ in sorted(collections.Counter(all_entries['topology_string']).items(),
                                          key=lambda kv: (-kv[1], kv[0]))[:4]]
        ancestry = {e['unique_hash']: e for e in all_entries}
        for e in all_entries:
            parent = e['initialized_from']
            if parent:
                assert parent in ancestry
                assert ancestry[parent]['topology_string'] == e['topology_string'], 'cross-topology parent'
        schemas, rows = [], []
        for ti, topology in enumerate(topologies):
            entries = all_entries[all_entries['topology_string'] == topology]
            p = UIFOProblem(size=int(entries[0]['size']), topology=topology.decode(), n_frequencies=50)
            objective = Objective(p, max_evals=1, verbose=0)
            bounds = np.asarray(objective.bounds)
            roles = [role_key(r) for r in objective.optimization_pairs]
            schema = dict(topology=topology.decode(), roles=roles, bounds=bounds.tolist(),
                          power_thresholds=p.power_thresholds)
            schemas.append(schema)
            for e in entries:
                a, n = int(e['param_offset']), int(e['param_length'])
                x, correction = prepare_bounded_donor(f['bounded_params'][a:a+n], bounds)
                mid = int(e['power_map_id']); offsets = f['power_port_map_offsets'][mid:mid+2]
                names = f['power_port_map_names'][int(offsets[0]):int(offsets[1])]
                indices = f['power_port_map_indices'][int(offsets[0]):int(offsets[1])]
                mapping = {k.decode(): int(v) for k, v in zip(names, indices)}
                assert mapping == p._q_metadata[4], 'carrier-port indexing differs'
                a, n = int(e['power_offset']), int(e['power_length'])
                assert e['power_cols'] == 1
                powers = f['power_values'][a:a+n]
                ratios = power_ratios(powers, p._q_metadata, p.power_thresholds)
                assert np.all(np.isfinite(ratios)) and np.all(ratios >= 0)
                rows.append((ti, x, [float(e['loss']), *np.log1p(ratios)], e['unique_hash'].decode(), correction))
            assert objective.eval_count == 0
        vocabulary = sorted({r for s in schemas for r in s['roles']})
        role_indices = {r:i for i,r in enumerate(vocabulary)}
        raw, physical, labels, ids, split = [], [], [], [], []
        for ti, x, y, uid, correction in rows:
            schema = schemas[ti]; bounds = np.asarray(schema['bounds'])
            values = np.zeros(len(vocabulary)); mask = values.copy()
            # Mechanistic encodings supplement normalized values, with explicit masks.
            physics = np.zeros((len(vocabulary), 3))
            for j, role in enumerate(schema['roles']):
                k = role_indices[role]; mask[k] = 1
                values[k] = (x[j]-bounds[0,j])/(bounds[1,j]-bounds[0,j])
                prop = role[0][1]
                if prop in ('angle','tuning'):
                    physics[k,:2] = [np.sin(np.deg2rad(x[j])), np.cos(np.deg2rad(x[j]))]
                elif prop == 'reflectivity':
                    physics[k,:2] = [np.sqrt(x[j]), np.sqrt(1-x[j])]
                elif prop in ('mass','length','power'):
                    physics[k,2] = np.log1p(x[j])/np.log1p(bounds[1,j])
            t = schema['topology']; inside, outside = t.split('-')
            topology_features = np.r_[np.eye(8)[[ord(c)-65 for c in inside]].ravel(),
                                      np.eye(4)[['LSDH'.index(c) for c in outside]].ravel()]
            r = np.r_[values, mask, topology_features]
            raw.append(r); physical.append(np.r_[r, physics.ravel()]); labels.append(y)
            ids.append(uid); split.append(0 if ti < 2 else ti-1)
        y = np.asarray(labels)
        np.savez_compressed(out/'data.npz', raw=np.asarray(raw,dtype=np.float32),
            physical=np.asarray(physical,dtype=np.float32), y=y, split=np.array(split), ids=np.array(ids))
        manifest = dict(experiment='EXP-099', topologies=[t.decode() for t in topologies], topology_seed=None,
            selection='four largest topology groups by count, lexical tie break; first two train, third validation, fourth test',
            objective_evaluations=0, frequencies=50, designs=len(rows), schemas=schemas,
            vocabulary=vocabulary, split_counts=np.bincount(split).tolist(),
            ancestry_gate='every recorded parent exists and has same topology',
            targets=['stored_loss','log1p(max_hard/limit)','log1p(max_soft/limit)','log1p(max_detector/limit)'],
            max_power_ratios=np.expm1(y[:,1:]).max(0).tolist(),
            corrected_parameters=sum(len(r[4]['corrections']) for r in rows),
            corpus_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            data_sha256=hashlib.sha256((out/'data.npz').read_bytes()).hexdigest())
        (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
        print(json.dumps({k:v for k,v in manifest.items() if k not in ('schemas','vocabulary')}))

if __name__ == '__main__': main()
