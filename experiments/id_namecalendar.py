"""Restrict historical references to shared dates or PCM component IDs."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-namecalendar-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def profile(x,centers):
    curves = []
    for a in centers:
        v = x[a-88:a+353].astype(float)
        assert len(v)==441
        v -= v.mean()
        norm = v@v
        assert norm>0
        curves.append([abs(v[t:]@v[:-t])/norm for t in range(89,221)])
    y = np.mean(curves,axis=0)
    return int(y.argmax())+89,y


def combine(items):
    return np.median([v[0] for v in items]),np.mean([v[1] for v in items],axis=0)


def compare(query,ref):
    def contrast(cost):
        return sum(cost(query[j],ref[1-j])-cost(query[j],ref[j]) for j in (0,1))
    lag = contrast(lambda a,b:abs(a[0]-b[0]))
    curve = contrast(lambda a,b:np.mean((a[1]-b[1])**2))
    credit = lambda d:.5 if abs(d)<=1e-12 else float(d>0)
    return dict(lag=credit(lag),curve=credit(curve),lag_margin=lag,curve_margin=curve)


def evaluate(root,ap,qp,mp,dp):
    anchors = read(ap,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
    cases = read(qp,'963dc7fd02467c636059507b8857ab71ee39ebb05ba58a36a381142fe4063f96')
    local = {(r['clip'],int(r['anchor'])):int(r['center']) for r in read(mp,
        '2651d8d69fec1569b58419818dbae0c73a5c9108ed6f900db447903bada5c93e')}
    reference = {(r['component'],r['second'],r['mode']):r for r in read(dp,
        '92400999ded348501da80678163d1ae740ceb592d59cef823bb43bcecb768abb')}
    digest = sha256()
    audio = {}
    for j in range(1,363):
        path = root/'S07'/f'{j}.wav'
        digest.update(sha256(path.read_bytes()).digest())
        if str(j) in meta:
            with wave.open(str(path)) as f:
                assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(44100,2,1)
                audio[str(j)] = np.frombuffer(f.readframes(f.getnframes()),'<i2')
    if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
        raise ValueError('S07 release mismatch')
    freq = Counter(r['window'] for r in anchors)
    skip = {r['clip'] for r in anchors if freq[r['window']]>1}
    comps = {r['clip']:r['component'] for r in anchors}
    dates = {}
    groups = defaultdict(list)
    for i,r in meta.items():
        assert dates.setdefault(comps[i],r['day'])==r['day']
        if i not in skip:
            times = [int(a['local']) for a in anchors if a['clip']==i]
            groups[r['label'],comps[i]].append(profile(audio[i],times))
    gallery = {key:combine(items) for key,items in groups.items()}
    for r in cases:
        c,s,day = r['component'],r['second'],r['day']
        ids = [r['clip0'],r['clip1']]
        names = [meta[i]['label'] for i in ids]
        assert all(comps[i]==c and meta[i]['day']==day for i in ids)
        assert sorted(names)==r['names'].split()
        query = {}
        for mode in ('original','refined'):
            q = []
            for j,i in enumerate(ids):
                t = list(map(int,r['anchors'+str(j)].split()))
                q.append(profile(audio[i],t if mode=='original' else [local[i,a] for a in t]))
            query[mode] = q
        for omit in ['none',*sorted(d for d in set(dates.values()) if d<day)]:
            pools = [{b:v for (n,b),v in gallery.items() if n==name and dates[b]<day and dates[b]!=omit}
                     for name in names]
            common = set(pools[0])&set(pools[1])
            shared = {dates[b] for b in pools[0]}&{dates[b] for b in pools[1]}
            for rule in ('full','dates','pcm'):
                refs = []
                detail = dict(component=c,second=s,day=day,names=r['names'],omit=omit,rule=rule,
                              shared_dates=' '.join(sorted(shared)),shared_pcm=' '.join(sorted(common,key=int)))
                for j,p in enumerate(pools):
                    chosen = [b for b in sorted(p,key=int) if rule=='full' or
                              (rule=='dates' and dates[b] in shared) or (rule=='pcm' and b in common)]
                    detail[f'blocks{j}'] = len(chosen)
                    detail[f'dates{j}'] = len({dates[b] for b in chosen})
                    if not chosen:
                        continue
                    if rule=='dates':
                        values = [combine([p[b] for b in chosen if dates[b]==d]) for d in sorted(shared)]
                    else:
                        values = [p[b] for b in chosen]
                    refs.append(combine(values))
                for mode,q in query.items():
                    result = compare(q,refs) if len(refs)==2 else dict(lag='',curve='',lag_margin='',curve_margin='')
                    if rule=='full' and omit=='none':
                        check = reference[c,s,mode]
                        assert all(result[m]==float(check[m]) for m in ['lag','curve'])
                        assert abs(result['curve_margin']-float(check['delta']))<1e-13
                    yield dict(detail,mode=mode,available=int(len(refs)==2),**result)


def summarize(rows):
    index = {(r['mode'],r['component'],r['second'],r['rule'],r['omit']):r for r in rows}
    groups = defaultdict(list)
    days = sorted({r['day'] for r in rows})
    for r in rows:
        key = r['mode'],r['rule'],r['omit']
        groups[key+('all',)].append(r)
        groups[key+('5560/5561' if r['names']=='5560 5561' else 'others',)].append(r)
        if r['omit']=='none':
            groups[key+(r['day'],)].append(r)
            for d in days:
                if d!=r['day']:
                    groups[key+('drop'+d,)].append(r)
    for (mode,rule,omit,label),sub in groups.items():
        before = [index[mode,r['component'],r['second'],rule if omit!='none' else 'full','none'] for r in sub]
        paired = [(x,y) for x,y in zip(before,sub) if x['available'] and y['available']]
        comp = Counter(x['component'] for x,y in paired)
        entry = dict(mode=mode,rule=rule,omit=omit,subset=label,n=len(sub),
                     available_before=sum(x['available'] for x in before),paired=len(paired),components=len(comp))
        for method in ('lag','curve'):
            for tag,j in [('before',0),('after',1)]:
                values = [p[j][method] for p in paired]
                for k,v in [('correct',1),('tie',.5),('wrong',0)]:
                    entry[f'{method}_{tag}_{k}'] = values.count(v)
                entry[f'{method}_{tag}'] = np.mean(values) if values else ''
                entry[f'{method}_{tag}_component'] = (sum(p[j][method]/comp[p[j]['component']]
                    for p in paired)/len(comp) if comp else '')
            entry[method+'_changed'] = sum(a[method]!=b[method] for a,b in paired)
        yield entry


if __name__=='__main__':
    rows = list(evaluate(*map(Path,sys.argv[1:])))
    write('decisions',rows)
    write('summary',list(summarize(rows)))
