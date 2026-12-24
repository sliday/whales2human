"""Recover the two members of prefix A out of four ungrouped late marks."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import runpy
import sys

import numpy as np
import soundfile as sf
import xlrd

here = Path(__file__).resolve().parent
root,anchor_file = map(Path,sys.argv[1:])
bootstrap = runpy.run_path(str(here/'id_bootstrap.py'))
choices = list(combinations(range(4),2))
methods = ('spectrum','level','background','interval','project','order')


def s07():
    features = here/'id-pooledlag-features.csv'
    assert sha256(features.read_bytes()).hexdigest()=='3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'
    with features.open() as f:
        meta = {int(r['clip']):r for r in csv.DictReader(f)}
    assert sha256(anchor_file.read_bytes()).hexdigest()=='5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'
    with anchor_file.open() as f:
        anchors = list(csv.DictReader(f))
    freq = Counter(r['window'] for r in anchors)
    marks = defaultdict(list)
    shift,component = {},{}
    for r in anchors:
        i = int(r['clip'])
        shift[i],component[i] = int(r['offset']),r['component']
        marks[i].append((int(r['local'])+shift[i],r['window']))
    digest = sha256()
    for i in range(1,363):
        digest.update(sha256((root/'S07'/f'{i}.wav').read_bytes()).digest())
    assert digest.hexdigest()=='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3'
    for i,j in combinations(sorted(marks),2):
        if component[i]!=component[j] or meta[i]['label']==meta[j]['label'] or meta[i]['type']!=meta[j]['type']:
            continue
        a,b = marks[i],marks[j]
        if max(a[0][0],b[0][0])>=min(a[-1][0],b[-1][0]):
            continue
        x,y = [sf.read(root/'S07'/f'{v}.wav',dtype='int16')[0] for v in (i,j)]
        lo,hi = max(shift[i],shift[j]),min(shift[i]+len(x),shift[j]+len(y))
        common = x[lo-shift[i]:hi-shift[i]]
        assert hi-lo>=2205 and np.array_equal(common,y[lo-shift[j]:hi-shift[j]])
        def clean(k):
            others = [t for h in marks if h!=k and component[h]==component[k] for t,_ in marks[h]]
            return [t-lo for t,w in marks[k] if freq[w]==1 and lo+1764<=t<hi-441
                    and all(abs(t-u)>441 for u in others)]
        left,right = clean(i),clean(j)
        if min(len(left),len(right))<4 or min(left[-2],right[-2])-max(left[1],right[1])<2205:
            continue
        yield component[i],meta[i]['day'],i,j,common,44100,left,right


def worksheets(remote):
    paths = bootstrap['paths'](root,remote)
    blocks = bootstrap['groups'](paths)[0] if remote else {}
    seen = set()
    for stem,file in sorted(paths.items()):
        group = min(blocks[stem]) if remote else stem[:5]
        path = file['.wav' if remote else '.flac']
        assert sf.info(path).subtype=='PCM_16'
        audio,fs = sf.read(path,dtype='int16',always_2d=True)
        assert fs==(96000 if remote else 60000)
        audio = audio[:,0]
        digest = sha256(audio.tobytes()).digest()
        if digest in seen:
            continue
        seen.add(digest)
        sheet = xlrd.open_workbook(str(file['.xls'])).sheet_by_index(0)
        rows = {}
        for j in range(0 if remote else 1,sheet.nrows):
            times = tuple(round(v*fs) for v in sheet.row_values(j)[0 if remote else 4:]
                          if isinstance(v,(int,float)))
            if times:
                rows.setdefault(times,j+1)
        used = set()
        def clean(times):
            return [t for t in times if all(abs(t-u)>fs//100 for k in rows if k!=times for u in k)]
        for (a,i),(b,j) in combinations(rows.items(),2):
            if {i,j}&used or max(a[0],b[0])>=min(a[-1],b[-1]):
                continue
            left,right = clean(a),clean(b)
            if min(len(left),len(right))<4 or min(left[-2],right[-2])-max(left[1],right[1])<fs//20:
                continue
            used.update([i,j])
            yield stem,group,i,j,audio,fs,left,right


def spectrum(z):
    mag = abs(np.fft.rfft(z*np.hanning(z.shape[1]),axis=1))[:,30:201]
    return mag/np.linalg.norm(mag,axis=1,keepdims=True)


def scores(early,late,z,bg):
    # No late labels enter these six-way scores.
    result = [[] for _ in methods]
    log_rms = np.log(np.sqrt(np.mean(z**2,axis=1)))[:,None]
    views = [spectrum(z),log_rms,spectrum(bg)]
    gap = early[:,1]-early[:,0]
    projected = early[:,1,None]+gap[:,None]*np.arange(1,3)
    copy = tuple(np.flatnonzero(np.argsort(early.ravel())<2))
    for pair in choices:
        other = [v for v in range(4) if v not in pair]
        take = np.array([pair,other])
        for out,x in zip(result,views):
            contrast = x[:2].mean(0)-x[2:4].mean(0)
            assigned = x[4+take].mean(1)
            out.append(contrast@(assigned[0]-assigned[1]))
        assigned_times = late[take]
        result[3].append(-sum(np.log((assigned_times[:,1]-assigned_times[:,0])/gap)**2))
        result[4].append(-np.sum((assigned_times-projected)**2))
        result[5].append(float(pair==copy))
    return dict(zip(methods,result))


def code(pair):
    return ''.join(str(v+1) for v in pair)


def panel(name,source,capture=None):
    stats = Counter()
    seen = set()
    for file,group,i,j,x,fs,a,b in source:
        stats['time'] += 1
        if a[0]>b[0]:
            a,b = b,a
        early = np.array([a[:2],b[:2]])
        order = np.argsort(a[-2:]+b[-2:])
        truth = tuple(np.flatnonzero(order<2))
        late = np.array(a[-2:]+b[-2:])[order]
        times = np.r_[early.ravel(),late]
        n = fs//100
        starts = times-round(.002*fs)
        if starts.min()<3*n or starts.max()+n>len(x):
            stats['edge'] += 1
            continue
        if min(np.diff(np.sort(times)))<n:
            stats['overlap'] += 1
            continue
        indices = starts[:,None]+np.arange(n)
        signal = x[indices]
        keys = {(fs,row.tobytes()) for row in signal}
        if len(keys)<8 or keys & seen:
            stats['duplicate'] += 1
            continue
        z,bg = [v-v.mean(1,keepdims=True) for v in (signal,x[indices-3*n])]
        if any(np.linalg.norm(v,axis=1).min()==0 for v in (z,bg)):
            stats['silent'] += 1
            continue
        seen.update(keys)
        clipped = int(abs(signal.astype(float)).max()>=.999*32768)
        stats['inclusive'] += 1
        stats['clipped'] += clipped
        raw = scores(early,late,z,bg)
        info = dict(panel=name,file=file,group=group,row1=i,row2=j,
                    truth=code(truth),reversal=int(0 not in truth),clipped=clipped)
        for key,values in raw.items():
            winners = [p for p,v in zip(choices,values) if v==max(values)]
            info[key] = '+'.join(map(code,winners))
            info[key+'_exact'] = int(truth in winners)/len(winners)
            info[key+'_partition'] = sum(p==truth or not set(p)&set(truth) for p in winners)/len(winners)
        if capture is not None and not clipped:
            capture(info,z)
        yield info
    print(name,dict(stats))


def report(tag,sub):
    if not sub:
        print(tag,'empty')
        return
    groups = sorted({r['group'] for r in sub})
    print(tag,len(sub),len({r['file'] for r in sub}),len(groups),sum(r['reversal'] for r in sub))
    for metric in ('exact','partition'):
        group_means = np.array([[np.mean([r[k+'_'+metric] for r in sub if r['group']==g])
                                 for k in methods] for g in groups])
        print(metric,'equal',np.round(group_means.mean(0),5),'counts',
              [sum(r[k+'_'+metric] for r in sub) for k in methods])
        if metric=='exact' and len(groups)>1:
            loo = (group_means.sum(0)-group_means)/(len(groups)-1)
            print('min gain omit',np.round((loo[:,0,None]-loo[:,1:]).min(0),5))


print('methods',*methods,'support pairs files groups reversals')
all_rows = []
for name,source in [('S07',s07()),('S04',worksheets(False)),('Remote',worksheets(True))]:
    data = list(panel(name,source))
    all_rows.extend(data)
    primary = [r for r in data if not r['clipped']]
    report('primary',primary)
    report('inclusive',data)
    for rev in (0,1):
        report(f'reversal={rev}',[r for r in primary if r['reversal']==rev])
    first = {}
    for r in primary:
        first.setdefault(r['file'],r)
    report('first',list(first.values()))
    for g in sorted({r['group'] for r in primary}):
        report(g,[r for r in primary if r['group']==g])
with (here/'id-interleaveaudit-decisions.csv').open('w') as f:
    out = csv.DictWriter(f,fieldnames=list(all_rows[0]),lineterminator='\n')
    out.writeheader()
    out.writerows(all_rows)
