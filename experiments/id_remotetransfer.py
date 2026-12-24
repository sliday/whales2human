"""Cross-protocol sheet matching. All workbook entries and recordings remain local."""
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median, mean
from math import isfinite
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
sys.path.insert(0,str(here))
import remote_shortage as remote

classes = ('A','F&U','R')
sysrec = 'systematic recordings'
first = '1st clicks'
booksha = '8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e'


def number(x):
    try:
        v = float(x)
        if isfinite(v):
            return v
    except (ValueError,TypeError):
        pass
    return None


def load(root):
    book = openpyxl.load_workbook(remote.checked(root/'IPI_dataset.xlsx',booksha),
                                  read_only=True,data_only=True)
    data = defaultdict(list)
    for sheet in book:
        for year,protocol,day,name,t,phase,*_ in sheet.iter_rows(min_row=2,values_only=True):
            assert year==day.year and protocol in (first,sysrec)
            key = (sheet.title,day.date().isoformat(),protocol,name.strip())
            data[key].append((number(t),number(phase)))
    book.close()
    counts = Counter(k[-1] for k in data)
    print('workbook groups, excluded repeated names',len(data),sum(n>1 for n in counts.values()))
    groups = {}
    for key,rows in data.items():
        if counts[key[-1]]!=1 or key[0] not in classes:
            continue
        times = Counter(t for t,x in rows)
        groups[key] = sorted((t,x) for t,x in rows if t is not None and times[t]==1
                             and x is not None and 1.8<=x<=4.5)
    return groups


def clips(root,groups):
    manifest = remote.manifest('paired-opening.sha256')
    stems = {Path(p).stem for p in manifest if p.endswith('.WAV')}
    assert len(stems)==33
    matched = [k for k in groups if k[-1] in stems]
    print('remote matched',len(matched),'of',len(stems))
    result = {}
    for key in sorted(matched):
        assert key[1].startswith('2023-03') and key[2]==first
        raw = remote.recording(root,key[-1],manifest,1)
        unique = {}
        for r in raw:
            unique.setdefault(tuple(r['times']),r)
        selected = [(r['times'][0],r['ipi']) for r in unique.values()
                    if r['reliable'] and 1.8<=r['ipi']<=4.5]
        print('remote',key[0],key[1],key[-1],len(raw),len(unique),len(selected))
        result[key] = selected
    return result


def vector(records,n):
    if len(records)<n:
        return None
    samples = sorted(records[(2*j+1)*len(records)//(2*n)][1] for j in range(n))
    return [v for v in samples for _ in range(32//n)]


def average(vectors):
    return [mean(vals) for vals in zip(*vectors)]


def aggregate(rows):
    byclass = defaultdict(lambda:defaultdict(list))
    for k,d,v in rows:
        byclass[k][d].append(v)
    return {k:average([average(vs) for vs in days.values()]) for k,days in byclass.items()}


def score(label,v,refs):
    losses = [mean(abs(a-b) for a,b in zip(v,refs[k])) for k in classes]
    levels = [abs(median(v)-median(refs[k])) for k in classes]
    return [int(cost[classes.index(label)]==min(cost))/cost.count(min(cost)) for cost in [losses,levels]]


def run(panel,records,n,refs=None,out=None):
    rows = []
    for (k,d,p,name),obs in records.items():
        v = vector(obs,n)
        if v is not None:
            rows.append((k,d,score(k,v,refs) if refs else v))
    print(panel,'enough/total',len(rows),len(records))
    result = aggregate(rows)
    for k in classes:
        group = [(d,s) for label,d,s in rows if label==k]
        print(k,'files dates',len(group),len({d for d,s in group}),
              *([round(v,5) for v in result.get(k,[])] if refs else []))
    if refs:
        if out is not None:
            for k,d in sorted({(k,d) for k,d,_ in rows}):
                cell = [s for group,day,s in rows if group==k and day==d]
                out.writerow([panel,k,d,len(cell),*map(sum,zip(*cell))])
        def report(sub):
            if len(sub)!=len(classes):
                return 'undefined'
            a,b = average(sub.values())
            return ' '.join(f'{v:.6f}' for v in (a,b,a-b))
        print(panel,'balanced profile median gain',report(result))
        for d in sorted({d for k,d,s in rows}):
            print('omit',d,report(aggregate([r for r in rows if r[1]!=d])))
    return result


if __name__=='__main__':
    root = Path(sys.argv[1])
    groups = load(root)
    external = clips(root,groups)
    old = {k:v for k,v in groups.items() if k[1][:4] in ('2015','2016') and k[2]==sysrec}
    refs = run('enrollment',old,32)
    assert set(refs)==set(classes)
    with (here/'id-remotetransfer-days.csv').open('w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['panel','sheet','date','n','profile','median'])
        for protocol in (sysrec,first):
            select = {k:v for k,v in groups.items() if k[1].startswith('2023-03') and k[2]==protocol}
            run(protocol,select,32,refs,out)
        run('matched first', {k:groups[k] for k in external},4,refs,out)
        run('Remote',external,4,refs,out)
