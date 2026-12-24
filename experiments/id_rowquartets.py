"""Frozen balanced-pair challenge on #2290 first-four peak lists."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_rowquartets_coverage import here,write,checked,audio


def proposal(values):
    one = sum(abs(values-np.median(values)))
    orders = [(0,j,*[i for i in [1,2,3] if i!=j]) for j in [1,2,3]]
    costs = [abs(values[a]-values[b])+abs(values[c]-values[d]) for a,b,c,d in orders]
    gain = 1-min(costs)/one if one else 0
    pair = costs.index(min(costs))+1 if costs.count(min(costs))==1 and gain>=.75 else 0
    return gain,pair


def score(root):
    groups = defaultdict(list)
    with checked(here/'id-rowquartets-support.csv','9bf2dc033dfb5106ce22e87c1b251df3838993569dafc9c7456784ff53a3a655').open() as f:
        for r in csv.DictReader(f):
            groups[r['panel'],r['file']].append(r)
    for (panel,name),rows in groups.items():
        with audio(root,panel,name) as f:
            fs = f.samplerate
            x = f.read(always_2d=True)[:,0]
        m = fs//500
        for r in rows:
            features = dict(lag=[],log_rms=[])
            for p in map(int,r['peaks'].split()):
                t = int(r['second'])*fs+p
                if t<m or t+4*m>len(x):
                    break
                v = x[t-m:t+4*m]
                v = v-v.mean()
                ac = np.correlate(v,v,'full')[len(v)-1:]
                if not ac[0]:
                    break
                features['lag'].append(m+int((abs(ac[m:fs//200+1])/ac[0]).argmax()))
                features['log_rms'].append(float(np.log(np.sqrt(ac[0]/len(v)))))
            for method,values in features.items():
                valid = len(values)==4
                gain,pair = proposal(np.array(values)) if valid else ('',0)
                view = [1000*l/fs for l in values] if method=='lag' else values
                lines = r['lines'].split()
                balanced = r['category']=='2+2'
                exact = bool(pair and balanced and lines[0]==lines[pair])
                yield dict(panel=panel,file=name,second=r['second'],day=r['day'],method=method,
                           category=r['category'],values=' '.join(map(str,view)),gain=gain,
                           paired_rank=pair+1 if pair else '',issued=int(bool(pair)),withheld=int(valid and not pair),
                           unavailable=int(not valid),exact=int(exact),wrong=int(pair and balanced and not exact),
                           unsupported=int(pair and not balanced))


def summary(rows):
    counts = defaultdict(Counter)
    keys = ('issued','withheld','unavailable','exact','wrong','unsupported')
    for r in rows:
        c = r['category']
        for scope in (['all',c] if c=='incomplete' else ['all','clean',c]):
            for d in ['all',r['day']]:
                counts[r['panel'],r['method'],scope,d].update({k:r[k] for k in keys})
    for panel,method,scope,d in list(counts):
        if d=="all":
            for day in {r["day"] for r in rows if r["panel"]==panel}:
                counts.setdefault((panel,method,scope,day),Counter())
    for (panel,method,scope,d),totals in sorted(counts.items()):
        for day,v in [(d,totals)]+([] if d=='all' else [('omit '+d,counts[panel,method,scope,'all']-totals)]):
            assert v['issued']==sum(v[k] for k in keys[3:])
            yield dict(panel=panel,method=method,scope=scope,day=day,
                       n=sum(v[k] for k in keys[:3]),**{k:v[k] for k in keys})


if __name__=='__main__':
    rows = list(score(Path(sys.argv[1])))
    write('decisions',rows)
    write('summary',list(summary(rows)))
