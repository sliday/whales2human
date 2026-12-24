"""Prior RMS matches and exact joint order controls after supplied pair assignments."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import csv
import sys
import wave
import numpy as np

here = Path(__file__).parent
methods = ('lag','rms','higher','fixed')


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-namebias-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def score(a,b):
    return float((1+np.sign(a-b))/2)


def assignment(pair,ref):
    costs = [sum(abs(x-y) for x,y in zip(pair,order)) for order in [ref,ref[::-1]]]
    return .5 if costs[0]==costs[1] else float(costs[0]<costs[1])


def evaluate(root,anchor_path,ref_path,chain_path):
    anchors = read(anchor_path,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
    cases = read(ref_path,'963dc7fd02467c636059507b8857ab71ee39ebb05ba58a36a381142fe4063f96')
    surviving = {(r['component'],r['second']):int(r['complete']) for r in read(chain_path,
        'b450d112eb5aba435a7f08fffe717db222d12fd5534cd2fe92973d66f648ec64')}
    audio = {}
    digest = sha256()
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
    affected = {r['clip'] for r in anchors if freq[r['window']]>1}
    comps,cuts,curves,clipped = {},defaultdict(dict),defaultdict(dict),{}
    groups = defaultdict(list)
    for r in anchors:
        i,t,c = r['clip'],int(r['local']),r['component']
        assert comps.setdefault(i,c)==c
        groups[c].append((t+int(r['offset']),i,t,r['window'],int(r['offset'])))
        x = audio[i][t-88:t+353].astype(float)/32768
        assert len(x)==441 and np.std(x)>0
        clipped[i,t] = int(max(abs(x))>=.999)
        cuts[i][t] = np.std(x)
        x -= x.mean()
        ac = np.correlate(x,x,'full')[440:]
        curves[i][t] = abs(ac[89:221])/ac[0]

    def features(i,times):
        level = np.median([cuts[i][t] for t in times])
        lag = int(np.mean([curves[i][t] for t in times],axis=0).argmax())+89
        return level,lag

    gallery = {i:features(i,cuts[i]) for i in meta if i not in affected}
    for r in cases:
        c = r['component']
        names = r['names'].split()
        out = {k:r[k] for k in ('component','second','day','names','first','clip0','clip1')}
        out['complete'] = surviving[c,r['second']]
        start = min(row[-1] for row in groups[c])+44100*int(r['second'])
        selected = defaultdict(list)
        for t,i,a,w,o in sorted(groups[c]):
            if start<=t<start+44100 and freq[w]==1 and sum(abs(t-u)<=441 for u,*_ in groups[c])==1:
                selected[meta[i]['label']].append((i,a))
        out['clipped'] = 0
        query,refs = [],[]
        for j in '01':
            i = r['clip'+j]
            n = meta[i]['label']
            assert comps[i]==c and meta[i]['day']==r['day'] and n in names
            assert (j=='0')==(r['first']==n)
            times = list(map(int,r['anchors'+j].split()))
            assert selected[n][:2]==[(i,t) for t in times]
            out['clipped'] |= max(clipped[i,t] for t in times)
            q = features(i,times)
            assert q[1]==int(r['query'+j])
            past = defaultdict(list)
            for u,values in gallery.items():
                if meta[u]['label']==n and meta[u]['day']<r['day']:
                    assert comps[u]!=c
                    past[comps[u]].append(values)
            g = np.median([np.median(v,axis=0) for v in past.values()],axis=0)
            assert len(past)==int(r['blocks'+j]) and g[1]==float(r['median'+j])
            out['query_rms'+j],out['prior_rms'+j] = q[0],g[0]
            query.append(q)
            refs.append(g)
        x,y = np.array(query).T
        a,b = np.array(refs).T
        out['lag'] = assignment(y,b)
        assert out['lag']==float(r['lag'])
        # Compare linear costs with exact interval overlap to avoid cancellation ties.
        overlap = min(max(x),max(a))-max(min(x),min(a))
        out['higher'] = score((x[0]-x[1])*(a[0]-a[1]),0)
        out['rms'] = out['higher'] if overlap>0 else .5
        out['contrast'] = abs(20*np.log10(x[0]/x[1]))
        out['louder'] = meta[r['clip'+str(int(x[1]>x[0]))]]['label'] if x[0]!=x[1] else ''
        yield out


def fixed(rows):
    for r in rows:
        counts = Counter(a['louder'] for a in rows if a['names']==r['names'] and a['louder'])
        r['fixed'] = score(2*counts[r['louder']],sum(counts.values())) if r['louder'] else .5


def summary(rows):
    sub = dict(all=rows,similar=[r for r in rows if r['contrast']<=3],
               different=[r for r in rows if r['contrast']>3],
               clipped=[r for r in rows if r['clipped']],clean=[r for r in rows if not r['clipped']],
               recovered=[r for r in rows if r['complete']],incomplete=[r for r in rows if not r['complete']],
               minority=[r for r in rows if r['fixed']==0],equal_majority=[r for r in rows if r['fixed']==.5],
               reversal=[r for r in rows if r['higher']==0],rms_tie=[r for r in rows if r['rms']==.5],
               rms_wrong=[r for r in rows if r['rms']==0])
    for key in ('names','day'):
        for v in sorted({r[key] for r in rows}):
            sub[v] = [r for r in rows if r[key]==v]
            if key=='names':
                for label in v.split():
                    sub[v+' louder '+label] = [r for r in sub[v] if r['louder']==label]
    for label,group in sub.items():
        comp = Counter(r['component'] for r in group)
        out = dict(group=label,n=len(group),components=len(comp))
        for method in methods:
            for v,key in [(1,'correct'),(.5,'tie'),(0,'wrong')]:
                out[method+'_'+key] = sum(r[method]==v for r in group)
            out[method+'_credit'] = np.mean([r[method] for r in group]) if group else ''
            out[method+'_component'] = (sum(r[method]/comp[r['component']] for r in group)/len(comp)
                                        if group else '')
        yield out


def conditional(rows):
    comps = sorted({r['component'] for r in rows})
    assert len(comps)==18 and len(rows)==20
    swaps = (np.arange(1<<len(comps))[:,None]>>np.array([comps.index(r['component']) for r in rows]))&1
    mask = np.ones(len(swaps),bool)
    for pair in sorted({r['names'] for r in rows}):
        for field in ('first','louder'):
            sign = np.array([0 if r['names']!=pair or not r[field] else
                             1 if r[field]==pair.split()[0] else -1 for r in rows])
            mask &= (swaps@sign==0)
    count = Counter(r['component'] for r in rows)
    lag = np.array([r['lag'] for r in rows])
    credit = np.where(swaps[mask],1-lag,lag)
    print('admissible',len(credit),'of',len(swaps))
    for label,w in [('seconds',np.ones(len(rows))),('components',np.array([1/count[r['component']] for r in rows]))]:
        values = credit@w/sum(w)
        observed = lag@w/sum(w)
        above = sum(values>=observed-1e-12)
        print(label,'observed',observed,'mean',values.mean(),'at least',above,'fraction',above/len(values))


if __name__=='__main__':
    rows = list(evaluate(*map(Path,sys.argv[1:])))
    fixed(rows)
    write('decisions',rows)
    write('summary',list(summary(rows)))
    conditional(rows)
