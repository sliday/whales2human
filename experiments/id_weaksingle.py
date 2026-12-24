"""Frozen historical and batch review on single early links."""
import csv
from pathlib import Path
import sys
import numpy as np

here = Path(__file__).resolve().parent
src = Path(sys.argv[2]) if len(sys.argv)>2 else here
sys.path[:0] = [str(here),str(src.resolve())]
import id_lagtag as lt
import id_twoarrays as old
import id_relink as rl
from id_weakmask import waves, read, fs, band, corr
lt.old = old
root = Path(sys.argv[1])
with (src/'id-weakrecover-calls.csv').open() as f:
    history = [(v['day'],float(v['winner'])) for v in csv.DictReader(f) if v['call']]


def spectrum(audio, q):
    v = audio[q-64:q+64].astype('float32').astype(float)
    v -= v.mean()
    p = abs(np.fft.rfft(v*np.hanning(128),256))**2
    hz = np.fft.rfftfreq(256,1/fs)
    edges = np.linspace(500,7800,13)
    p /= max(p[(hz>=500)&(hz<=7800)].sum(),1e-12)
    z = 10*np.log10(1e-12+np.array([p[(hz>=l)&(hz<h)].mean() for l,h in zip(edges,edges[1:])]))
    return z-z.mean()


def replay(panel):
    folder = root/('twoarrays' if panel=='transfer' else 'twoarrays-interior')
    seen = set()
    for name,r in read(panel).items():
        day = name.split('.')[1][:8]
        if panel=='transfer' and day not in seen:
            seen.add(day)
            continue
        past = [v for d,v in history if d<day]
        threshold = np.median(past) if past else None
        offset = int(r['offset'])-51
        x = rl.series(folder,name,0)
        z = rl.series(folder,r['second'],offset)
        file_rows = []
        loaded = False
        for i,(a,b) in enumerate(zip(x,z)):
            links = lt.seeds(a,b)
            if len(links)!=1:
                continue
            k = next(iter(links))
            lag = round(links[k][1]*fs)
            if not loaded:
                A,B = waves(panel,r)
                loaded = True
            start = i*20*fs
            profile = np.array([spectrum(A,round(t*fs)+start) for t in a[k] if 2<=t<7])
            center = np.median(profile,axis=0)
            radius = 2*np.median(np.linalg.norm(profile-center,axis=1))
            pool = np.rint(np.concatenate(list(b.values()))*fs).astype(int)
            for t,target in sorted((u,j) for j,v in a.items() for u in v if 12.02<=u<16):
                q = round(t*fs)+start
                error = int(min(abs(pool+start-q-lag)))
                item = dict(panel=panel,day=day,file=name,block=i,sample=q,seed=k,target=target,
                            known=int(k==target),past=len(past),threshold=threshold,
                            timing=int(error<=160),gate=0,prior=0)
                if error<=160:
                    u = band(A,q)[768:928]
                    score = corr(u-u.mean(),band(B,q+lag+offset*fs)[608:1088])
                    dist = np.linalg.norm(spectrum(A,q)-center)
                    item.update(gate=int(dist<=radius),prior=int(bool(past) and score>=threshold),
                                spectrum=-dist,radius=radius,residual=-error,winner=score)
                file_rows.append(item)
        active = [v for v in file_rows if v['timing']]
        n = sum(v['prior'] for v in active)
        for field in ('winner','spectrum','residual'):
            for j,v in enumerate(sorted(active,key=lambda e:(-e[field],e['sample']))):
                v['half_'+field] = int(j<len(active)//2)
                if field!='winner':
                    v['matched_'+field] = int(j<n)
        print('file',name,'history',len(past),'threshold',threshold,'queries',len(file_rows),
              'timing',len(active),'prior',n)
        yield from file_rows


def accepted(part,field):
    v = [r for r in part if r.get(field)]
    h = sum(r['known'] for r in v)
    return len(v),h,len(v)-h


rows = []
for panel in ('transfer','interior'):
    sub = list(replay(panel))
    rows.extend(sub)
    support = (len(sub),sum(v['known'] for v in sub),*accepted(sub,'timing'),*accepted(sub,'gate'))
    print('support',panel,support)
    assert support==((707,327,308,272,36,154,150,4) if panel=='transfer' else
                     (961,501,447,422,25,324,311,13))
    days = sorted({r['day'] for r in sub})
    print('panel date files blocks known outside initial_refused method calls hits false additional_refused')
    for day in ['all','history','cold']+days+['-'+d for d in days]:
        p = [v for v in sub if day in ('all',v['day'],'history' if v['past'] else 'cold')
             or (day.startswith('-') and day[1:]!=v['day'])]
        h = sum(v['known'] for v in p)
        init = sum(v['timing'] for v in p)
        for method in ('timing','gate','half_winner','half_spectrum','half_residual',
                       'prior','matched_spectrum','matched_residual'):
            a = accepted(p,method)
            print(panel,day,len({v['file'] for v in p}),len({(v['file'],v['block']) for v in p}),
                  h,len(p)-h,len(p)-init,method,*a,init-a[0])
with (here/'id-weaksingle-calls.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=max(rows,key=len).keys(),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
