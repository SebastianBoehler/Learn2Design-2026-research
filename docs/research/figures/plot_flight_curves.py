"""Plot observed right-continuous incumbent curves; no fitted landscape."""
import hashlib
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[3]
SOURCE=ROOT/'docs/research/evidence/2026-09-23-complete-incumbent-curves.json'
DEST=Path(__file__).resolve().parent
packet=json.loads(SOURCE.read_text())
styles={'N':('#202935','-',2.4),'U':('#0072B2','-',2.4),
        'RELAX':('#E69F00','--',1.5),'EXCHANGE':('#009E73','-.',1.5),
        'SPG':('#CC79A7',':',1.8),'MATURE':('#D55E00',(0,(5,2,1,2)),1.5)}
names={'N':'Native','U':'Fixed proposals'}
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                     'svg.fonttype':'none','axes.titleweight':'bold'})
fig,axes=plt.subplots(1,2,figsize=(10.4,4.9))
for ax,seed in zip(axes,(423,424),strict=True):
 for method,(color,ls,lw) in styles.items():
  row=next(r for r in packet['arms']+packet['controls']
           if r['assignment']['topology_seed']==seed and r['assignment']['method']==method)
  points=[(t/60,v) for t,v in row['improvements'] if t<=14400]
  assert points and points[-1][1]==row['loss']
  points.append((240,points[-1][1]))
  x,y=zip(*points)
  ax.step(x,y,where='post',label=names.get(method,method),color=color,ls=ls,lw=lw)
 ax.set(title=f'Reused case {seed}',xlabel='Scored time (minutes)',xlim=(0,240))
 ax.set_xticks([0,60,120,180,240]);ax.grid(axis='y',alpha=.17)
 ax.set_ylim((-.3,2.1) if seed==423 else (.12,.65))
 ax.text(.02,.98,'Early high losses outside displayed range',transform=ax.transAxes,
         va='top',fontsize=8,color='#666666')
axes[0].set_ylabel('Best physically feasible loss · lower is better')
axes[0].annotate('Fixed passes native\nafter 74.8 min',xy=(74.827,.42),xytext=(100,1.25),
                arrowprops={'arrowstyle':'->','color':'#0072B2'},color='#0072B2',fontsize=9)
axes[1].annotate('RELAX loses its lead\nafter 102.5 min',xy=(102.543,.19),xytext=(100,.31),
                arrowprops={'arrowstyle':'->','color':'#B77B00'},color='#B77B00',fontsize=9)
handles,labels=axes[0].get_legend_handles_labels()
fig.legend(handles,labels,loc='upper center',bbox_to_anchor=(.5,.91),ncol=6,frameon=False,fontsize=9)
fig.suptitle('Early progress does not settle the four-hour result',y=.99,fontsize=15,fontweight='bold')
fig.text(.5,.015,'Exact incumbent steps; separate vertical scales. Overnight scalar records verified; full local raw replay pending.',
         ha='center',fontsize=8,color='#555555')
fig.subplots_adjust(top=.78,bottom=.14,wspace=.22)
for ext in ('png','svg','pdf'):
 fig.savefig(DEST/f'2026-09-23-overnight-curves.{ext}',dpi=200,facecolor='white',bbox_inches='tight')
plt.close(fig)
(DEST/'2026-09-23-overnight-curves.provenance.json').write_text(json.dumps({
 'source':str(SOURCE.relative_to(ROOT)),'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
 'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 'transformation':'All strict improvements at or before 14400s; post-step interpolation; endpoint extended to horizon; axes cropped and labeled.',
 'scope':'Measured reused A100 cases; no smoothing, invented parameter path, or synthetic objective surface.'},indent=2)+'\n')
