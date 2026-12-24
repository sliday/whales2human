"""S04 comparison, same clock within each sheet. Requires xlrd 2.0.2."""
import hashlib
from collections import defaultdict, Counter
from fractions import Fraction as F
from pathlib import Path
import sys
from statistics import mean
import xlrd

from experiments import return_identity as ri


def shape(g):
    return (len(g)==4 and min(g[:2])>max(g[2:])
            and 5*sum(g[:2])>=7*sum(g[2:]))


def sheets(root):
    out=defaultdict(list)
    skip=Counter()
    for line in Path(__file__).with_name('inputs.sha256').read_text().splitlines():
        digest,path=line.split()
        if not path.startswith('S04/'):
            continue
        f=root/path
        if hashlib.sha256(f.read_bytes()).hexdigest()!=digest:
            raise ValueError(path)
        sheet=xlrd.open_workbook(str(f)).sheet_by_index(0)
        tag='140' if f.stem.startswith('sw140') else '143'
        if set(sheet.col_values(1,1))!={0,1}:
            skip['sheets']+=1
            skip['marks']+=sheet.nrows-1
            continue
        for i in range(1,sheet.nrows):
            times=[round(x*ri.S) for x in sheet.row_values(i)[4:] if x!='']
            if len(times)<2:
                skip['short']+=1
                continue
            gaps=tuple(t-s for s,t in zip(times,times[1:]))
            assert min(gaps)>0
            out[tag].append(ri.Call(i+1,tag,f.stem,int(sheet.cell_value(i,1)),
                                    times[0],gaps,times[-1],shape(gaps)))
        print('sheet',f.stem,tag,sheet.nrows-1)
    print('excluded sheets',skip)
    return out


def analyze(rows):
    grouped=defaultdict(list)
    for r in rows:
        grouped[r.b.rec,r.b.role,r.p.ident,r.a.ident].append(r)
    for title,fn in [('shape',lambda r:r.b.ident),
                     ('repeat count',lambda r:len(r.b.gaps)==len(r.p.gaps))]:
        num,den=Counter(),Counter()
        counts=Counter()
        for g in grouped.values():
            x,y=([int(fn(r)) for r in g if r.long==flag] for flag in (True,False))
            if not x or not y:
                continue
            key=g[0].b.tag
            num[key]+=F(sum(x)*len(y)-sum(y)*len(x),len(g))
            den[key]+=F(len(x)*len(y),len(g))
            counts.update(dict(L=len(x),Lyes=sum(x),S=len(y),Syes=sum(y)))
        rates=[num[k]/den[k] for k in den]
        print(title,dict(counts),len(rates),'dates, pp',float(mean(rates)*100) if rates else None)


if __name__=='__main__':
    path=Path(sys.argv[1])
    tags,dates=ri.load(path)
    for k,v in tags.items():
        tags[k]=[c._replace(ident=shape(c.gaps)) for c in v]
    rows,_=ri.events(tags)
    print('S19A')
    analyze(rows)
    may=sheets(path)
    for k,v in may.items():
        for omit in (False,True):
            sample=[c for c in v if not omit or c.rec not in ('sw140b_Coda_27','sw143a_Coda_8')]
            rr,excluded=ri.events({k:sample},[k])
            print(k,omit,len(rr),sum(r.long for r in rr),excluded)
            analyze(rr)
