"""Render measured and derived results from summarize.py."""
from matplotlib import pyplot as plt
from matplotlib.ticker import MaxNLocator
from summarize import ROOT, read

points=read('launches.csv')
summary=read('summary.csv')
costs=[r for r in read('costs.csv') if r['arm']=='ck']
ink,slate,bg='#142D40','#546876','#FAFAF7'
colors={'apex-pi':'#00776B','ud-pi':'#275DB8'}
plt.rcParams.update({'text.color':ink,'axes.labelcolor':ink,'axes.titlecolor':ink,
                     'xtick.color':slate,'ytick.color':slate,'pdf.fonttype':42})
fig,axes=plt.subplots(2,2,figsize=(12,8.5),facecolor=bg)
fig.subplots_adjust(left=.085,right=.96,top=.76,bottom=.175,wspace=.24,hspace=.48)
fig.text(.065,.941,'APPLE M5   /   24 GB      •      INKLING 2 MINI PI      /      14 DEC 2026',size=10,weight='bold',color=slate)
fig.text(.063,.866,'What does another GiB buy?',size=25,weight='bold')
for x,name,t in [(.065,'apex-pi','APEX NanoPlus'),(.255,'ud-pi','UD IQ3_XXS')]:
    fig.text(x,.816,'●  '+t,color=colors[name],size=11,weight='bold')
fig.text(.508,.816,'Dots show individual launches. Lines connect repeated settings.',size=10,color=slate)

for ax,(field,title) in zip(axes.flat,[
        ('code_http','Coding prompt   /   tokens per second'),
        ('allocated_gib','Splash allocation   /   GiB'),
        ('wall_min','21 questions   /   projected minutes'),
        ('gib_hours','21 questions   /   estimated GiB-hours')]):
    ax.set_facecolor(bg)
    for s in ax.spines.values():s.set_visible(False)
    ax.grid(axis='y',color='#DDE4E2',lw=.8)
    ax.axvspan(13.955,14.045,color='#E6ECEC')
    ax.tick_params(length=0,pad=6)
    ax.set_title(title,loc='left',size=13,weight='bold',pad=10)
    ax.set_axisbelow(True)
    ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
    ax.set_xlim(13.13,15.12)
    ax.set_xticks([13.25,13.5,13.75,14,14.25,14.5,14.75,15],['13.25','','13.75','14','14.25','14.5','','15'])
    if field in ('wall_min','gib_hours'): ax.set_xlabel('Memory cap (GiB)',labelpad=7)
    for name,color in colors.items():
        def series(rows,repeat=True):
            for r in rows:
                cap=float(r['cap_gib'])
                if r['model']==name and (not repeat or cap in (13.25,14,14.5,15)):
                    yield cap,float(r[field])
        measured=field in ('code_http','allocated_gib')
        main=summary if measured else costs
        line=list(series(main))
        if line: ax.plot(*zip(*line),color=color,lw=2,marker='o',ms=4)
        if measured:
            dots=list(series(points,False))
            if dots: ax.scatter(*zip(*dots),s=31,c=color,ec=bg,lw=.8,zorder=4)
        else:
            for x,y in series(main,False):
                ax.scatter(x,y,fc=color if x==14 else bg,ec=color,lw=1.6,s=50,zorder=4)
fig.text(.065,.072,'The shaded 14G cap anchors the measured checker runs. Other times assume unchanged output lengths and overhead.',size=10,color=slate)
fig.text(.065,.041,'GiB-hours use post-generation allocation as a proxy for average memory. Single-launch probes are shown separately.',size=10,color=slate)
for ext in ['png','pdf']:
    fig.savefig(ROOT/f'sensitivity.{ext}',dpi=165)
