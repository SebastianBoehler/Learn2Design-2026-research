import json
R=[json.loads(l) for l in open('preflight-scan.jsonl')]
for case in sorted({r['case'] for r in R}):
    rr=[r for r in R if r['case']==case]
    H={(r['d_srm'],r['d_arm']):r for r in rr if r['mass']==200}
    base=H[(0.0,0.0)]['loss']; hf=[r for r in H.values() if r['feasible']]
    hb=min(hf,key=lambda r:r['loss'])
    print(case,'rows',len(rr),'start',round(base,4),'best heavy',round(hb['loss'],4),'at',hb['d_srm'],hb['d_arm'],'feasible',sum(r['feasible'] for r in rr),'/',len(rr))
    for g in sorted({r['group'] for r in rr}-{'heavy'}):
        for m in (10,1,0.1,0.01):
            s=[r for r in rr if r['group']==g and r['mass']==m and r['feasible'] and (r['d_srm'],r['d_arm']) in H]
            if not s: print('  ',g,m,'none feasible'); continue
            b=min(s,key=lambda r:r['loss']); h=H[(b['d_srm'],b['d_arm'])]
            d=[r['loss']-H[(r['d_srm'],r['d_arm'])]['loss'] for r in s]
            print('  %-8s m=%-5s best %+.4f at srm %+g arm %+g (heavy there %+.4f) | light-heavy at same detuning: min %+.4f median %+.4f, lighter wins %d/%d'%(g,m,b['loss'],b['d_srm'],b['d_arm'],h['loss'],min(d),sorted(d)[len(d)//2],sum(x<0 for x in d),len(d)))
