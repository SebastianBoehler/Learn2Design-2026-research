"""Re-score GraviTune simplified graphs with and without vacuum at open circulator ports (Oct 19 study).

differometor 0.0.5 injects vacuum at unused mirror/beamsplitter ports only; vacfix.py adds it at unused
directional_beamsplitter ports. Uses tools/gravitune_rescore.evaluate_graph (competition objective).

    python prune_vacuum_rescore.py --gt GT_DIR --runs simp_list.json --range 0:50 --out vac_0_50.jsonl
"""
import argparse, json, os, sys

import h5py
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, '..', '..', '..', 'tools'))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--gt', required=True); ap.add_argument('--runs', required=True)
    ap.add_argument('--range', default='0:150'); ap.add_argument('--out', required=True)
    a = ap.parse_args()
    sys.path.insert(0, a.gt + '/examples')
    import h5_json as h5j
    import gravitune_rescore as gr
    import vacfix
    items = json.load(open(a.runs))
    lo, hi = map(int, a.range.split(':'))
    for i, r in list(enumerate(items))[lo:hi]:
        with h5py.File(f"{a.gt}/files/{r['file']}") as h:
            run = h['runs'][r['run']]
            q = h5j.read_h5_json(run['setup_graph'])
            q = json.loads(q) if isinstance(q, str) else q
            raw = np.asarray(h5j.read_h5_json(run['best_parameters']), float).ravel()
            bounds = h5j.read_h5_json(h['experiment_data'])['parameter_type_bounds']
        n_dbs = sum(v['component'] == 'directional_beamsplitter' for v in q['nodes'].values())
        out = dict(idx=i, file=r['file'], stored=r['loss'], n_dbs=n_dbs)
        try:
            vacfix.disable(); s = gr.evaluate_graph(q, raw, bounds)
            vacfix.enable(); v = gr.evaluate_graph(q, raw, bounds)
            out.update(stock=s.get('rescored'), vac=v.get('rescored'), vac_feasible=v.get('feasible'))
        except Exception as ex:  # record and continue
            out['error'] = repr(ex)[:150]
        print(json.dumps(out), flush=True)
        with open(a.out, 'a') as fh:
            fh.write(json.dumps(out) + '\n')


if __name__ == '__main__':
    main()
