"""File-level allocation of spare peak reviews on a fixed grid."""
from collections import Counter, defaultdict
import csv
from hashlib import file_digest
from pathlib import Path
import sys

import numpy as np
import xlrd
import soundfile as sf
from scipy.signal import butter, find_peaks, sosfiltfilt


here = Path(__file__).resolve().parent
root,table,internal,external = map(Path,sys.argv[1:])
manifest = {}
for k in ('paired-opening','inputs','may-audio'):
    for line in (here/(k+'.sha256')).read_text().splitlines():
        if line.strip():
            digest,name = line.split(maxsplit=1)
            manifest[name] = digest


def checked(path,digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(path)
    return path


def rows_for_file(panel,name,fs):
    rel = f'{panel}/{name}.xls'
    sheet = xlrd.open_workbook(str(checked(root/rel,manifest[rel]))).sheet_by_index(0)
    by_second = defaultdict(list)
    seen = set()
    for i in range(int(panel=='S04'),sheet.nrows):
        times = tuple(round(v*fs) for v in sheet.row_values(i)[4*int(panel=='S04'):]
                      if isinstance(v,(int,float)))
        if times in seen:
            continue
        seen.add(times)
        for t in times:
            by_second[t//fs].append((t%fs,i+1))
    return by_second


def lookup(path,digest):
    with checked(path,digest).open() as f:
        return {(r['file'],r['second']):r for r in csv.DictReader(f)}



def allocate(rows):
    chosen = defaultdict(dict)
    pools = {'relative': [], 'absolute': []}
    for r in rows:
        j, k = int(r['second']), int(r['gap'])
        h = list(map(float, r['heights'].split()))
        assert len(h)==13 and min(h)>0 and h==sorted(h,reverse=True)
        chosen[j]['uniform'] = 1
        for i in range(k,13):
            pools['relative'].append((-h[i]/h[k-1], j, i))
            pools['absolute'].append((-h[i], j, i))
    for mode, pool in pools.items():
        selected = sorted(pool)[:len(rows)]
        counts = Counter(j for _,j,_ in selected)
        assert len(selected)==len(rows)
        for j in chosen:
            chosen[j][mode] = counts[j]
    return chosen


def measure(r, fs, marks, inside, outside, budget):
    j, k = int(r['second']), int(r['gap'])
    t = np.array([a for a,_ in marks],int)
    labels = np.array([b for _,b in marks],int)
    assert len(t)==int(r['count'])
    times = np.array(r['picks'].split(),int)
    assert min(np.diff(sorted(times)))>fs//100
    d = abs(times[:,None]-t)
    best = (d<=fs//500)&(d==d.min(axis=1,keepdims=True,initial=fs))
    assert max(best.sum(0),default=0)<=1
    weights = best/np.maximum(best.sum(1,keepdims=True),1)
    target = best.any(axis=1)
    initial = int(target[:k].sum())
    n = len(t)
    info = dict(panel=r['panel'],file=r['file'],day=r['day'],second=j,count=n,k=k)
    # Both rankings are monotone in height within each second, including ties.
    for mode,b in budget.items():
        assert k+b<=13
        info[mode+'_ranks'] = ' '.join(map(str,range(k+1,k+b+1)))
    info.update(n=1,marked=int(n>0),before_full=int(initial==n>0),before_excess=k-initial,
                before_exact=int(initial==n==k))
    for mode,b in budget.items():
        hit = int(target[k:k+b].sum())
        total = initial+hit
        info.update({mode+'_slots':b,mode+'_empty':b*int(n==0),
                     mode+'_ordinary':b*int(1<=n<=12),mode+'_dense':b*int(n>12),
                     mode+'_ordinary_hits':hit*int(1<=n<=12),mode+'_dense_hits':hit*int(n>12),
                     mode+'_zero':int(b==0),mode+'_multiple':int(b>1),
                     mode+'_hit':hit,mode+'_unmatched':b-hit,mode+'_full':int(total==n>0),
                     mode+'_new':int(initial<n and total==n),mode+'_excess':k+b-total,
                     mode+'_exact':int(total==n==k+b)})
    key = r['file'],r['second']
    paired = key in inside and inside[key]['tie']=='0'
    held = paired and int(outside[key]['minimum'])>=2 and outside[key]['reverse']!=''
    for mode,ok in [('in',paired),('out',held)]:
        info[mode+'_n'] = int(ok)
        if ok:
            quiet = 'high' if mode=='out' and outside[key]['reverse']=='1' else 'low'
            low = labels==int(inside[key][quiet+'_row'])
            assert 0<low.sum()<n
        for rule,b in budget.items():
            info[mode+'_'+rule+'_slots'] = b*int(ok)
            for role in ['low','high']:
                value = 0.
                if ok:
                    mask = low if role=='low' else ~low
                    value = weights[k:k+b,mask].sum()
                info[f'{mode}_{rule}_{role}'] = value
    return info


def peaks(f,sos,j):
    fs = f.samplerate
    margin = fs//50
    start,end = j*fs-margin,(j+1)*fs+margin
    lo,hi = max(start,0),min(end,len(f))
    f.seek(lo)
    audio = f.read(hi-lo,always_2d=True)[:,0]
    x = np.pad(audio,(lo-start,end-hi),mode='reflect')
    z = abs(sosfiltfilt(sos,x))
    candidates = find_peaks(z)[0]
    candidates = candidates[(candidates>=margin)&(candidates<fs+margin)]
    picks = []
    for p in candidates[np.argsort(-z[candidates],kind='stable')]:
        if all(abs(p-q)>fs//100 for q in picks):
            picks.append(p)
            if len(picks)==13:
                break
    h = z[picks]
    assert len(h)==13 and min(h)>0
    gaps = np.log(h[:-1]/h[1:])
    return dict(picks=' '.join(map(str,np.array(picks)-margin)),
                heights=' '.join(map(str,h)),gap=int(gaps.argmax())+1,
                log_gap=float(gaps.max()))


def collect():
    inside = lookup(internal,'7c98d030ce48b33a3d196c2066d57ebac6ffb79e7ad11eb4d16e9ee6d0442045')
    outside = lookup(external,'71b3def074cd9fd8b2e960621822dc4250268e47a7e5644afa70c291bf5a7e9e')
    groups = defaultdict(list)
    for r in lookup(table,'db031cb4380f7a472bfa0e005022460d07cc01749731e062b53857ecb8ba97d2').values():
        groups[r['panel'],r['file']].append(r)
    for (panel,name),rows in groups.items():

        fs = 96000 if panel=='Remote' else 60000
        ext = 'wav' if panel=='Remote' else 'flac'
        rel, = [k for k in manifest if k.lower()==f'{panel}/{name}.{ext}'.lower()]
        with sf.SoundFile(checked(root/rel,manifest[rel])) as f:
            assert fs==f.samplerate and f.subtype=='PCM_16'
            sos = butter(4,[3000,20000],fs=fs,btype='bandpass',output='sos')
            raw = [peaks(f,sos,j) for j in range(len(f)//fs)]
        chosen = allocate([dict(second=j,**features) for j,features in enumerate(raw)])
        assert len(raw)==len(rows)
        annotation = rows_for_file(panel,name,fs)
        for r in rows:
            j = int(r['second'])
            assert abs(float(r['gap'])-raw[j]['log_gap'])<1e-10
            yield measure({**r,**raw[j]},fs,annotation[j],inside,outside,chosen[j])


def summarize(rows):
    for panel in ['Remote','S04']:
        data = [r for r in rows if r['panel']==panel]
        subsets = [('all','',data)]
        for stratum,subset in [('empty',[r for r in data if not r['count']]),
                               ('ordinary',[r for r in data if 1<=r['count']<=12]),
                               ('dense',[r for r in data if r['count']>12])]:
            subsets.append(('stratum',stratum,subset))
        for attr in ['file','day']:
            for key in sorted({r[attr] for r in data}):
                subsets.append((attr,key,[r for r in data if r[attr]==key]))
                if attr=='day':
                    subsets.append(('drop_day',key,[r for r in data if r[attr]!=key]))
        for scope,key,sub in subsets:
            fields = list(rows[0])[9:]
            yield dict(panel=panel,scope=scope,key=key,**{k:sum(r[k] for r in sub) for k in fields})


def save(kind,rows):
    with (here/f'id-filepool-{kind}.csv').open('w') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


rows = list(collect())
assert len(rows)==7414
save('seconds',rows)
save('summary',list(summarize(rows)))
