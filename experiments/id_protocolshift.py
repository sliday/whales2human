"""Cross-estimator file linkage from disjoint marks. No source measurements exported."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import isfinite
from pathlib import Path
from statistics import median, mean
import sys
import openpyxl

here = Path(__file__).parent.resolve()
digest = '8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e'
methods = 'PA PC PP medPA medPC medPP samePA samePC'.split()
labels = 'PA PC PP medPA medPC medPP samePA samePC nearA nearC'.split()


def num(x):
    try:
        v = float(x)
        if isfinite(v):
            return v
    except (TypeError,ValueError):
        pass
    return None


def read(root):
    path = root/'IPI_dataset.xlsx'
    assert sha256(path.read_bytes()).hexdigest()==digest
    data = defaultdict(list)
    book = openpyxl.load_workbook(path,data_only=True,read_only=True)
    for sheet in book:
        for y,p,d,n,*obs in sheet.iter_rows(min_row=2,values_only=True):
            assert y==d.year and y in (2015,2016,2022,2023)
            assert p in ('systematic recordings','1st clicks')
            data[(sheet.title,y,p,d.date().isoformat(),n.strip())].append(tuple(map(num,obs)))
    book.close()
    return data


def prepare(data,with_names=False):
    multiplicity = Counter(k[-1] for k in data)
    assert len(data)==465 and sum(m>1 for m in multiplicity.values())==8
    groups = defaultdict(list)
    counts = defaultdict(Counter)
    for (sheet,y,p,d,n),records in data.items():
        key = ('early' if y<2020 else 'later','systematic' if p.startswith('sys') else 'first')
        c = counts[key]
        c['files']+=1
        if multiplicity[n]!=1:
            c['reused']+=1
            continue
        times = Counter(r[0] for r in records)
        valid = [r for r in records if r[0] is not None and times[r[0]]==1]
        rows = sorted(r for r in valid if all(v is not None and 1.5<=v<=4.5 for v in r[1:]))
        c['invalid_tied']+=len(records)-len(valid)
        c['outside']+=len(valid)-len(rows)
        if len(rows)<32:
            c['short']+=1
            continue
        if rows[-16][0]-rows[15][0]<1:
            c['close']+=1
            continue
        blocks = (rows[:16],rows[-16:])
        groups[key,d,sheet].append((n,blocks) if with_names else blocks)
    return counts,groups


def distance(a,b,med):
    if med:
        return abs(median(a)-median(b))
    return mean(abs(x-y) for x,y in zip(sorted(a),sorted(b)))


def pair(u,v,method):
    index = {'P':1,'C':2,'A':3}[method[-1]]
    def loss(a,b):
        x = [r[1] for r in a[0]]
        y = [r[index] for r in b[0 if method.startswith('same') else 1]]
        return distance(x,y,method.startswith('med'))
    delta = (loss(u,v)+loss(v,u))-(loss(u,u)+loss(v,v))
    return .5 if abs(delta)<=1e-10 else int(delta>0)


def score(counts,groups):
    for key,c in sorted(counts.items()):
        panel = '-'.join(key)
        daily,near = defaultdict(list),defaultdict(list)
        for (k,d,sheet),files in groups.items():
            if k!=key:
                continue
            if len(files)<2:
                c['singleton']+=1
                continue
            for u in files:
                near[d].append([mean(abs(r[1]-r[j])<=.1+1e-12 for r in u[0]) for j in (3,2)])
            for u,v in combinations(files,2):
                daily[d].append([pair(u,v,m) for m in methods])
        print(panel,dict(c),'days files pairs',len(daily),sum(map(len,near.values())),sum(map(len,daily.values())))
        results = []
        for d in sorted(daily):
            values = list(map(mean,zip(*daily[d])))+list(map(mean,zip(*near[d])))
            results.append(values)
            yield [panel,d,len(near[d]),len(daily[d]),*values]
        if len(results)>1:
            print(panel,'means',*[round(mean(z),6) for z in zip(*results)])
            print(panel,'omit PA',*[round(mean(r[0] for j,r in enumerate(results) if i!=j),6)
                                     for i in range(len(results))])


if __name__=='__main__':
    with (here/'id-protocolshift-days.csv').open('w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['panel','day','files','pairs',*labels])
        out.writerows(score(*prepare(read(Path(sys.argv[1])))))
