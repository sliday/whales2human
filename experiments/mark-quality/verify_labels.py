"""Independent S82R audit using cached XML, integer keys and exact rational contrasts.

python verify_labels.py DIRECTORY_WITH_S82R DIRECTORY_WITH_S06
"""
from collections import Counter, defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from math import ceil, floor, isfinite
from pathlib import Path
from statistics import mean
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from scipy.io import loadmat

DIGESTS = dict(zip("119a 119b 078b 078c 090a 090b 091a 091b".split(), [
    "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
], strict=True))


def require(path, digest):
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f'Wrong input version: {path.name}')


def read_book(path, ids):
    require(path, 'eafc86ec9aa42ecdfee20407cf0fd3b76e8719639d92e3a7e447365044d7bd29')
    hits = defaultdict(list)
    with ZipFile(path) as book:
        wb = ET.fromstring(book.read('xl/workbook.xml'))
        assert wb.find('{*}sheets')[0].get('name') == 'allcodas'
        strings = [''.join(n.itertext()) for n in ET.fromstring(book.read('xl/sharedStrings.xml'))]
        for _, row in ET.iterparse(book.open('xl/worksheets/sheet1.xml')):
            if not row.tag.endswith('}row'):
                continue
            cells = {}
            for x in row:
                col = x.get('r').rstrip('0123456789')
                value = x.findtext('{*}v')
                if value and col in ('A','B','C','D','AX','BI','BJ','BF','BG'):
                    cells[col] = strings[int(value)] if x.get('t')=='s' else value
            if row.get('r')=='1':
                assert cells == dict(A='codaNUM2018',B='REC',C='nClicks',D='Duration',
                                     AX='Date',BI='Tag',BJ='Focal',BF='URN',BG='TsTo')
            elif cells.get('A') in ids:
                hits[cells['A']].append(cells)
            row.clear()
    assert set(hits)==ids and all(len(v)==1 for v in hits.values())
    return {i:vals[0] for i,vals in hits.items()}


def load_depth(folder):
    result = {}
    for tag,digest in DIGESTS.items():
        path = folder / ('sw' + ('14' if tag.startswith('119') else '15') + '_' + tag + 'prh10.mat')
        require(path,digest)
        mat = loadmat(path, variable_names=['p','fs'], squeeze_me=True)
        assert mat['fs']==10
        result['sw'+tag] = mat['p']
    return result


def depth_bin(traces, tag, when):
    if tag not in traces:
        return None
    t = ceil(10*Decimal(when))
    step = {'sw078c':16346, 'sw091a':6432}.get(tag,-1)*10
    last = {'sw119a':33470,'sw119b':31620,'sw090b':32485}.get(tag,999999)*10
    stream = traces[tag]
    if t<0 or t>=min(len(stream),last)-300 or t==step or not isfinite(stream[t]):
        return None
    return floor(stream[t]/20)


def records(folder, sensor_folder):
    csv_path = folder/'codasp_w_urn.csv'
    require(csv_path,'7da160c79c1ce76984fddc12e499163bdbf60920612a7372ff4cb4943219f55a')
    with csv_path.open(encoding='utf-8-sig',newline='') as f:
        rows = list(csv.DictReader(f))
    ids = {x['codanum'] for x in rows}
    assert len(ids)==len(rows)==1375 and all(i.isdigit() for i in ids)
    book = read_book(folder/'Results.xlsx',ids)
    depth = load_depth(sensor_folder)
    flow = Counter()
    rep = Counter()
    kept = []
    differences = []
    for r in rows:
        meta = book[r['codanum']]
        assert r['focal']=='True' and meta['BJ']=='1'
        assert meta['BI']==meta['B'][:6]
        d = abs(Decimal(r['Duration'])-Decimal(meta['D']))
        differences.append(d)
        if d>Decimal('0.001'):
            flow['duration mismatch']+=1
            continue
        urn = r['URN']
        rep[urn,meta.get('BF')]+=1
        if urn not in ('0','1'):
            flow['invalid noise class']+=1
            continue
        if urn!=meta.get('BF'):
            flow['disagreeing noise class']+=1
            continue
        manual, auto = r['handv'],r['autovbycoda']
        if manual not in ('a','i'):
            flow['manual unavailable']+=1
            continue
        day = date(1899,12,30)+timedelta(days=int(meta['AX']))
        assert day.timetuple().tm_yday==int(meta['BI'][2:5])
        key = (day.isoformat(),meta['BI'],manual,int(meta['C']))
        z = depth_bin(depth,meta['BI'],meta['BG'])
        flow['unresolved' if auto not in ('a','i') else 'binary']+=1
        kept.append((key,meta['B'],z,int(urn),auto))
    print('unique matches',len(book),'maximum duration error (s)', max(differences))
    print('URN comparison',dict(rep),'eligibility',dict(flow))
    return kept


def compare(rows, include_uncertain, method):
    strata = defaultdict(lambda: [[],[]])
    for key,rec,z,noise,auto in rows:
        if not include_uncertain and auto not in ('a','i'):
            continue
        if 'depth' in method and z is None:
            continue
        identity = key+((rec,) if 'REC' in method else ())+((z,) if 'depth' in method else ())
        strata[identity][noise].append(int(auto!=key[2]))
    daily = defaultdict(list)
    print(method, 'uncertain as disagreement' if include_uncertain else 'binary')
    for key, (quiet,loud) in strata.items():
        if quiet and loud:
            daily[key[0]].append((Fraction(sum(quiet),len(quiet)),Fraction(sum(loud),len(loud)),
                                  len(quiet),len(loud)))
    effects = {}
    n = [0,0]
    strong = []
    for day,scores in sorted(daily.items()):
        quiet,loud,c0,c1 = zip(*scores)
        effects[day] = mean(loud)-mean(quiet)
        n[0]+=sum(c0)
        n[1]+=sum(c1)
        if min(sum(c0),sum(c1))>=5:
            strong.append(effects[day])
        print(day, len(scores),sum(c0),sum(c1),float(effects[day]))
    omissions = [float(mean(v for k,v in effects.items() if k!=d))
                 for d in effects] if len(effects)>1 else []
    print('common strata',sum(map(len,daily.values())), 'common observations',n,
          'days',len(effects),'at least five each',len(strong),
          'restricted gain',float(mean(strong)) if strong else None,
          'difference',float(mean(effects.values())) if effects else None,
          'omission range', (min(omissions),max(omissions)) if omissions else None)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    sample = records(Path(sys.argv[1]),Path(sys.argv[2]))
    for noise in (0,1):
        outcomes = Counter((k[2],a) for k,r,z,u,a in sample if u==noise)
        print('noise',noise,'manual and automatic',dict(outcomes))
        resolved = sum(v for (h,a),v in outcomes.items() if a in ('a','i'))
        disagreements = sum(v for (h,a),v in outcomes.items() if a in ('a','i') and a!=h)
        print('binary disagreements / total',disagreements, resolved,
              'including unresolved',disagreements+outcomes.total()-resolved, outcomes.total())
    for uncertain in (False,True):
        for level in ('primary','REC','depth','REC depth'):
            compare(sample,uncertain,level)
