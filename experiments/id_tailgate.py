"""Reproduce the tail-rank audit from derived scores or #1754 clip profiles."""
import csv
from hashlib import sha256
from pathlib import Path
from itertools import combinations
from statistics import mean
import sys

here = Path(__file__).parent.resolve()
cache = here/'id-tailgate-costs.csv'
names = ['5560','5561','5703','5727']
first = '2005-01-23'


def export(folder):
    import numpy as np
    keys = ['x'+str(i) for i in range(9,40)]+['c'+str(i) for i in range(30)]
    rows = []
    for suffix,digest in [
        ('features','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'),
        ('absent','20a76be7b42c95bc7fc8cb2b72a889f48ed39b9dfca383833669ca99114e8741')]:
        path = folder/('id-pooledlag-'+suffix+'.csv')
        assert sha256(path.read_bytes()).hexdigest()==digest
        with path.open() as f:
            rows.extend(csv.DictReader(f))
    x = np.array([[float(r[k]) for k in keys] for r in rows])
    assert x.shape==(257,61)
    def distance(z):
        centered = z-z.mean(1,keepdims=True)
        norm = np.linalg.norm(centered,axis=1,keepdims=True)
        u = centered/np.where(norm==0,1,norm)
        return 1-np.clip(u@u.T,-1,1)
    lag = x[:,30]
    cost = np.log1p(abs(lag[:,None]-lag))+distance(x[:,:30])+distance(x[:,31:])
    with cache.open('w',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['panel','date','channel','clip','label','method',*names])
        for clean in (False,True):
            keep = np.array([not clean or r.get('clean','1')=='1' for r in rows])
            ref = [np.array([r.get('day')==first and r['label']==k for r in rows])&keep for k in names]
            for i,r in enumerate(rows):
                if not keep[i]:
                    continue
                for method in ('profile','lag'):
                    values = []
                    for mask in ref:
                        if not mask.any():
                            values.append('')
                        elif method=='profile':
                            values.append(np.median(cost[i,mask]))
                        else:
                            values.append(abs(lag[i]-np.median(lag[mask])))
                    writer.writerow(['clean' if clean else 'all',r.get('day','2007-02-15'),
                                     r.get('channel','0'),r['clip'],r['label'],method,*values])


def evaluate(panel,method,rows,drop,rule):
    summaries = []
    for pair in combinations(names,2):
        others = [k for k in names if k not in pair]
        if drop=='first':
            others = others[1:]
        elif drop=='last':
            others = others[:1]
        key = '/'.join(pair)
        cal = [r for r in rows if r['date']==first and r['label'] in others]
        if not cal or not all(rows[0][k] for k in pair):
            print('unavailable',panel,method,key,drop)
            continue
        def costs(r):
            return sorted((float(r[k]),k) for k in pair)
        minima = sorted(costs(r)[0][0] for r in cal)
        groups = [[],[],[],[],[]]
        for r in rows:
            if r['date']==first:
                continue
            (best,who),(second,_) = costs(r)
            rank = (1+sum(v<=best for v in minima))/(len(cal)+1)
            if rule=='forced':
                passed = True
            elif rule=='radius':
                passed = best<=4.41
            else:
                passed = rank<=float(rule)
            call = who if best<second and passed else None
            if r['channel']!='0':
                group = 2+int(r['channel'])
            elif r['label'] in pair:
                group = 0
            elif r['label']=='5130':
                group = 2
            else:
                group = 1
            groups[group].append(0 if call is None else 1 if call==r['label'] else -1)
        known = groups[0]
        right,wrong = known.count(1),known.count(-1)
        rates = [right/len(known),right/(right+wrong) if right+wrong else None]
        counts = [len(known),right,wrong]
        for sub in groups[1:]:
            issues = sub.count(-1)
            counts.extend([len(sub),issues])
            rates.append(issues/len(sub) if sub else None)
        print(panel,method,drop,rule,key,len(cal),*counts)
        summaries.append(rates)
    if summaries:
        print('mean',panel,method,drop,rule,len(summaries),
              *[round(mean(v),6) if None not in v else 'NA' for v in zip(*summaries)])


if __name__=='__main__':
    if len(sys.argv)>1:
        export(Path(sys.argv[1]))
    with cache.open() as f:
        data = list(csv.DictReader(f))
    print('panel method drop rule pair calibration known right wrong returning issued unseen issued ch1 issued ch2 issued')
    print('means are equal-pair recovery precision returning unseen ch1 ch2')
    for panel in ('all','clean'):
        for method in ('profile','lag'):
            rows = [r for r in data if r['panel']==panel and r['method']==method]
            for rule in ['.10','.05','.20','forced']+(['radius'] if method=='lag' else []):
                evaluate(panel,method,rows,'none',rule)
            for drop in ('first','last'):
                evaluate(panel,method,rows,drop,'.10')
