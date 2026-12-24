"""Credit frozen candidates relative to the prior isolated anchor manifest."""
from collections import Counter,defaultdict
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_namedaypool_freeze import here,fs,frozen,anchors,read,write

labels = ('short','other_names','insufficient','missing','unbalanced','wrong','exact')


def evaluate(table,support):
    grid = read(frozen,'3e1b14af030838a13058e92a39cfff4b5d5f66213be26a1fa893cacc1b283180')
    cases = {(r['component'],r['second']):r for r in read(support,
        '5739b8f12f72dc7d010c4b49e501142e8671a5a6f9998008e4efe804f6cb91a4') }
    meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
    refs = anchors(table)
    freq = Counter(r['window'] for r in refs)
    pool = defaultdict(list)
    for r in refs:
        pool[r['component']].append((int(r['local'])+int(r['offset']),r['clip'],r['window']))
    for r in grid:
        comp,s = r['component'],int(r['second'])
        case = cases.pop((comp,str(s)))
        marks = []
        for t,i,w in pool[comp]:
            cell,p = divmod(t-int(r['origin']),fs)
            if cell==s:
                ok = freq[w]==1 and sum(abs(t-v)<=441 for v,_,_ in pool[comp])==1
                marks.append((p,meta[i]['label'],ok))
        marks.sort()
        names = sorted({n for p,n,ok in marks})
        assert names==case['names'].split() and sum(ok for p,n,ok in marks)==int(case['isolated'])
        picks = np.fromstring(r['picks'],sep=' ',dtype=int)
        choices = []
        hits = np.zeros((101,len(picks)),dtype=bool)
        if marks:
            t = np.array([p for p,n,ok in marks])
            clean = np.array([ok for p,n,ok in marks])
            shifts = np.rint(np.arange(101)*fs/101).astype(int)
            dt = abs(((t+shifts[:,None])%fs)[:,:,None]-picks)
            nearest = (dt==dt.min(axis=1,keepdims=True))&(dt<=88)
            assert np.all(nearest.sum(axis=2)<=1)
            hits = (nearest.sum(axis=1)==1)&nearest[:,clean,:].any(axis=1)
            for column in nearest[0].T:
                if not any(column):
                    choices.append('-')
                elif sum(column)>1:
                    choices.append('?')
                else:
                    _,name,valid = marks[column.argmax()]
                    choices.append(name if valid else 'x')
        else:
            choices = ['-']*len(picks)
        out = dict(component=comp,second=s,day=case['day'],eligible=int(case['eligible']),past=int(case['past']),
                   clipped=int(r['clipped']),short_list=int(r['short']),names=' '.join(names),
                   assignment=' '.join(choices))
        for k in (4,13):
            counts = Counter(choices[:k])
            credited = sum(counts[name] for name in names)
            assert credited==hits[0,:k].sum()
            joint = int(len(names)==2 and min(counts[name] for name in names)>=2)
            assert joint<=out['eligible']
            result = dict(issued=len(choices[:k]),hit=credited,absent=counts['-'],tie=counts['?'],
                          excluded=counts['x'],joint=joint,past_joint=joint*out['past'],
                          shifted=hits[1:,:k].sum()/100)
            out.update({f'{key}{k}':v for key,v in result.items()})
        if len(choices)<4:
            label = 'short'
        elif len(names)!=2:
            label = 'other_names'
        elif not out['eligible']:
            label = 'insufficient'
        elif out['hit4']<4:
            label = 'missing'
        elif not out['joint4']:
            label = 'unbalanced'
        elif choices[0]!=choices[1]:
            label = 'wrong'
        else:
            label = 'exact'
        yield dict(out,label=label,past_exact=int(label=='exact' and out['past']))
    assert not cases


def summary(rows):
    for day in ['all',*sorted({r['day'] for r in rows})]:
        sub = [r for r in rows if day=='all' or r['day']==day]
        counts = Counter(r['label'] for r in sub)
        total = {k:sum(r[k] for r in sub) for k,v in rows[0].items() if not isinstance(v,str) and k!='second'}
        yield dict(day=day,seconds=len(sub),components=len({r['component'] for r in sub}),
                   **total,**{k:counts[k] for k in labels})


if __name__=='__main__':
    rows = list(evaluate(*map(Path,sys.argv[1:])))
    write(here/'id-namedaypool-decisions.csv',rows)
    write(here/'id-namedaypool-summary.csv',list(summary(rows)))
