"""Ship noise and disagreement in already-detected codas. See label-plan.md."""
import csv
import json
import sys
import math
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from decimal import Decimal
import openpyxl
from visibility import sensors, stats
from recount_quiet import STOP, BREAK, verify, HASHES
from two_listeners import S82R

DIGEST='7da160c79c1ce76984fddc12e499163bdbf60920612a7372ff4cb4943219f55a'


def lookup(root):
    verify(root/'Results.xlsx',S82R)
    verify(root/'codasp_w_urn.csv',DIGEST)
    sheet=openpyxl.load_workbook(root/'Results.xlsx',read_only=True,data_only=True)
    records=defaultdict(list)
    rows=iter(sheet['allcodas'].values)
    header=next(rows)
    for row in rows:
        rec=dict(zip(header,row))
        if rec['Tag']:
            records[str(rec['codaNUM2018'])].append(rec)
    sheet.close()
    with (root/'codasp_w_urn.csv').open(encoding='utf-8-sig',newline='') as stream:
        labels=list(csv.DictReader(stream))
    assert len(set(m['codanum'] for m in labels))==len(labels)
    return records,labels


def depth(folder,r):
    tag=r['Tag'][2:]
    if tag not in HASHES:
        return None
    curve=sensors(folder,tag)['p']
    t=math.ceil(Decimal(str(r['TsTo']))*10)
    if (t<0 or t>=min(len(curve),STOP.get(tag,999999)*10)-300 or t==BREAK.get(tag,-1)*10
        or not math.isfinite(curve[t])):
        return None
    return math.floor(float(curve[t])/20)


def data(root,folder):
    index,labels=lookup(root)
    counts=Counter(input=len(labels))
    accepted=[]
    for row in labels:
        key=row['codanum']
        if len(index[key])!=1:
            counts['key']+=1
            continue
        r=index[key][0]
        if (row['focal']!='True' or r['Focal']!=1
            or abs(Decimal(str(r['Duration']))-Decimal(row['Duration']))>Decimal('.001')):
            counts['mismatch']+=1
            continue
        if row['URN'] not in ('0','1'):
            counts['no_class']+=1
            continue
        if r['URN']!=int(row['URN']):
            counts['urn_disagrees_or_missing']+=1
            continue
        if row['handv'] not in ('a','i'):
            counts['nonbinary_manual']+=1
            continue
        binary=row['autovbycoda'] in ('a','i')
        counts['eligible' if binary else 'uncertain_auto']+=1
        accepted.append(dict(day=r['Date'].date().isoformat(),tag=r['Tag'],rec=r['REC'],
            clicks=r['nClicks'],category=row['handv'],automated=binary,
            err=int(row['autovbycoda']!=row['handv']),noise=row['URN'],bin=depth(folder,r)))
    return accepted,dict(counts)


def score(events,extra=None,include_uncertain=False):
    cells=defaultdict(lambda:{'0':[],'1':[]})
    raw={'0':[],'1':[]}
    for e in events:
        if not e['automated'] and not include_uncertain:
            continue
        if extra and e[extra] is None:
            continue
        key=(e['day'],e['tag'],e['category'],e['clicks'],e[extra] if extra else '')
        raw[e['noise']].append(e['err'])
        cells[key][e['noise']].append(e['err'])
    days=defaultdict(list)
    for k,x in cells.items():
        a,b=x['0'],x['1']
        if a and b:
            days[k[0]].append((len(a),len(b),sum(a),sum(b),mean(b)-mean(a)))
    result={k:dict(n0=sum(r[0] for r in v),n1=sum(r[1] for r in v),
                   misses0=sum(r[2] for r in v),misses1=sum(r[3] for r in v),
                   groups=len(v),gain=mean(r[4] for r in v)) for k,v in sorted(days.items())}
    return dict(raw={k:[sum(v),len(v)] for k,v in raw.items()},days_used=result,
                support=sum(min(v['n0'],v['n1'])>=5 for v in result.values())>=4,
                **stats({d:v['gain'] for d,v in result.items()}))


def main(root,folder):
    events,counts=data(root,folder)
    return dict(flow=counts,main=score(events),same_excerpt=score(events,'rec'),
                depth=score(events,'bin'),uncertain_as_error=score(events,include_uncertain=True))


if __name__=='__main__':
    print(json.dumps(main(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
