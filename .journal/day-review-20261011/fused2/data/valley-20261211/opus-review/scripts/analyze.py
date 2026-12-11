import json, sys, numpy as np
ref={r['case']:r for r in json.load(open(sys.argv[1]))}
out={}
for path in sys.argv[2:]:
    other={r['case']:r for r in json.load(open(path))}
    rows=[]
    for c,o in other.items():
        r=ref[c]; ga,gb=np.array(r['grad'][0]),np.array(o['grad'][0])
        rows.append(dict(case=c, ref_loss=r['loss'][0], other_loss=o['loss'][0], loss_abs=abs(r['loss'][0]-o['loss'][0]),
            grad_rel=float(np.linalg.norm(ga-gb)/np.linalg.norm(ga)), grad_cos=float(ga@gb/np.linalg.norm(ga)/np.linalg.norm(gb)),
            feas_ref=r['feas'][0], feas_other=o['feas'][0]))
    out[path]=rows
for name,src in [('ref',ref)]+[(p,{r['case']:r for r in json.load(open(p))}) for p in sys.argv[2:]]:
    sc=[]
    for c,r in src.items():
        s=np.array(r['sens']); pm=s[1:17]; mm=s[17:33]
        sc.append(dict(case=c, recorded=r['recorded'], at_y0=s[0], direct=r['direct_sens'], feas0=r['feas'][0],
                       pen0=r['pen'][0], std_1e12=float(np.std(np.concatenate([pm,mm]))),
                       std_pairmean=float(np.std((pm+mm)/2)), max_dev_1e12=float(np.max(np.abs(np.concatenate([pm,mm])-s[0]))),
                       dev_1e8=float(np.max(np.abs(s[33:37]-s[0]))), dev_1e6=float(np.max(np.abs(s[37:41]-s[0])))))
    out['roughness:'+name]=sc
json.dump(out,open('summary.json','w'),indent=1)
for k,v in out.items():
    print('==',k)
    for row in v: print({a:(round(b,12) if isinstance(b,float) else b) for a,b in row.items()})
