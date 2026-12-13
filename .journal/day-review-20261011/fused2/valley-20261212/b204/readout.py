import json,glob,os,math
RAW=".journal/day-review-20261011/fused2/data/lab/raw"
def load(b):
    out={}
    for d in glob.glob(f"{RAW}/{b}/r4-c*"):
        if not os.path.isdir(d): continue
        r=json.load(open(d+"/result.json")); c=int(os.path.basename(d).split("-")[1][1:]); out[c]=r
    return out
def at(curve,x):
    v=None
    for a,b in curve:
        if a<=x: v=b
        else: break
    return v
def cut(r):
    for p in r["phase_log"]:
        if p["phase"]=="halving": return p["t"]
B204,B177,B173,B163=load("b204-i075-r4-fer"),load("b177-i075-r4-fer"),load("b173-i075-r4-fer"),load("b163-i075-r4-fer") if os.path.isdir(f"{RAW}/b163-i075-r4-fer") else {}
print("case  cut204  cut177 | atcut204 atcut177 | end204 end177 | end204-adj  | evals204/177 | status")
rows=[]
for c in range(1,11):
    a,b,z=B204[c],B177[c],B173[c]
    q=768*2000
    ac,bc=at(a["curve_queries"],q),at(b["curve_queries"],q)
    adj=at(a["curve"],14400-cut(z))
    rows.append((c,ac,bc,a["best"],b["best"],adj))
    print(f"c{c:<3} {cut(a):7.0f} {cut(b):7.0f} | {ac:+.3f}  {bc:+.3f} | {a['best']:+.3f} {b['best']:+.3f} | {adj:+.3f} | {a['eval_count']/1e6:.2f}/{b['eval_count']/1e6:.2f}M | {a['status']} {b['status']} fall={a['secular_fallbacks']}")
def m(i,cs): v=[r[i]-r[i+1] for r in rows if r[0] in cs]; n=len(v); mu=sum(v)/n; sd=(sum((x-mu)**2 for x in v)/(n-1))**.5; return mu,sd/n**.5,sum(x<0 for x in v),n
for name,cs in [("c3-c10",range(3,11)),("c1-c10",range(1,11))]:
    for lab,i in [("at cut",1),("end",3)]:
        mu,se,w,n=m(i,cs); print(f"{name} {lab}: 204-177 = {mu:+.3f} ± {se:.3f}; 204 deeper on {w}/{n}")
    print(name, "mean end 204", sum(r[3] for r in rows if r[0] in cs)/len(cs), "177", sum(r[4] for r in rows if r[0] in cs)/len(cs), "204 adj", sum(r[5] for r in rows if r[0] in cs)/len(cs))
if B163: print("b163 donor mean", sum(B163[c]["best"] for c in range(1,11))/10)
