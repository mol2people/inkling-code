"""Rebuild the laptop comparison from archived scores. No inference or grading."""
import base64
import csv
import json
import sys
from pathlib import Path
from statistics import median
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.ticker import MaxNLocator
import before_after as ba

ROOT = Path(__file__).resolve().parent
DOCS = ROOT.parents[3] / 'GemmaChat/docs'
def read(file):
    with (ROOT / file).open() as f:
        return list(csv.DictReader(f))

def write(file, rows):
    with (ROOT / file).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

raw = read('paired.csv')
scores = {(r['family'], r['quant']):r for r in raw}
metrics = dict(aime25='AIME 2025',gpqa='GPQA Diamond',lcb6='LiveCodeBench v6',
               tb21='Terminal-Bench 2.1',deep11='DeepSWE 1.1')
Q,I,W = 'Qwen4','Inkling','Qwen3.8'
names = {Q:'Qwen4 35B',I:'Inkling 2 Mini',W:'Qwen3.8 27B'}
def val(f,q,m):
    return float(scores[f,q][m])
def interp(f,m,size,a,b):
    t = (size-val(f,a,'main_gb'))/(val(f,b,'main_gb')-val(f,a,'main_gb'))
    assert 0 <= t <= 1
    return (1-t)*val(f,a,m)+t*val(f,b,m)

rows = []
def add(f,label,kind,m,x,y,ends=()):
    rows.append(dict(model=names[f],quant=label,benchmark=metrics.get(m,m),before=x,
                     after=round(y,3),low=min(ends,default=''),high=max(ends,default=''),kind=kind))
for m in metrics:
    add(Q,'BF16 → GSQ IQ3_XXS','Measured',m,val(Q,'BF16',m),val(Q,'IQ3_XXS',m))
add(Q,'BF16 → GSQ IQ3_XXS','Measured','BFCL multi-turn',56.5,49.2)
for m,x,y in [('HumanEval',90,86.7),('GSM8K',97.8,96.7)]:
    add(I,'Q8 → UD IQ3_XXS','Measured',m,x,y)
for f,a,b,size,kind,label in [(W,'UD-Q2_K_XL','UD-IQ3_S',10.93486,'Interpolated','BF16 → UD IQ3_XXS'),
                              (I,'IQ3_XXS','IQ3_S',10.98155,'Proxy','Release → APEX via GSQ')]:
    for m in ['lcb6','gpqa','aime25']:
        add(f,label,kind,m,val(f,'BF16' if f==W else 'Released',m),interp(f,m,size,a,b),
            [val(f,j,m) for j in (a,b)])
write('estimates.csv',rows)
def projected(f,m):
    return next(r['after'] for r in rows if r['model']==names[f] and r['benchmark']==metrics[m])

def local_data():
    base=DOCS/'paper-eval-2026-12-12'
    apex=DOCS/'inkling-apex-2026-12-14'
    code=DOCS/'coding-2026-12-13'
    items=[]
    for name,file in [('Inkling UD','inkling'),('Qwen4','qwen4'),('Swift Qwen4','swift-qwen4'),
                      ('Inkling APEX',None),('Bonsai','bonsai-splash-1.8.1'),
                      ('Nanbeige','nanbeige'),('LFM3 STEM','lfm3-stem')]:
        for task in ('coding','paper'):
            if task=='coding' and name in ('Bonsai','Nanbeige','LFM3 STEM'): continue
            key='passed' if task=='coding' else 'correct'
            src=code if task=='coding' else base
            tag=file if task=='coding' or name!=Q else 'qwen4-splash-1.8.1'
            p=src/f'results-{tag}.jsonl' if file else apex/f'results-{task}.jsonl'
            for line in p.read_text().splitlines():
                r=json.loads(line)
                if task=='coding' and file:
                    tag={'Inkling UD':'Inkling','Swift Qwen4':'Swift_Qwen4',Q:Q}[name]
                    original=Path.home()/'models/coding-run'/f"{tag}-{r['id']}.json"
                    seconds=json.loads(original.read_text())['seconds']
                    assert abs(seconds-r['seconds']) < 1, (original,seconds,r['seconds'])
                    r['seconds']=seconds
                items.append(dict(model=name,task=task,id=r['id'],passed=int(r[key]),
                                  seconds=r['seconds'],peak_gb=r['peak_gb']))
    write('local.csv',items)

