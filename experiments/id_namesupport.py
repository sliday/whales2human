"""Balanced two-cluster challenge on fixed native peak lists."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys
import wave
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_namesupport_coverage import here,read,write


def proposal(values):
    one = sum(abs(values-np.median(values)))
    orders = [(0,j,*[i for i in [1,2,3] if i!=j]) for j in [1,2,3]]
    costs = [abs(values[a]-values[b])+abs(values[c]-values[d]) for a,b,c,d in orders]
    gain = 1-min(costs)/one if one else 0
    pair = costs.index(min(costs))+1 if costs.count(min(costs))==1 and gain>=.75 else 0
    return gain,pair


def score(root,ap):
    refs = read(ap,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    rows = read(here/'id-namesupport-support.csv','0643ed883371a3b12d73084ca87f3f25d2d465ae435cf0defde9023014be6f34')
    digest = sha256()
    for i in range(1,363):
        digest.update(sha256((root/'S07'/f'{i}.wav').read_bytes()).digest())
    if digest.hexdigest()!='3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
        raise ValueError('S07 release mismatch')
    shifts = defaultdict(dict)
    for r in refs:
        shifts[r['component']][r['clip']] = int(r['offset'])
    pcm = {}
    for c,group in shifts.items():
        out = bytearray()
        for i,start in sorted(group.items(),key=lambda z:z[1]):
            with wave.open(str(root/'S07'/f'{i}.wav')) as wav:
                assert (wav.getframerate(),wav.getsampwidth(),wav.getnchannels())==(44100,2,1)
                data = wav.readframes(wav.getnframes())
            a = 2*(start-min(group.values()))
            n = min(len(out)-a,len(data))
            assert n>=0 and out[a:a+n]==data[:n]
            out.extend(data[n:])
        pcm[c] = np.frombuffer(out,'<i2').astype(float)/32768
    for r in rows:
        x = pcm[r['component']]
        features = dict(lag=[],log_rms=[])
        for p in map(int,r['peaks'].split()):
            t = int(r['second'])*44100+p
            if t<88 or t+353>len(x):
                break
            v = x[t-88:t+353]
            v = v-v.mean()
            ac = np.correlate(v,v,'full')[440:]
            if not ac[0]:
                break
            features['lag'].append(89+int((abs(ac[89:221])/ac[0]).argmax()))
            features['log_rms'].append(float(np.log(np.sqrt(ac[0]/441))))
        for method,values in features.items():
            valid = len(values)==4
            gain,pair = proposal(np.array(values)) if valid else ('',0)
            names = r['names'].split()
            balanced = r['category']=='2+2'
            exact = bool(pair and balanced and names[0]==names[pair])
            yield dict(component=r['component'],second=r['second'],day=r['day'],method=method,
                       category=r['category'],values=' '.join(map(str,values)),gain=gain,
                       paired_rank=pair+1 if pair else '',issued=int(bool(pair)),withheld=int(valid and not pair),
                       unavailable=int(not valid),exact=int(exact),wrong=int(pair and balanced and not exact),
                       unsupported=int(pair and not balanced))


def summary(rows):
    for method in ('lag','log_rms'):
        for scope in ('all','clean','4+0','3+1','2+2','incomplete'):
            for day in ['all',*sorted({r['day'] for r in rows})]:
                sub = [r for r in rows if r['method']==method and day in ('all',r['day'])
                       and (scope in ('all',r['category']) or (scope=='clean' and r['category']!='incomplete'))]
                if not sub:
                    continue
                totals = {k:sum(r[k] for r in sub) for k in ('issued','withheld','unavailable','exact','wrong','unsupported')}
                assert totals['issued']==sum(totals[k] for k in ('exact','wrong','unsupported'))
                assert len(sub)==sum(totals[k] for k in ('issued','withheld','unavailable'))
                yield dict(method=method,scope=scope,day=day,n=len(sub),**totals)


if __name__=='__main__':
    rows = list(score(*map(Path,sys.argv[1:])))
    write('decisions',rows)
    write('summary',list(summary(rows)))
