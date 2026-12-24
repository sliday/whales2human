"""Compare squared shape and centered ACF on identical F 1+1+3 quartets."""
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys
import tempfile

import numpy as np
import openpyxl

here = Path(__file__).resolve().parent
root = Path(sys.argv[1])
source = Path(sys.argv[3])
assert sha256(source.read_bytes()).hexdigest()=='78ac831efec8735cb4912f00dde4a8cae493d77d69681c26e59d81209b88b8f0'
with tempfile.TemporaryDirectory() as tmp:
    script = Path(tmp)/source.name
    script.write_bytes(source.read_bytes())
    f = 'id-pooledlag-features.csv'
    (script.parent/f).write_bytes((here/f).read_bytes())
    g = runpy.run_path(str(script))
read = g['read']
clip,day,y,block,kind = (g[k] for k in ('clip','day','y','block','kind'))
locator = {int(r['clip']):int(r['line']) for r in read(here/'s07-join-audit/clip-rows.csv',
            '32e6191d3bbe28b43680dcec09abe1e69843de86059a2cb1be63a83ea081ba55')}
dc = dict(enumerate(read(root/'S01/DominicaCodas.csv',
            '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'),2))
path = root/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(path.read_bytes()).hexdigest()=='832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'
book = openpyxl.load_workbook(path,read_only=True,data_only=True)
sheet = iter(book.active.values)
header = next(sheet)
rows = [dict(zip(header,v)) for v in sheet]
book.close()


def raw(r):
    return tuple(float(r[k] or 0) for k in ['Length' if 'Length' in r else 'Duration']+
                 [f'ICI{i}' for i in range(1,10)])


def key(r):
    d = (date(1899,12,30)+timedelta(days=int(r['Date'])) if 'Length' in r else
         datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date())
    return d.isoformat(),int(r['nClicks']),tuple(round(x,4) for x in raw(r))


freq = Counter(key(r) for r in dc.values())
matches = defaultdict(list)
copies = Counter()
for r in rows:
    d,n,v = key(r)
    matches[d,n,v].append(r)
    copies[d,v[1:n]]+=1
shape = np.zeros((len(clip),4))
anchor = np.zeros_like(shape)
duration = np.zeros(len(clip))
keep = np.zeros(len(clip),bool)
attrition = Counter()
assert len({locator[c] for c in clip})==len(clip)==231
for i,c in enumerate(clip):
    a = dc[locator[c]]
    d,n,v = key(a)
    assert (d,a['IDN'],a['CodaType'])==(day[i],y[i],kind[i])
    if a['Unit']!='F' or kind[i]!='1+1+3' or n!=5 or g['count'][i]!=5:
        attrition['outside']+=1
        continue
    if freq[d,n,v]!=1 or len(matches[d,n,v])!=1 or copies[d,v[1:n]]!=1:
        attrition['key']+=1
        continue
    b = matches[d,n,v][0]
    if max(abs(x-z) for x,z in zip(raw(a),raw(b)))>1e-12:
        attrition['precision']+=1
        continue
    if (int(b['Unit']),str(b['WhaleID']),b['CodaName'])!=(3,y[i],kind[i]):
        attrition['labels']+=1
        continue
    assert len(y[i])==4 and y[i].isdigit() and int(y[i])>0
    attrition['linked']+=1
    keep[i] = True
    duration[i] = v[0]
    shape[i] = np.array(v[1:5])/sum(v[1:5])
    times = np.array(g['samples'][c])
    anchor[i] = np.diff(times)/(times[-1]-times[0])
    np.testing.assert_allclose(anchor[i],[float(g['features'][i][f'x{j}']) for j in range(4)],
                               atol=1e-12,rtol=0)
print('clip screen',dict(attrition))


def write(label,rows):
    with (here/f'id-pairmodal-{label}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def squared(m):
    return -np.sum((m[:,None]-m)**2,axis=2)


scores = dict(shape=squared(shape),anchor=squared(anchor),acf=g['cosine'],
              duration=g['duration_score'],length=-abs(duration[:,None]-duration))
def condition(m):
    for tag in ('shape','anchor'):
        for a,b in [(tag,'acf'),('acf',tag)]:
            m[f'{b}_given_{a}_miss'] = (m[f'{b}_on_{a}_miss']/m[a+'_miss']
                                              if m[a+'_miss'] else '')
    return m


used = defaultdict(set)
cells = []
metrics = {}
for r in g['cells']:
    if r['panel']!='type' or not r['supported']:
        continue
    u,v = r['pair'].split('/')
    (i,j),w,_ = g['draws'](r['a'],u,v,r['pure'])
    (k,l),z,_ = g['draws'](r['b'],u,v,r['pure'])
    ids = np.stack([np.repeat(i,len(k)),np.repeat(j,len(k)),np.tile(k,len(i)),np.tile(l,len(i))],axis=1)
    weights = (w[:,None]*z).ravel()
    mask = keep[ids].all(axis=1)
    row = {f:r[f] for f in ('dates','pair','pure','quartets')}
    row.update(retained=int(sum(mask)),components=len(np.unique(block[ids[mask]],axis=0)),
               clips=len(np.unique(ids[mask])))
    if not mask.any():
        cells.append(row)
        continue
    used[r['pure']].update(ids[mask].ravel())
    weights = weights[mask]/sum(weights[mask])
    i,j,k,l = ids[mask].T
    values = {}
    m = {}
    for method,s in scores.items():
        margin = s[i,k]+s[j,l]-(s[i,l]+s[j,k])
        credit = (margin>1e-10).astype(float)+.5*(abs(margin)<=1e-10)
        values[method] = credit
        m[method] = weights@credit
        m[method+'_miss'] = weights@(credit==0)
        m[method+'_ties'] = weights@(credit==.5)
    if row['retained']==r['quartets']:
        assert row['components']==r['components']
        for field in ('acf','duration'):
            assert abs(m[field]-r['cosine' if field=='acf' else field])<1e-10
    for tag in ('shape','anchor'):
        m[tag+'_both_miss'] = weights@((values[tag]==0)&(values['acf']==0))
        for a,b in [(tag,'acf'),('acf',tag)]:
            m[f'{b}_on_{a}_miss'] = weights@(values[b]*(values[a]==0))
            m[f'{b}_fix_{a}'] = weights@((values[a]==0)&(values[b]==1))
    m['timing_disagreement'] = weights@(values['anchor']!=values['shape'])
    metrics = list(m)
    cells.append(dict(**row,**condition(m)))
for pure,indices in used.items():
    print('pure / clips / components',pure,len(indices),len(set(block[list(indices)])))
write('cells',cells)
summary = []
for pure in (0,1):
    pool = [r for r in cells if r['pure']==pure and r['retained']]
    days = sorted({d for r in pool for d in r['dates'].split('/')})
    for omit in ['none','5727',*days]:
        sub = [r for r in pool if omit not in (r['dates']+'/'+r['pair']).split('/')]
        if not sub:
            continue
        for by in ('dates','pair'):
            result = condition({f:g['macro'](sub,f,by) for f in metrics})
            summary.append(dict(pure=pure,omit=omit,by=by,cells=len(sub),
                            dates=len({r['dates'] for r in sub}),pairs=len({r['pair'] for r in sub}),
                            retained=sum(r['retained'] for r in sub),**result))
write('summary',summary)
