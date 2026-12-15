import json, collections, statistics

key = json.load(open('runs/code-quality-blind-local/key.json'))
# (first, mid, last) tie groups transcribed from runs/quality-assess-dslocal.md ranking lines
data = {
 'coding-20/01': (['A','B','D'], [],      ['E'],  ['C']),
 'coding-20/05': (['A','B','C','D','E'],[],[],     []),
 'coding-20/09': (['A','B'],     ['E','C','D'],[], []),
 'coding-20/12': (['B','E'],     ['A','C','D'],[], []),
 'coding-20/15': (['A','B','D','E'],[],    ['C'],  []),
 'coding-20/19': (['A','C','D'], ['B','E'],[],     []),
 'testset2/01':  (['A','B','D'], ['C'],    ['E'],  []),
 'testset2/02':  (['C','A'],     ['D'],    ['B','E'],[]),
 'testset2/03':  (['D','E','C'], ['A','B'],[],     []),
 'testset2/04':  (['A','C'],     ['B','E'],[],     []),
 'testset2/05':  (['D'],         ['A','B','C','E'],[],[]),
 'testset2/06':  (['A','C','D'], ['B'],    [],     []),
 'testset2/07':  (['E'],         ['A','B','D'],[], []),
 'testset2/08':  (['A','B','C','D'],[],    [],     []),
 'testset2/09':  (['B'],         ['D','E'],['A'],   []),
 'testset2/10':  (['A','C','D','E'],[],    [],     []),
 'testset2/11':  (['A','D'],     ['C'],    ['B'],  []),
 'testset2/12':  (['A','C','D','E'],[],    [],     []),
 'testset2/13':  (['A','E'],     ['D','B'],[],     []),
 'testset2/14':  (['A','B','D'], ['C'],    [],     []),
 'testset2/15':  (['A','E'],     ['B','C'],[],     []),
}
majors = {'coding-20/01':['C','E'],'coding-20/15':['C'],'testset2/01':['E'],
          'testset2/03':['A','B'],'testset2/09':['A'],'testset2/11':['B'],'testset2/14':['C']}
minors = {'coding-20/09':['E'],'testset2/02':['B','E'],'testset2/09':['D','E']}

arms = collections.defaultdict(lambda: {'ranks':[], 'major':0, 'minor':0, 'n':0})
for q,(first,mid,last,_) in data.items():
    pos = 1
    for g in (first, mid, last):
        if not g:
            continue
        p = (2*pos + len(g) - 1) / 2
        for L in g:
            a = arms[key[q][L]]
            a['ranks'].append(p); a['n'] += 1
        pos += len(g)
    for L in majors.get(q, []):
        arms[key[q][L]]['major'] += 1
    for L in minors.get(q, []):
        arms[key[q][L]]['minor'] += 1

tok = collections.Counter(); wall = collections.Counter(); wcnt = collections.Counter()
for q in key:
    d, qn = q.split('/')
    meta = json.load(open(f'runs/code-quality-blind-local/{d}/{qn}/meta.json'))
    for L, s in meta['samples'].items():
        arm = key[q][L]
        tok[arm] += s['tokens']; wall[arm] += s['wall_s']; wcnt[arm] += 1

print("arm                    n  meanrank maj min tokens  meanwall")
for arm, a in sorted(arms.items(), key=lambda kv: statistics.mean(kv[1]['ranks'])):
    print(f"{arm:22} {a['n']:2d} {statistics.mean(a['ranks']):9.2f} "
          f"{a['major']:3d} {a['minor']:3d} {tok[arm]:7d} {wall[arm]/wcnt[arm]:8.1f}")

print()
print("dup pairs:")
for q, L1, L2 in [('testset2/04','B','E'),('testset2/08','C','D'),('testset2/10','D','E'),('testset2/15','A','E')]:
    print(f"  {q}: {key[q][L1]} == {key[q][L2]}")

print()
print("qwen4 letters on hard questions:")
for q in ['testset2/02','testset2/09','testset2/11']:
    print(" ", q, {L: a for L, a in key[q].items()})