if __name__ == '__main__' and '--refresh' in sys.argv:
    local_data()
local = read('local.csv')
for t in ['coding','paper']:
    for n in dict.fromkeys(r['model'] for r in local if r['task']==t):
        group=[r for r in local if r['task']==t and r['model']==n]
        print(t,n,len(group),sum(int(r['passed']) for r in group),median(float(r['seconds']) for r in group))

INK,GRAY,BG=ba.INK,ba.MUTED,ba.BG
blue,teal,orange=[ba.COLORS[names[k]] for k in (Q,I,W)]
violet='#8457A5'
colors={Q:blue,W:orange,I:teal,'Inkling UD':teal,'Inkling APEX':'#298D89','Swift Qwen4':violet}
def page(num,headline,sub):
    fig=plt.figure(figsize=(13,9),facecolor=BG)
    fig.text(.067,.941,'ON THE M5     /     24 GB                                    MODEL COMPARISON     •     DEC 2026',size=10,weight='bold',color=GRAY)
    fig.text(.94,.941,num,ha='right',size=11,color=GRAY)
    fig.text(.065,.864,headline,size=25,weight='bold')
    fig.text(.067,.815,sub,size=12,color=GRAY)
    return fig

def drawaxes(fig,x,w,title,desc,y=.27,h=.43):
    ax=fig.add_axes((x,y,w,h),facecolor=BG)
    for s in ax.spines.values():s.set_visible(False)
    ax.grid(axis='y',color='#DDE4E2',lw=.8)
    ax.tick_params(length=0,pad=8,colors=GRAY)
    ax.set_axisbelow(True)
    ax.text(0,1.14,title,transform=ax.transAxes,weight='bold',size=15)
    ax.text(0,1.065,desc,transform=ax.transAxes,size=10,color=GRAY)
    return ax

def footer(fig,main,notes):
    fig.text(.067,.127,main,size=12,weight='bold')
    fig.text(.067,.087,notes,size=10,color=GRAY,va='top',linespacing=1.5)

def save(fig,key,book):
    book.savefig(fig)
    for ext in ['png','pdf']:
        fig.savefig(ROOT/f'{key}.{ext}',dpi=180)
    plt.close(fig)

def frontier(ax,points):
    best=-1
    front=[]
    for x,y in sorted(points,key=lambda p:(p[0],-p[1])):
        if y>best:
            front.append((x,y))
            best=y
    ax.step(*zip(*front),where='post',lw=1.8,color=INK,zorder=2)
    return front

def label(ax,x,y,t,c,dx=7,dy=7):
    ax.annotate(t,(x,y),xytext=(dx,dy),textcoords='offset points',color=c,fontsize=10,
                ha='left' if dx>=0 else 'right',va='center',weight='bold')

def mac(book):
    fig=page('01 / 07','Qwen4 finishes sooner. Inkling UD solves more.',
             'Observed on this Mac  •  Each step shows the best score available at a given median wait.')
    for j,(task,total) in enumerate([('coding',20),('paper',15)]):
        ax=drawaxes(fig,.085+j*.466,.39,['Wearable-data code','Questions about papers'][j],
                    ['20 tasks   /   no execution   /   600 s limit','15 tasks   /   PDF tools   /   300 s limit'][j])
        pts=[]
        for name in dict.fromkeys(r['model'] for r in local if r['task']==task):
            g=[r for r in local if r['model']==name and r['task']==task]
            if len(g)!=total:continue
            assert len({r['id'] for r in g})==total
            x=median(float(r['seconds']) for r in g)
            y=sum(int(r['passed']) for r in g)
            pts.append((x,y))
            c=colors.get(name,GRAY)
            ax.scatter(x,y,c=c,s=105,ec=BG,lw=1.6,zorder=4)
            dx,dy=((-9,12) if name=='Inkling UD' and not j else (8,11))
            if j:
                dx,dy={'Qwen4':(-5,15),'Inkling APEX':(48,-1),'Nanbeige':(-10,1),
                       'Swift Qwen4':(8,-5),'Inkling UD':(8,3)}.get(name,(8,9))
            label(ax,x,y,f'{name}   {y}',c,dx,dy)
        frontier(ax,pts)
        ax.set(xlim=(0,[164,260][j]),ylim=[(10,20),(4,15)][j],
               xlabel='Median seconds per question   ←   faster',ylabel='Correct answers')
        ax.xaxis.labelpad=12
        ax.yaxis.set_major_locator(MaxNLocator(integer=True,nbins=6))
    footer(fig,'On coding, Inkling UD gained 3 solves for 36 extra minutes across 20 questions.',
           'APEX stopped at 15 coding tasks. On those same 15, UD passed 14, APEX and Qwen4 passed 13, and Swift passed 11.\nGemmaChat archives, 13–14 Dec. One attempt per item. Swift used extra high effort. Device load and prompt settings varied.')
    save(fig,'mac_frontiers',book)

