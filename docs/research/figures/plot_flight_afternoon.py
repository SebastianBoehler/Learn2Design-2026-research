"""Source-bound completed and live incumbent plots; no extrapolated live tails."""
import hashlib
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[3]
DEST=Path(__file__).resolve().parent
SOURCE=ROOT/'docs/research/evidence/2026-09-23-flight-afternoon-curves.json'
BASE=ROOT/'docs/research/evidence/2026-09-23-complete-incumbent-curves.json'
packet=json.loads(SOURCE.read_text());controls=json.loads(BASE.read_text())['controls']
style={'N':('#343B45','--',1.8),'U':('#0072B2','--',2.),
       'DE':('#CC79A7','-',2.),'COUPLING':('#D55E00','-',2.2),'JOINT':('#009E73','-',2.2)}
labels={'N':'Native Adam','U':'Fixed proposals','DE':'DE','COUPLING':'COUPLING','JOINT':'JOINT'}
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,
                     'svg.fonttype':'none','axes.titleweight':'bold'})

def rows(seed):
    out=[a for a in controls+packet['arms'] if a['assignment']['topology_seed']==seed]
    assert len(out)==5 and len({a['identity']['base_hash'] for a in out})==1
    return {a['assignment']['method']:a for a in out}

def line(ax,row,method,end):
    points=[(t/60,v) for t,v in row['improvements'] if t<=end]
    assert points and all(points[i][1]>points[i+1][1] for i in range(len(points)-1))
    if points[-1][0]<end/60:points.append((end/60,points[-1][1]))
    x,y=zip(*points);color,ls,lw=style[method]
    ax.step(x,y,where='post',label=labels[method],color=color,ls=ls,lw=lw)
    ax.scatter(x[-1],y[-1],color=color,s=18,zorder=5)
    return y[-1]

def finish(fig,name,foot):
    fig.text(.5,.015,foot,ha='center',fontsize=8,color='#555555')
    for ext in ('png','svg','pdf'):
        fig.savefig(DEST/f'{name}.{ext}',dpi=190,facecolor='white',bbox_inches='tight')
    plt.close(fig)

r=rows(423)
fig,axes=plt.subplots(1,2,figsize=(11.4,4.9))
for ax in axes:
    for m in style:line(ax,r[m],m,14400)
    ax.set(xlabel='Scored time (minutes)',xlim=(0,240));ax.set_xticks([0,60,120,180,240])
    ax.grid(axis='y',alpha=.18)
axes[0].set(title='Full horizon · early losses above 2.6 cropped',ylim=(-.3,2.6),ylabel='Best physically feasible loss · lower is better')
axes[1].set(title='Same curves · detailed loss range',ylim=(-.27,.65))
axes[0].axvline(120,color='#D55E00',alpha=.3,lw=1)
axes[0].annotate('Full reflectivity range\nrestored at 120 min',xy=(120,1.38),xytext=(134,2.0),
                 fontsize=9,color='#B54600',arrowprops={'arrowstyle':'->','color':'#B54600'})
for m in style:
    value=r[m]['loss'];axes[1].annotate(f'{value:.4f}',xy=(240,value),xytext=(5,0),
                                      textcoords='offset points',va='center',color=style[m][0],fontsize=9)
h,l=axes[0].get_legend_handles_labels();fig.legend(h,l,loc='upper center',bbox_to_anchor=(.5,.92),ncol=5,frameon=False)
fig.suptitle('Topology 423 · all three new four-hour runs completed and validated',y=.995,fontsize=14,fontweight='bold')
fig.subplots_adjust(top=.77,bottom=.15,wspace=.23,right=.94)
finish(fig,'2026-09-23-flight-423','Exact feasible incumbent steps. Native/fixed are matched historical controls; submission 213 is not a control on this case.')

r=rows(424);horizon=max(a['observed_until_seconds'] for a in packet['arms'][3:]);minutes=horizon/60
fig,ax=plt.subplots(figsize=(10.2,4.5))
for m in style:
    end=horizon if m in ('N','U') else r[m]['observed_until_seconds']
    value=line(ax,r[m],m,end)
    # Endpoint values are in the legend to avoid overlapping close live curves.
    ax.lines[-1].set_label(f'{labels[m]}  {value:.4f}')
ax.set(xlabel='Scored time (minutes)',ylabel='Best physically feasible loss · lower is better',
       xlim=(0,minutes+.7),ylim=(.36,2.5),title='Topology 424 · live prefixes only, approximately 19–20 minutes')
ax.grid(axis='y',alpha=.18);ax.legend(loc='upper right',frameon=False,fontsize=9)
ax.text(.015,.96,'Early losses above 2.5 cropped',transform=ax.transAxes,va='top',fontsize=8,color='#666666')
fig.subplots_adjust(bottom=.19,top=.86)
finish(fig,'2026-09-23-flight-424-live','Snapshot '+packet['at'][:19]+' UTC. Live event timestamps; native screen first shown at search start. No four-hour extrapolation.')
(DEST/'2026-09-23-flight-afternoon.provenance.json').write_text(json.dumps({
    'snapshot_at':packet['at'],'inputs':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in (SOURCE,BASE)},
    'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'transform':'Post-step incumbent curves; live tails end at last observed event; controls truncated to live horizon; vertical cropping labeled.',
    'limits':'One optimizer seed per reused topology; raw array download/local replay pending; no current-submission comparison on 423/424.'},indent=2)+'\n')
