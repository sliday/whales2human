"""Enumerate every acceptance set for a single negative-rank threshold."""
from contextlib import redirect_stdout
from fractions import Fraction
from collections import Counter
import io
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
with redirect_stdout(io.StringIO()):
    from id_tailgate_gallery import tests,names,negatives,ranks

for adjusted in (False,True):
    records = []
    for r in tests:
        label = r['label']
        for mask in ([False,True] if label in names else [False]):
            pool = [n for n in names if not mask or n!=label]
            (u,k),(v,_) = sorted((float(r[n]),n) for n in pool)[:2]
            if u==v or float(ranks[r['clip'],r['channel']][k])<=.10:
                continue
            neg = negatives(k,pool)
            count = sum(x<=u for x in neg)
            score = Fraction(1+count,1+len(neg))*(len(pool) if adjusted else 1)
            if mask:
                group = 'masked'
            elif label in names:
                group = 'hit' if k==label else 'wrong'
            else:
                group = 'ch'+r['channel']
            records.append((score,group,count==0))
    def vector(items):
        c = Counter(items)
        return tuple(c[k] for k in ('hit','wrong','masked','ch0','ch1','ch2'))
    print('adjusted',adjusted,'hits wrong masked 5130 ch1 ch2')
    print('minimum',*vector(k for _,k,low in records if low))
    valid = []
    for cut in sorted({Fraction(0)}|{s for s,_,_ in records}):
        row = vector(k for s,k,_ in records if s<=cut)
        hit,wrong,masked,a,b,c = row
        if hit>=9*wrong and masked<=13 and max(a,b,c)<=1:
            valid.append(row)
    print('best',*max(valid,key=lambda v:v[0]))
    print('observed at 0.10',*vector(k for s,k,_ in records if s<=Fraction(1,10)))