def storage(book):
    fig=page('04 / 07','Which smaller files earn their space?',
             'Each step is the highest measured score up to that file size. Hollow diamonds are laptop estimates, excluded from the steps.')
    for j,m in enumerate(['lcb6','gpqa']):
        ax=drawaxes(fig,.086+.465*j,.39,metrics[m],['Standalone coding   /   pass rate (%)','Science questions   /   accuracy (%)'][j])
        pts=[]
        for f in [I,Q,W]:
            group=[r for r in raw if r['family']==f and r['main_gb'] and float(r['main_gb'])<18]
            for r in group:
                x,y=float(r['main_gb']),float(r[m])
                pts.append((x,y))
                ax.scatter(x,y,s=56,marker='s' if r['quant'].startswith('UD') else 'o',
                           c=colors[f],lw=1,ec=BG,zorder=4)
            if f==Q:
                x=15.54
                ax.scatter(x,projected(f,m),s=143,fc='none',ec=blue,lw=1.5,zorder=5)
            else:
                x=10.98155 if f==I else 10.93486
                ax.scatter(x,projected(f,m),s=100,marker='D',fc=BG,ec=colors[f],lw=2,zorder=5)
            offsets=[{Q:(-9,24),I:(9,-12),W:(13,-10)},{Q:(-7,22),I:(8,-12),W:(11,-9)}][j]
            label(ax,x,projected(f,m),{Q:'Qwen4',I:'APEX',W:'Qwen UD'}[f],colors[f],*offsets[f])
        front=frontier(ax,pts)
        ax.hlines(front[-1][1],front[-1][0],17.3,color=INK,linewidth=1.8)
        ax.set(xlim=(7.85,17.4),ylim=[(65,89),(75,93)][j],xlabel='Main GGUF file (GB)   ←   smaller')
        ax.set_xticks([8,10,12,14,16])
        ax.xaxis.labelpad=12
    for pos,f in zip([.08,.305,.525],[W,I,Q]):
        fig.text(pos,.174,'●  '+names[f],color=colors[f],weight='bold',size=11)
    fig.text(.71,.174,'■  UD     ●  GSQ     ◉  Installed Qwen4',size=10,color=GRAY)
    footer(fig,'Qwen3.8 leads these two tests per GB. Qwen4 answers quickly on the Mac.',
           'ISTA-DASLab tables. The x-axis excludes draft models and the 40.96 GB shared Qwen4 n-gram table. File size differs from runtime RAM.\nThe frontier compares published point scores across protocols. Nearby rankings can change with sampling and reasoning budgets.')
    save(fig,'size_frontiers',book)

