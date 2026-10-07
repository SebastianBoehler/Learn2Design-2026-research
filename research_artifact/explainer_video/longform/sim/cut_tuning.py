from common import *
import os, subprocess
I=15
print('param',I,PAIRS[I],X0[I],'refl',PAIRS[I-1],X0[I-1],flush=True)
out=open('cuts.jsonl','a')
for dlt in [1e-5,3e-5,1e-4,3e-4,1e-3,3e-3,1e-2,3e-2,0.1,0.3,1.0,3.0,10.0,45.0,90.0]:
    x=X0.copy(); x[I]=X0[I]-dlt
    t=time.time(); r=ev(x); r.update(cut='tuning15', delta_deg=-dlt, param=str(PAIRS[I]), t=round(time.time()-t,1))
    print(r,flush=True); out.write(json.dumps(r)+'\n'); out.flush()
