"""Audit support and single-reference substitutions within a frozen choice."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

here = Path(__file__).resolve().parent
inputs = Path(sys.argv[1])
metrics = ('profile','level','shape','duration')
keys = ('day','name','query','earlier','other','kind')


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def study(key,name,digest):
    return read(here/f'id-{key}-{name}.csv',digest)


def write(key,rows):
    with (here/f'id-audiocontrast-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


meta = {r['clip']:r for r in read(inputs/'id-audioindependence-components.csv',
            '9b1fe8fbe91bc0fe04da1af61c01daa7a352df21de6d068fe8e22306028ffe7c')}
keep = {r['clip'] for r in study('audioscreen','clips','ceda78799c10096e0b46d2cd72505e86df4b8a5ae3fc52bf4485824325e4a427')
        if int(r['keep'])}
separate = study('audiolink','triples','0577b6c6125720a7870f119520cc6578798a120e04d190298ebc6c2a0d6008fd')
shared = study('audiosharedref','triples','916d3fb109d978a99e61129f1f37bd6d2ede41cc323359e0dcd24b2f8602856b')


def ids(r):
    return r['query'],r['same'],r['rival']


def cell(r):
    return tuple(r[k] for k in keys)


separate = [r for r in separate if set(ids(r))<=keep]
assert (len(separate),len(shared))==(2656,71)
bank = defaultdict(list)
for panel,n in [(separate,3),(shared,2)]:
    assert len({ids(r) for r in panel})==len(panel)
    for r in panel:
        q,a,b = ids(r)
        assert {q,a,b}<=keep and meta[q]['day']==r['day']>r['earlier']==meta[a]['day']==meta[b]['day']
        assert meta[q]['label']==meta[a]['label']==r['name']!=r['other']==meta[b]['label']
        assert len({meta[i]['component'] for i in ids(r)})==n
        for k in metrics:
            r[k] = float(r[k])
            assert r[k] in (0,.5,1)
        if n==3:
            bank[cell(r)].append(r)


def matched(row):
    all_refs = bank[cell(row)]
    return dict(cell=all_refs,
                replace_same=[r for r in all_refs if r['rival']==row['rival']],
                replace_rival=[r for r in all_refs if r['same']==row['same']])


pairs = []
detail = []
for r in shared:
    options = matched(r)
    both = bool(options['replace_same'] and options['replace_rival'])
    for which,refs in options.items():
        pairs.append((which,both,r,refs))
        item = {k:r[k] for k in (*keys,'same','rival')}
        item.update(which=which,both=int(both),options=len(refs))
        for k in metrics:
            item[k] = r[k]
            item[k+'_separate'] = mean(t[k] for t in refs) if refs else ''
        detail.append(item)
write('matches',detail)


def avg(g,fields=(('day',),('name',),('query',),('earlier','other','kind'))):
    if not fields:
        return [mean(r[k] for r in g) for k in metrics]
    groups = defaultdict(list)
    for r in g:
        groups[tuple(r[v] for v in fields[0])].append(r)
    return list(map(mean,zip(*(avg(sub,fields[1:]) for sub in groups.values()))))


def summarize(out,key,rows,weights):
    clips = {i for r in rows for i in ids(r)}
    refs = {i for r in rows for i in ids(r)[1:]}
    stats = dict(triples=len({ids(r) for r in rows}),pairs=len({tuple(sorted(ids(r)[1:])) for r in rows}),
                 cells=len({cell(r) for r in rows}),queries=len({r['query'] for r in rows}),
                 dates=len({r['day'] for r in rows}),days_ref=len({r['earlier'] for r in rows}),
                 clips=len(clips),components=len({meta[i]['component'] for i in clips}),
                 refs=len(refs),ref_components=len({meta[i]['component'] for i in refs}))
    stats.update(zip(metrics,avg(weights) if weights else ['']*4))
    out.update({key+'_'+k:v for k,v in stats.items()})


days = sorted({r[k] for r in shared+separate for k in ('day','earlier')})
names = sorted({r[k] for r in shared+separate for k in ('name','other')})
cuts = [('all','')]+[(k,v) for k in ('day','earlier','drop_day') for v in days]+[('drop_name',v) for v in names]
summary = []
for cut,value in cuts:
    def valid(r):
        return (cut=='all' or r.get(cut)==value
                or (cut=='drop_day' and value not in (r['day'],r['earlier']))
                or (cut=='drop_name' and value not in (r['name'],r['other'])))

    for mode in ('original','cell','replace_same','replace_rival','both_cell','both_replace_same','both_replace_rival'):
        out = dict(cut=cut,value=value,mode=mode)
        if mode=='original':
            left = [r for r in shared if valid(r)]
            right = weights = [r for r in separate if valid(r)]
        else:
            left,right,weights = [],[],[]
            for which,both,r,refs in pairs:
                if not refs or not valid(r) or which!=mode.removeprefix('both_') or (mode.startswith('both_') and not both):
                    continue
                left.append(r)
                right.extend(refs)
                weights.append(dict(r,**{k:mean(t[k] for t in refs) for k in metrics}))
            assert {cell(r) for r in left}=={cell(r) for r in right}
        summarize(out,'shared',left,left)
        summarize(out,'separate',right,weights)
        for k in metrics:
            out['gap_'+k] = out['separate_'+k]-out['shared_'+k] if left and right else ''
        summary.append(out)
write('summary',summary)

# Independent weighting check on unique original triples, without substitution expansion.
from collections import Counter
from math import isclose
common = {cell(r) for r in shared}
for rows,panel in [(shared,'shared'),([r for r in separate if cell(r) in common],'separate')]:
    paths = [cell(r) for r in rows]
    scale = Counter(paths)
    widths = [Counter(p[:a] for p in {t[:b] for t in paths}) for a,b in [(0,1),(1,2),(2,3),(3,6)]]
    scores = []
    for path,r in zip(paths,rows):
        score = r['profile']/scale[path]
        for j,c in enumerate(widths):
            score /= c[path[:j]]
        scores.append(score)
    assert isclose(sum(scores),summary[1][panel+'_profile'],abs_tol=1e-12,rel_tol=0)