def history(book):
    from datetime import date
    from matplotlib.dates import DateFormatter
    from matplotlib.patches import Rectangle
    start, end = date(2023, 12, 14), date(2026, 12, 14)
    archive = read('history.csv')
    links = {r['id']:r['url'] for r in read('sources.csv')}
    dates = [date.fromisoformat(r['release']) for r in archive]
    assert dates == sorted(dates) and start <= dates[0] <= dates[-1] <= end
    fig=page('05 / 07','When did leading models reach these scores?',
             'Model release dates, Dec 2023 to Dec 2026   •   Steps track the best published score among the models shown.')
    tracks = [
        ('gpqa','Science   /   GPQA Diamond', (45,101), [
            ('Claude 3 Opus','Opus 3',4,10),('o1-preview','o1-preview',5,9),
            ('Grok 4','Grok 4',-4,9),('Gemini 3 Pro','Gemini 3 Pro',4,-18),
            ('GPT-6.2 Astra','GPT-6.2',-6,-15)]),
        ('lcb6','Code   /   LiveCodeBench v6', (43,100),[
            ('o4-mini High','o4-mini',-6,9),('GPT-5 High','GPT-5',5,9),
            ('Gemini 3.1 Pro','Gemini 3.1',5,-14)]),
        ('tb21','Terminal tasks   /   Terminal-Bench 2.1', (49,85),[
            ('Gemini 3 Pro','Gemini 3 Pro',-5,10),('Claude Opus 4.6','Opus 4.6',-6,-7),
            ('Claude Fable 5','Fable 5',5,-13)])]
    target_names={I:'Inkling APEX',W:'Qwen3.8 UD',Q:'Qwen4 IQ3'}
    matches=[]
    for j,(metric,title,limits,annotations) in enumerate(tracks):
        bottom=.613-j*.228
        ax=fig.add_axes((.074,bottom,.585,.155),facecolor=BG)
        for sp in ax.spines.values(): sp.set_visible(False)
        ax.set_title(title,loc='left',size=12,fontweight='bold',pad=5)
        ax.set_xlim(start,end)
        ax.set_ylim(*limits)
        ax.set_xticks([date(y,m,1) for y in (2024,2025,2026) for m in (1,7)])
        ax.xaxis.set_major_formatter(DateFormatter('%b %Y'))
        ax.tick_params(length=0,colors=GRAY,labelsize=9,labelbottom=j==2)
        ax.grid(axis='x',color='#d9dfdf',lw=.8)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=4,integer=True))
        pts={r['model']:(d,float(r[metric])) for r,d in zip(archive,dates) if r[metric]}
        line=frontier(ax,list(pts.values()))
        ax.scatter(*zip(*pts.values()),s=26,color='#82929b',ec=BG,zorder=3)
        ax.scatter(*zip(*line),s=33,color=INK,ec=BG,zorder=4)
        for name,lab,dx,dy in annotations:
            ax.annotate(lab,pts[name],xytext=(dx,dy),textcoords='offset points',ha='left' if dx>0 else 'right',
                        va='center',color=INK,fontsize=9,weight='bold')
        fig.text(.69,bottom+.16,'Laptop score (%)',size=9,color=GRAY,weight='bold')
        fig.text(.93,bottom+.16,'First ≥',size=9,color=GRAY,weight='bold',ha='right')
        for k,f in enumerate(([I,W,Q] if j<2 else [Q])):
            score=projected(f,metric)
            # Round to displayed resolution to avoid spurious 0.03-point crossings.
            crossing=next(d for d,v in line if round(v,1)>=round(score,1))
            closest=min(pts,key=lambda n:abs(pts[n][1]-score))
            matches.append(dict(metric=metric,laptop=target_names[f],score=round(score,1),
                                first_ge=crossing,nearest=closest,release=pts[closest][0],
                                reference=pts[closest][1]))
            y=bottom+.119-k*.044
            fig.text(.69,y,target_names[f],size=10,weight='bold',color=colors[f])
            fig.text(.843,y,('≈' if f!=Q else '')+f'{score:.1f}',ha='right',size=10,color=colors[f])
            fig.text(.93,y,crossing.strftime('%b %Y'),ha='right',size=10)
        if j==2:
            fig.text(.69,bottom+.077,'Closest score    Opus 4.6  ·  63.8%',size=10,weight='bold')
            fig.text(.69,bottom+.04,'Released 5 Feb 2026',size=10,color=GRAY)
    fig.text(.067,.077,'First ≥ uses selected releases and scores rounded to 0.1 point. A close match can arrive later.',size=11,weight='bold')
    fig.text(.067,.038,'Scores may be retrospective. Terminal-Bench 2.1 appeared in May 2026. Blank spans have no observations.',size=10,color=GRAY)
    save(fig,'timeline',book)
    write('matches.csv',matches)

    fig=page('06 / 07','Selected models by release date',
             'Scores in percent   •   Bold values set a new high in this sample. PDF scores link to sources.')
    keys=['gpqa','lcb6','tb21']
    xs=[.59,.754,.933]
    for x,col in zip([.065,.205,*xs],['Release','Model','GPQA Diamond','LiveCodeBench v6','Terminal-Bench 2.1']):
        fig.text(x,.77,col,size=10,ha='left' if x<.5 else 'right',weight='bold')
    best=dict.fromkeys(keys,0)
    for i,(r,d) in enumerate(zip(archive,dates)):
        y=.744-i*.0209
        if i%2==0:
            fig.add_artist(Rectangle((.06,y-.005),.88,.0209,transform=fig.transFigure,fc='#EDF1F0',zorder=-1))
        fig.text(.065,y,d.strftime('%d %b %Y'),size=9.6,color=GRAY)
        fig.text(.205,y,r['model'],size=9.6)
        for key,x in zip(keys,xs):
            if not r[key]:
                fig.text(x,y,'—',color='#aab4ba',ha='right',size=9)
                continue
            v=float(r[key])
            record=v>best[key] and v==max(float(other[key]) for other in archive if other['release']==r['release'] and other[key])
            best[key]=max(best[key],v)
            fig.text(x,y,f'{v:.1f}',ha='right',size=9.7,weight='bold' if record else 'normal',
                     color=teal if record else INK,url=links[r[key+'_source']])
    fig.text(.065,.078,'Terminal scores use Terminus 2. Dates refer to releases or named versions, independently of test dates.',size=10)
    fig.text(.065,.043,'Dashes indicate missing data. Labs use different sampling, effort and evaluation settings. Small gaps can reverse.',size=10,color=GRAY)
    save(fig,'historical',book)

