"""Summarize the archived RAM sweep. Reads logs only, with no inference."""
import csv
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean, geometric_mean

ROOT = Path(__file__).resolve().parent

def read(name):
    with (ROOT/name).open() as f:
        return list(csv.DictReader(f))

def write(name, rows):
    with (ROOT/name).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

def summarize():
    by_launch = defaultdict(list)
    for row in read('raw.csv'):
        by_launch[int(row['launch'])].append(row)
    launches = []
    grouped = defaultdict(list)
    for i, rows in by_launch.items():
        if len(rows) < 4:
            print('Excluded incomplete launch', i)
            continue
        assert [r['trial'] for r in rows] == ['warm','math','code1','code2']
        assert [int(r['tokens']) for r in rows] == [64,384,320,320]
        last = rows[-1]
        model = last['model']
        cap = last['cap']
        log = (ROOT/f'{i:02}-{model}-{cap}.log').read_text()
        rates = re.findall(r'Done · request (\d+) .*?output (\d+).*?([\d.]+) tok/s', log)
        assert [int(n) for _,n,_ in rates] == [64,384,320,320]
        assert all(r['pressure']=='normal' for r in rows)
        resident = int(last['resident']) if last['resident'] else None
        if resident is None:
            assert 'Routed experts load with their layers' in log
            resident = 3072
        # Combine the cold and repeated coding requests by elapsed time.
        total_decode = sum(int(n)/float(rate) for _,n,rate in rates[2:])
        point = dict(launch=i, model=model, cap_gib=float(cap[:-1]),
                     math_http=float(rows[1]['tok_s']),
                     code_http=round(640/sum(float(r['wall_s']) for r in rows[2:]),3),
                     code_decode=round(640/total_decode,3),
                     allocated_gib=float(last['allocated_gib']),
                     peak_gib=float(last['peak_gib']), resident_pct=round(100*resident/3072,2))
        launches.append(point)
        grouped[model,point['cap_gib']].append(point)
    write('launches.csv', launches)
    summary = []
    costs = []
    for (model,cap),group in sorted(grouped.items()):
        default = grouped.get((model,14))
        if not default: continue
        means = {k:round(mean(r[k] for r in group),3) for k in list(group[0])[3:]}
        ram=means['allocated_gib']
        ratios = [v['code_decode']/b['code_decode'] for v,b in zip(group,default)]
        ratio = (geometric_mean(r['code_decode'] for r in group)
                 / geometric_mean(r['code_decode'] for r in default))
        paired = len(group)==len(default)==2
        summary.append(dict(model=model,cap_gib=cap,starts=len(group),**means,
                            code_http_per_gib=round(means['code_http']/ram,3),
                            decode_pct_vs_14=round((ratio-1)*100,2),
                            pass1_pct=round(100*(ratios[0]-1),2) if paired else '',
                            pass2_pct=round(100*(ratios[1]-1),2) if paired else ''))
        for b in read('baseline.csv'):
            if b['model']!=model: continue
            t=float(b['wall_s'])
            # Blind runs span sessions. Borrow the corresponding ck decode fraction.
            ck=next(row for row in read('baseline.csv') if row['model']==model and row['arm']=='ck')
            d=t*float(ck['decode_s'])/float(ck['wall_s'])
            projected=t-d+d/ratio
            costs.append(dict(model=model,arm=b['arm'],questions=b['n'],cap_gib=cap,
                              wall_min=round(projected/60,2),seconds_per_q=round(projected/int(b['n']),2),
                              delta_s_vs14=round(projected-t,1),allocated_gib=ram,
                              pass1_minutes=round((t-d+d/ratios[0])/60,2) if paired else '',
                              pass2_minutes=round((t-d+d/ratios[1])/60,2) if paired else '',
                              gib_seconds=round(ram*projected),gib_hours=round(ram*projected/3600,3),
                              gib_seconds_per_q=round(ram*projected/int(b['n']),1),
                              gib_seconds_per_1k_tokens=round(1000*ram*projected/int(b['tokens']),2),
                              budget_gib_hours=round(cap*projected/3600,3),
                              seconds_saved_per_extra_cap_gib=round((t-projected)/(cap-14),1) if cap!=14 else ''))
    write('summary.csv',summary)
    write('costs.csv',costs)
    return launches,summary,costs

if __name__=='__main__':
    summarize()
