import math, random, sys
W=1600
def fine(x):
    G=lambda c,d,w: d*math.exp(-((x-c)/w)**2)
    y=120+22*math.sin(x/61)+10*math.sin(x/17+0.5)
    y+=G(170,110,75)+G(440,150,85)+G(720,85,60)+G(1040,105,130)+G(1040,150,32)+G(1370,125,75)
    return 0.8*max(30,min(430,y))
N=15; step=W/(N-1)
V=[(i*step,fine(i*step)) for i in range(N)]
def coarse(x):
    i=min(int(x//step),N-2); (x0,y0),(x1,y1)=V[i],V[i+1]; t=(x-x0)/(x1-x0); return y0+t*(y1-y0)
bas=[i for i in range(N) if (i==0 or V[i][1]>V[i-1][1]) and (i==N-1 or V[i][1]>V[i+1][1])]
def flow(x):
    i=min(int(x//step),N-2); j=i if V[i][1]>V[i+1][1] else i+1
    pts=[(x,coarse(x))]
    while True:
        pts.append(V[j]); nb=[k for k in (j-1,j+1) if 0<=k<N and V[k][1]>V[j][1]]
        if not nb: return pts,j
        j=max(nb,key=lambda k:V[k][1])
random.seed(7); CL=[(150,40),(420,45),(700,40),(1060,50),(1330,40)]
xs=[min(W-15,max(15,random.gauss(c,s))) for c,s in CL for _ in range(9)]+[random.uniform(15,W-15) for _ in range(5)]; random.shuffle(xs)
count={b:0 for b in bas}; drops=[]
for n,x in enumerate(xs):
    pts,b=flow(x); count[b]+=1
    drops.append(("M%.0f,-60 "%x+" ".join("L%.0f,%.0f"%(px,py-7) for px,py in pts),n,b))
def pool(b,frac):
    yb=V[b][1]; l=b
    while l>0 and V[l-1][1]<=V[l][1]: l-=1
    r=b
    while r<N-1 and V[r+1][1]<=V[r][1]: r+=1
    rim=max(V[l][1],V[r][1]); level=yb-frac*(yb-rim); poly=[]; k=b
    while k>0 and V[k-1][1]>level: k-=1
    (x0,y0),(x1,y1)=V[max(k-1,0)],V[k]
    poly.append((x0+(level-y0)/(y1-y0)*(x1-x0),level) if k>0 else (V[0][0],level)); m=k; k=b
    while k<N-1 and V[k+1][1]>level: k+=1
    poly+= [V[q] for q in range(m,k+1)]
    if k<N-1:
        (x0,y0),(x1,y1)=V[k],V[k+1]; poly.append((x0+(level-y0)/(y1-y0)*(x1-x0),level))
    else: poly.append((V[-1][0],level))
    return poly
keep=sorted(bas,key=lambda b:-V[b][1])[:2]
P=lambda pts:" ".join("%.0f,%.0f"%p for p in pts)
fine_d="M"+" L".join("%.0f,%.1f"%(x,fine(x)) for x in range(0,W+1,5))
coarse_d="M"+" L".join("%.0f,%.0f"%v for v in V)
def window(b,h=125):
    cx=V[b][0]; return "M"+" L".join("%.0f,%.1f"%(x,fine(x)) for x in range(int(max(0,cx-h)),int(min(W,cx+h))+1,3))
def bottom(b):
    bx=max(range(int(V[b][0]-110),int(V[b][0]+110)),key=fine); return bx,fine(bx)
VB='viewBox="0 -60 1600 440" width="1600" height="440"'
o=[]; a=o.append
a('<section id="rain" class="rainslide">')
a('<h2>Explore first: many starts on a coarse landscape</h2>')
a('<div style="position:relative; width:1664px; height:440px;">')
# base
a('<svg aria-label="A loss landscape: faintly at full detail and as a coarse low-poly outline. Balls are dropped in clusters where solved designs sit, plus a few at random, and each rolls downhill along the coarse outline into its valley." %s style="position:absolute; left:32px; top:0;">'%VB)
a('<style>@keyframes rd{0%{offset-distance:0%;opacity:0}8%{opacity:1}100%{offset-distance:100%;opacity:1}}.d{offset-rotate:0deg;animation:rd 1.6s cubic-bezier(.5,0,.8,1) both}</style>')
a('<path d="%s" fill="none" stroke="#E5E7EB" stroke-width="3"/>'%fine_d)
a('<path d="%s" fill="none" stroke="#4B5563" stroke-width="5" stroke-linejoin="round"/>'%coarse_d)
for x,y in V: a('<circle cx="%.0f" cy="%.0f" r="7" fill="#4B5563"/>'%(x,y))
for d,n,_b in drops: a('<circle class="d" r="7" fill="#64748B" style="offset-path:path(\'%s\');animation-delay:%.2fs"/>'%(d,0.3+n*0.04))
a('</svg>')
# layer 1: stop the ones stuck high
a('<div class="fragment rainlayer" data-fragment-index="1" style="position:absolute; left:32px; top:0; width:1600px; height:440px;">')
a('<svg aria-label="Balls that settled in shallow valleys are stopped and greyed out with a cross; balls in the two deepest valleys keep going, and two stopped balls restart next to the best." %s>'%VB)
a('<rect x="0" y="-60" width="1600" height="440" fill="#FFFFFF"/>')
a('<path d="%s" fill="none" stroke="#E5E7EB" stroke-width="3"/>'%fine_d)
a('<path d="%s" fill="none" stroke="#4B5563" stroke-width="5" stroke-linejoin="round"/>'%coarse_d)
for b in bas:
    k=count[b]
    if k==0: continue
    for q in range(k):
        off=(q-(k-1)/2)*13; x=V[b][0]+off; y=coarse(x)-9
        a('<circle cx="%.0f" cy="%.0f" r="7" fill="%s"/>'%(x,y,"#111827" if b in keep else "#CBD5E1"))
    if b not in keep:
        x,y=V[b][0],min(coarse(V[b][0]+o) for o in (-(k-1)*6.5,0,(k-1)*6.5))-40
        a('<path d="M%.0f,%.0f l14,14 m0,-14 l-14,14" stroke="#64748B" stroke-width="3.5"/>'%(x-7,y-7))
t=keep[0]; near=sorted([b for b in bas if b not in keep and count[b]],key=lambda b:abs(V[b][0]-V[t][0]))[:2]
for b0,side in zip(near,(-1,1)):
    x0,y0=V[b0][0],coarse(V[b0][0])-30; x1=V[t][0]+side*42; y1=coarse(x1)-9
    a('<path d="M%.0f,%.0f Q%.0f,%.0f %.0f,%.0f" fill="none" stroke="#A51E37" stroke-width="3" stroke-dasharray="10 8"/>'%(x0,y0,(x0+x1)/2,min(y0,y1)-110,x1,y1-12))
    a('<circle cx="%.0f" cy="%.0f" r="8" fill="#A51E37"/>'%(x1,y1))
a('</svg></div>')
# layer 2: dim + fine detail + bottoms
a('<div class="fragment rainlayer" data-fragment-index="2" style="position:absolute; left:32px; top:0; width:1600px; height:440px;">')
a('<svg aria-label="Everything but the two deepest valleys fades; there the full-detail landscape is drawn and the true bottom of the deepest valley is marked in red." %s>'%VB)
cuts=sorted((V[b][0]-125,V[b][0]+125) for b in keep); x0=0
for l,r in cuts:
    if l>x0: a('<rect x="%.0f" y="-60" width="%.0f" height="440" fill="#FFFFFF" opacity="0.72"/>'%(x0,l-x0))
    x0=r
if x0<W: a('<rect x="%.0f" y="-60" width="%.0f" height="440" fill="#FFFFFF" opacity="0.72"/>'%(x0,W-x0))
for b in keep: a('<path d="%s" fill="none" stroke="#111827" stroke-width="5"/>'%window(b))
sx,sy=bottom(keep[1]); bx,by=bottom(keep[0])
a('<circle cx="%d" cy="%.0f" r="12" fill="#111827"/>'%(sx,sy-10))
a('<circle cx="%d" cy="%.0f" r="17" fill="#A51E37"/>'%(bx,by-15))
a('</svg></div>')
a('<p class="small" style="position:absolute; left:864px; top:0; width:800px; text-align:right;">coarse outline: loss on 10 instead of 50 frequencies, about 5× cheaper per look</p>')
a('</div>')
a('<div class="cols">')
a('<div class="col"><h3>1 · Start at solved designs</h3><p>many balls where solved designs land, a few at random</p></div>')
a('<div class="col reveal fragment" data-fragment-index="1"><h3>2 · Race on the coarse grid</h3><p>stop the balls stuck high; restart a few next to the best</p></div>')
a('<div class="col reveal fragment" data-fragment-index="2"><h3 style="color:#A51E37;">3 · Check the best</h3><p>the best are checked on the full grid</p></div>')
a('</div>')
a('<aside>The picture from earlier, upgraded. Instead of dropping a few balls, we drop many: wherever a solved design from the library lands on the new landscape, plus a few at random. And we let them roll on a low-poly version of the landscape. Every design keeps all its parameters; we only measure its loss more coarsely, on a grid of 10 instead of 50 frequencies over the same band, which costs about a fifth and ranks designs almost exactly like the full grid (rank correlation above 0.99). After a while we stop following the balls stuck in shallow valleys and give their compute to the others; a few are restarted right next to the best. The survivors keep rolling on the coarse landscape and are checked on the full grid every 24th step; the best design is picked by its full-grid loss. The coarse map finds the right valley; the full-grid checks keep us honest about its depth. After the challenge we tested this on all ten final-round topologies at the full four hours: spending the first 40 percent of the budget on this stage before committing ended at −0.66 against −0.53 for our submitted method, deeper on 8 of 10. A natural next step is to search in fewer dimensions: a learned low-dimensional design space would make each look cheaper still.</aside>')
a('</section>')
open(sys.argv[1],'w').write("\n".join(o)+"\n")