def deadline(book):
    fig=page('02 / 07','How many answers arrive in time?',
             'Each curve counts correct answers already delivered by the deadline. Misses and timeouts never add a point.')
    for j,(task,total,limit) in enumerate([('coding',20,600),('paper',15,300)]):
        ax=drawaxes(fig,.079+.47*j,.4,['Wearable-data code','Questions about papers'][j],
                    [f'All {total} questions   /   no tools','All 15 questions   /   PDF tools'][j])
        ax.set(xlim=(0,limit),ylim=(0,total+1),xlabel='Seconds allowed per question',ylabel='Correct by deadline')
        ax.set_yticks(range(0,total+1,5))
        ax.xaxis.labelpad=10
        ax.axvspan(0,60,color='#E5ECEB')
        ax.axvline(60,color=GRAY,lw=1,ls=':')
        for name in ['Swift Qwen4','Inkling UD',Q]:
            g=[r for r in local if r['task']==task and r['model']==name]
            assert len(g)==total
            times=sorted(float(r['seconds']) for r in g if int(r['passed']))
            col=colors[name]
            ax.step([0,*times,limit],[0,*range(1,len(times)+1),len(times)],where='post',color=col,lw=2.1)
            y=sum(t<=60 for t in times)
            ax.scatter(60,y,s=78,ec=BG,fc=col,zorder=5)
            label(ax,60,y,str(y),col,9,-7)
        ax.text(.98,.04,'60 s shaded',transform=ax.transAxes,color=GRAY,ha='right',size=10)
    for pos,f in zip([.08,.245,.445],[Q,'Inkling UD','Swift Qwen4']):
        fig.text(pos,.174,'●  '+f,color=colors[f],weight='bold',size=11)
    footer(fig,'At one minute, Qwen4 delivered 13 correct programs. Inkling UD delivered 3.',
           'The gap closed at four minutes, with 14 correct programs each. These are retrospective cutoffs on the original trials.\nA model given a shorter budget up front might behave differently. APEX lacked a complete coding run.')
    save(fig,'deadlines',book)

