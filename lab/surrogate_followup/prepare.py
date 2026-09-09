"""Freeze 16 train, four validation and eight test topology groups without evaluation."""
import collections,hashlib,json
from pathlib import Path
import h5py,numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem
from lab.corpus_bounds import prepare_bounded_donor
from lab.corpus_transfer import role_key
from lab.surrogate_pilot.data import power_ratios
from .features import encode


def main():
    source=Path('dataset/dataset.h5');out=Path('run_data/exp100/input');out.mkdir(exist_ok=False)
    schemas=[];rows=[];excluded=[]
    with h5py.File(source) as f:
        entries=f['entries'][:];counts=collections.Counter(entries['topology_string'])
        topologies=[t for t,_ in sorted(counts.items(),key=lambda kv:(-kv[1],kv[0]))[:28]]
        ancestry={e['unique_hash']:e for e in entries}
        for e in entries:
            parent=e['initialized_from']
            if parent:assert parent in ancestry and ancestry[parent]['topology_string']==e['topology_string']
        for ti,t in enumerate(topologies):
            selected=entries[entries['topology_string']==t]
            assert set(selected['size'])=={3}
            problem=UIFOProblem(size=3,topology=t.decode(),n_frequencies=50)
            objective=Objective(problem,max_evals=1,verbose=0);bounds=np.asarray(objective.bounds)
            schema=dict(topology=t.decode(),roles=[role_key(r) for r in objective.optimization_pairs],
                        bounds=bounds.tolist(),thresholds=problem.power_thresholds)
            schemas.append(schema)
            for e in selected:
                a,n=int(e['param_offset']),int(e['param_length'])
                x,correction=prepare_bounded_donor(f['bounded_params'][a:a+n],bounds)
                mid=int(e['power_map_id']);lo,hi=map(int,f['power_port_map_offsets'][mid:mid+2])
                mapping={k.decode():int(v) for k,v in zip(f['power_port_map_names'][lo:hi],f['power_port_map_indices'][lo:hi])}
                if mapping!=problem._q_metadata[4]:
                    excluded.append(dict(id=e['unique_hash'].decode(),topology=t.decode(),reason='noncanonical carrier indexing; parameter role ordering unverified'))
                    continue
                a,n=int(e['power_offset']),int(e['power_length']);assert e['power_cols']==1
                ratios=power_ratios(f['power_values'][a:a+n],problem._q_metadata,problem.power_thresholds)
                assert np.isfinite(ratios).all() and np.all(ratios>=0)
                rows.append((ti,x,[float(e['loss']),*np.log1p(ratios)],e['unique_hash'].decode(),len(correction['corrections'])))
            assert objective.eval_count==0
            print('prepared topology',ti+1,'rows',len(selected),flush=True)
    vocabulary=sorted({r for s in schemas for r in s['roles']})
    raw=[];physical=[];ys=[];ids=[];groups=[]
    for ti,x,y,uid,_ in rows:
        a,b=encode(schemas[ti],x,vocabulary);raw.append(a);physical.append(b);ys.append(y);ids.append(uid);groups.append(ti)
    groups=np.array(groups);split=np.where(groups<16,0,np.where(groups<20,1,2))
    assert min(np.bincount(groups))>=50
    y=np.asarray(ys)
    np.savez_compressed(out/'data.npz',raw=np.asarray(raw,dtype=np.float32),physical=np.asarray(physical,dtype=np.float32),
                        y=y,ids=np.array(ids),groups=groups,split=split)
    meta=dict(experiment='EXP-100',objective_evaluations=0,frequencies=50,topology_seed=None,
        topologies=[t.decode() for t in topologies],schemas=schemas,vocabulary=vocabulary,
        split_rule='count descending, lexical ties; ranks1-16 train,17-20 validation,21-28 test',
        split_counts=np.bincount(split).tolist(),group_counts=[16,4,8],
        ancestry_gate='all recorded parents exist and stay within topology',
        excluded=excluded,corrected_parameters=sum(r[4] for r in rows),max_power_ratios=np.expm1(y[:,1:]).max(0).tolist(),
        corpus_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        data_sha256=hashlib.sha256((out/'data.npz').read_bytes()).hexdigest())
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(json.dumps({k:v for k,v in meta.items() if k not in ['schemas','vocabulary','topologies']}))

if __name__=='__main__':main()
