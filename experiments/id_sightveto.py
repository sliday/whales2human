"""Full-gallery #2333 with retrospective veto, no identity in roster selection."""
from collections import defaultdict, Counter
from hashlib import sha256
from itertools import combinations
from math import dist,isclose
from pathlib import Path
import runpy
from statistics import mean
import sys
import tempfile
import csv

here = Path(__file__).resolve().parent
script = Path(sys.argv[2])
assert sha256(script.read_bytes()).hexdigest()=='c2f49f9ec064b27d8c370b602fbef1afd0c04a3349c254e2a4171fb7576f3922'
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp)/script.name
    path.write_bytes(script.read_bytes())
    g = runpy.run_path(str(path))


def write(label,rows):
    with (here/f'id-sightveto-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def issue(costs,roster,radii):
    if len(roster)<2:
        return None
    best = min(costs[i] for i in roster)
    winners = [i for i in roster if costs[i]-best<=1e-12]
    if len(winners)==1 and costs[winners[0]]**.5<radii[winners[0]]:
        return winners[0]
    return None


def predict(x,templates,selected,subsets,radii):
    costs = {i:dist(x,v)**2 for i,v in templates.items()}
    full = issue(costs,templates,radii)
    def veto(roster):
        return int(full is not None and full in roster)
    def fixed(roster):
        answer = issue(costs,roster,radii)
        assert answer==(full if len(roster)>=2 and veto(roster) else None)
        return int(answer is not None)
    matched = mean(veto(part) for part in subsets)
    assert matched==(len(selected)/len(templates) if full else 0)
    return full,dict(full=int(full is not None),veto=veto(selected),fixed=fixed(selected),
                     random_veto=matched,random_fixed=mean(fixed(part) for part in subsets))


batches = g['batches']
print('eligible 9999 rows',sum(w=='9999' for b in batches.values() for v in b.values() for w,_ in v))
runs = ['original']
if any(w=='9999' for b in batches.values() for v in b.values() for w,_ in v):
    runs.append('exclude_9999')
data = defaultdict(Counter)
checks = 0
for run in runs:
    def named(w):
        return g['known'](w) and (run=='original' or w!='9999')
    history = defaultdict(lambda:defaultdict(list))
    for day,batch in sorted(batches.items()):
        for (u,t,n),calls in batch.items():
            ref = history[u,t,n]
            templates = {i:g['center'](v) for i,v in ref.items()}
            selected = sorted(templates.keys()&g['photos'][day])
            subsets = list(combinations(sorted(templates),len(selected)))
            m,k = len(templates),len(selected)
            radii = {i:min(dist(v,z) for j,z in templates.items() if j!=i)/2
                     for i,v in templates.items()} if m>=2 else {}
            add = defaultdict(list)
            for w,x in calls:
                full,probs = predict(x,templates,selected,subsets,radii)
                checks+=len(subsets)
                state = 'known' if w in templates else 'open' if named(w) else 'unresolved'
                for method,p in probs.items():
                    data[run,day,u,state,m,k,method].update(calls=1,offers=p,withheld=1-p,
                        hits=p*int(full==w),wrong=p*int(named(w) and full!=w),
                        open_wrong=p*int(state=='open'))
                if named(w):
                    add[w].append(x)
            for i,v in add.items():
                ref[i].append(g['center'](v))
print('exact subset checks',checks)
out = []
for run in runs:
    for panel in ('named','known','open','unresolved'):
        rows = [(d,u,m,k,a,v) for (r,d,u,s,m,k,a),v in data.items()
                if r==run and (panel==s or (panel=='named' and s!='unresolved'))]
        dates = sorted({d for d,*_ in rows})
        units = sorted({u for d,u,*_ in rows})
        cuts = [('all','all'),('photo','singleton'),('photo','competitive'),('photo','empty'),
                ('photo','singleton_from_competitive'),('era','early'),('era','late')]
        for vals,field in [(dates,'day'),(units,'unit')]:
            for v in vals:
                cuts.extend([(field,v),('omit_'+field,v)])
        for cut,value in cuts:
            daily = defaultdict(lambda:defaultdict(Counter))
            for d,u,m,k,a,v in rows:
                if not {'all':True,'day':d==value,'unit':u==value,'omit_day':d!=value,
                        'omit_unit':u!=value,'era':('early' if d.year<=2010 else 'late')==value,
                        'photo':{'singleton':k==1,'competitive':k>=2,'empty':k==0,
                                 'singleton_from_competitive':k==1 and m>=2}.get(value,False)}[cut]:
                    continue
                daily[a][d].update(v)
            for method,group in daily.items():
                rec = dict(run=run,panel=panel,cut=cut,value=value,method=method,days=len(group))
                for f in ('calls','offers','withheld','hits','wrong','open_wrong'):
                    if panel=='unresolved' and f in ('hits','wrong','open_wrong'):
                        continue
                    rec[f] = round(sum(v[f] for v in group.values()),10)
                    if f!='calls':
                        rec[f+'_rate'] = round(mean(v[f]/v['calls'] for v in group.values()),10)
                if run=='original' and cut=='all' and method in ('full','fixed','random_fixed'):
                    ref = g['groups'][panel,'all','all',{'full':'full','fixed':'photo','random_fixed':'random'}[method]]
                    for f,key in [('offers','fixed'),('hits','fixed_hit'),('wrong','fixed_wrong')]:
                        if f in rec:
                            assert isclose(sum(v[key] for v in ref.values()),rec[f],abs_tol=1e-8)
                out.append(rec)
write('summary',out)
for cut in ('all','omit_day','omit_unit'):
    sub = {(v['value'],v['method']):v for v in out if v['run']=='original' and v['panel']=='named'
           and v['cut']==cut}
    for key in ('hits','wrong','open_wrong','hits_rate','wrong_rate','open_wrong_rate'):
        for method in ('full','fixed','random_veto'):
            diffs = [v[key]-sub[i,method][key] for (i,m),v in sub.items() if m=='veto']
            print(cut,'veto minus',method,key,min(diffs),max(diffs))