def agent_scenarios(book):
    fig=page('07 / 07','How much could the quant cost on tool tasks?',
             'A rough transfer exercise. Read each row across. Agent, time budget and context differ between rows.')
    data=read('agents.csv')
    transfers=[]
    fig.text(.067,.733,'Starting checkpoint',weight='bold',size=13)
    fig.text(.067,.693,'Target build',size=10,color=GRAY)
    for j,(m,hi,lo) in enumerate([('tb21',62.9-61.8,66.3-70.8),('deep',63.7-62.8,27-30.1)]):
        left=.34+.325*j
        fig.text(left,.733,['Terminal-Bench 2.1','DeepSWE'][j],weight='bold',size=13)
        fig.text(left,.693,'Before → after        Stress to flat        Evidence',size=10,color=GRAY)
        for k,r in enumerate(data):
            y=.638-.066*k
            name=r['model']
            c=violet if 'Swift' in name else teal if 'Inkling' in name else blue if name==Q else orange
            if j==0:
                fig.text(.067,y,name,color=c,weight='bold',size=11)
                fig.text(.067,y-.022,r['protocol'],size=9.2,color=GRAY)
                fig.add_artist(plt.Line2D([.065,.935],[y-.038]*2,color='#DCE2DF',lw=.8,transform=fig.transFigure))
            if not r[m]:
                fig.text(left,y,'No matched baseline',size=10,color=GRAY)
                continue
            before=float(r[m])
            direct=(name==Q)
            after=before+(hi if direct else lo/2)
            transfers.append(dict(model=name,benchmark=m,source=r['source'],before=before,
                                  after=round(after,3),stress='' if direct else round(before+lo,2),
                                  flat='' if direct else before,evidence='measured' if direct else 'scenario'))
            fig.text(left,y,f'{before:.1f} → {after:.1f}' if direct else f'{before:.1f} → ≈{after:.0f}',weight='bold',size=11,color=c)
            fig.text(left+.127,y,'—' if direct else f'{before+lo:.1f}–{before:.1f}',size=10,color=GRAY)
            fig.text(left+.234,y,'Measured' if direct else 'Scenario',size=9.5,color=GRAY)
    write('agent_scenarios.csv',transfers)
    footer(fig,'For Pi, extending the time budget shifted the published score more than the assumed quant loss.',
           'Stress applies Prism’s Qwen3.8 GSQ losses (4.5 and 3.1 points). Flat assumes zero loss. The midpoint is a planning guess.\nThe ranges exclude other sources of error. The Pi rows start from the adapted checkpoint. Swift Qwen3.8 also changes weights.')
    save(fig,'agents',book)

with PdfPages(ROOT/'laptop.pdf') as book:
    plt.rcParams.update({'text.color':INK,'font.family':'DejaVu Sans','axes.labelcolor':GRAY,'pdf.fonttype':42})
    mac(book)
    deadline(book)
    ba.main(book)
    storage(book)
    history(book)
    agent_scenarios(book)

panels = {'mac_frontiers':'Local Pareto frontiers', 'deadlines':'Answers by deadline',
          'before_after':'Benchmark changes after compression','size_frontiers':'Frontiers by file size',
          'timeline':'Release timeline', 'historical':'Historical scores', 'agents':'Tool-use scenarios'}
figures=[]
for file,title in panels.items():
    if file=='historical':
        links = {r['id']:r['url'] for r in read('sources.csv')}
        table = ['<section id="historical"><h2>Dates and scores</h2><p>Scores link to their sources. Dashes indicate missing data. Release dates can precede testing. Terminal-Bench 2.1 was published on 6 May 2026.</p><div style="overflow:auto"><table><thead><tr><th>Release</th><th>Model</th><th>GPQA Diamond</th><th>LiveCodeBench v6</th><th>Terminal-Bench 2.1</th></tr></thead><tbody>']
        for row in read('history.csv'):
            table.append(f'<tr><td>{row["release"]}</td><td>{row["model"]}</td>')
            for m in ['gpqa','lcb6','tb21']:
                table.append(f'<td><a href="{links[row[m+"_source"]]}">{float(row[m]):.1f}</a></td>' if row[m] else '<td>—</td>')
            table.append('</tr>')
        table.append('</tbody></table></div><p class="note">Gemini 2.5 Pro and Grok 4 have provisional science placements. Their source rows say GPQA without naming the split. Published scores vary by protocol. The closest score is a reference for one task only.</p></section>')
        figures.append(''.join(table))
        continue
    img=base64.b64encode((ROOT/f'{file}.png').read_bytes()).decode()
    figures.append(f'<figure id="{file}"><img alt="{title}" src="data:image/png;base64,{img}"></figure>')
template=(ROOT/'dashboard.html.in').read_text()
(ROOT/'index.html').write_text(template.replace('LOCAL_DATA',json.dumps(local + read('python-21.csv'))).replace('FIGURES','\n'.join(figures)))
