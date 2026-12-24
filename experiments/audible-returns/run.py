"""Opening sound vs recency. No training."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
import hashlib
from pathlib import Path
import subprocess
import sys
import numpy as np
from scipy.io import wavfile
from scipy.stats import binom
import xlrd

exp = Path(__file__).resolve().parents[1]
days = {'CETI22-027':'2022-07-09'}
for i,j in zip([70,86,104,109,116,157,184,192,205,221,225,232],[1,2,3,4,4,7,10,10,13,13,13,15]):
    days[f'CETI23-{i:03d}'] = f'2023-03-{j:02d}'


def audio(path):
    if path.suffix == '.WAV':
        rate,x = wavfile.read(path,mmap=True)
        assert rate==96000
        return rate,x if x.ndim==1 else x[:,0]
    raw = subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(path),
                                   '-af','pan=mono|c0=c0','-f','f64le','-'])
    return 60000,np.frombuffer(raw,'<f8')


def feature(x,fs,t,offset=0):
    ms = fs//1000
    k = int(t*fs+D('.5'))+(offset-1)*ms
    if k<0 or k+4*ms>len(x):
        return
    v = x[k:k+4*ms].astype(float)
    z = np.fft.rfft((v-v.mean())*np.hanning(len(v)))
    a = np.linalg.norm(z[12:96].reshape(21,4),axis=1)
    if a.any():
        return a/np.linalg.norm(a), np.log(max(1e-15,np.sqrt(np.mean(v*v))))


def symbol(t,ok):
    g = [b-a for a,b in zip(t,t[1:])]
    if ok and 2<=len(g)<=40 and min(g)>0:
        r = round(g[-1]*(len(g)-1)/sum(g[:-1]),9)
        return int(r>=D('.8'))+int(r>D('1.25'))


def rows(path,may):
    sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
    for i in range(int(may),sh.nrows):
        v = sh.row_values(i)
        t = [D(str(x)) for x in v[4 if may else 0:] if x!='']
        if may:
            t.sort()
        if len(t)>=2-int(may):
            yield t[0],i+1,t,symbol(t,not may or len(t)==v[0]),v[1] if may else None


def similar(a,c,d):
    if all(x is not None for x in [a,c,d]):
        return bool((a[0]-c[0])@d[0]>1e-12)


def duplicate(t,u):
    return len(t)==len(u) and all(abs((b-a)-(d-c))<=D('.002')
                                   for a,b,c,d in zip(t,t[1:],u,u[1:]))


def prepare(root,detectors):
    pins = {}
    for f in ['paired-opening.sha256','missed-codas/inputs.sha256']:
        for line in (exp/f).read_text().splitlines():
            h,p = line.split()
            pins[p] = h
    files = sorted(r['path'] for r in csv.DictReader(
        (exp/'remote-shortage-files.tsv').read_text().splitlines(),delimiter='\t'))
    for p in files:
        if hashlib.sha256((root/p).read_bytes()).hexdigest()!=pins[p]:
            raise ValueError(p)
    alt = defaultdict(list)
    for mode,path in zip('AB',detectors):
        with open(path) as f:
            for i,r in enumerate(csv.DictReader(f),2):
                t = list(map(D,r['times'].split()))
                alt[r['rec'],mode].append((t[0],i,t,symbol(t,True),None))
    panels = defaultdict(list)
    flow = defaultdict(Counter)
    for p in files:
        if not p.endswith('.xls'):
            continue
        path = root/p
        stem = path.stem
        if stem in ('sw140b_Coda_27','sw143a_Coda_8'):
            continue
        may = stem.startswith('sw')
        day = ('2018-05-20' if stem.startswith('sw140') else '2018-05-23') if may else days.get(stem,'?')
        fs,x = audio(path.with_suffix('.flac' if may else '.WAV'))
        for mode in ['xls']+([] if may else list('AB'[:len(detectors)])):
            name = mode+'-'+('May' if may else 'Remote' if day!='?' else 'unknown')
            cnt = flow[name]
            s = sorted(rows(path,may) if mode=='xls' else alt[stem,mode])
            cnt.update(files=1,rows=len(s))
            for i in range(3,len(s)):
                w = s[i-3:i+1]
                t = [r[2] for r in w]
                a,b,c,d = [r[3] for r in w]
                if not all(0<q[0]-p[0]<=10 for p,q in zip(t,t[1:])):
                    cnt['clock']+=1
                elif None in [a,b,c] or max(z[-1] for z in t[:3])>t[3][0]-D('.1'):
                    cnt['history']+=1
                elif a==c:
                    cnt['same']+=1
                else:
                    cnt['eligible']+=1
                    on = [t[j][0] for j in (0,2,3)]
                    f = [feature(x,fs,u) for u in on]
                    pick = similar(*f)
                    if pick is None:
                        cnt['abstain']+=1
                        continue
                    cnt['switch']+=pick
                    if d is None or t[3][1]*fs<=int(on[-1]*fs+D('.5'))+fs*3//1000:
                        cnt['missing']+=1
                        continue
                    l,h,k = [v[1] for v in f]
                    def peak(u):
                        j = int(u*fs+D(".5"))-fs//1000
                        return float(np.max(np.abs(x[j:j+fs//250].astype(float))))
                    early = [feature(x,fs,u,-20) for u in on]
                    assert all(v is not None for v in early)
                    e,g,m = [v[1] for v in early]
                    panels[name].append(dict(file=stem,day=day,i=i,line=w[-1][1],a=a,b=b,c=c,d=d,
                        levels=(l,h,k),pick=pick,level=abs(l-k)<abs(h-k),before=similar(*(feature(x,fs,u,-20) for u in on)),
                        noise=abs(e-m)<abs(g-m),strong=all(peak(u)>=2*peak(u-D(".02")) for u in on),
                        diff=f[0][0]-f[1][0],sound=f[2][0],roles=[r[4] for r in w],
                        clear=all(p[-1]<q[0] for p,q in zip(t,t[1:])),
                        isolated=not any(abs(z-u)<=D(".005") for j,u in zip((i-3,i-1,i),on)
                                         for k,row in enumerate(s) if j!=k for z in row[2]),
                        unique=not any(duplicate(p,q) for p,q in zip(t,t[1:]))))
    return panels,flow


def power(n):
    return binom.sf(binom.ppf(.95,n,.5),n,.65)


def support(panel):
    last = defaultdict(lambda:-4)
    counts = Counter()
    for r in panel:
        if r['pick'] and r['i']-last[r['file']]>=4:
            last[r['file']]=r['i']
            counts[r['day']]+=1
    print(len(panel),sum(r['pick'] for r in panel),sum(counts.values()),
          round(power(sum(counts.values())),4),dict(counts))


if __name__=='__main__':
    panels,flow = prepare(Path(sys.argv[1]),sys.argv[3:])
    print('first n',next(n for n in range(1,500) if power(n)>=.8))
    for name,panel in sorted(panels.items()):
        print(name,dict(flow[name]))
        support(panel)


def correct(r,rule):
    a,b,c = r['a'],r['b'],r['c']
    return (r[rule] if rule in 'abc' else
            (b if a==b else c) if rule=='vote' else
            a if r[rule] else c)==r['d']


def stats(p):
    switch = [r for r in p if r['pick']]
    return (len(p),*[sum(correct(r,k) for r in p) for k in ('pick','c','a','b','vote','level')],
            len(switch),*[sum(correct(r,k) for r in switch) for k in 'ac'])


def rotations(p):
    rng = np.random.default_rng(1841)
    by = defaultdict(list)
    for r in p:
        by[r['file']].append(r)
    scores = []
    for _,group in sorted(by.items()):
        delta = np.stack([r['diff'] for r in group])
        x = np.stack([r['sound'] for r in group])
        wins = np.array([int(correct(r,'a'))-int(correct(r,'c')) for r in group])
        dots = delta@x.T
        scores.append([sum(wins[dots[np.arange(len(group)),np.roll(np.arange(len(group)),i)]>1e-12])
                       for i in range(len(group))])
    obs = sum(s[0] for s in scores)
    assert obs==stats(p)[1]-stats(p)[2]
    null = np.array([sum(s[rng.integers(len(s))] for s in scores) for _ in range(999)])
    print('rotation',obs,(null<obs).sum(),(null==obs).sum(),round(null.mean(),3))


def score(name,p):
    print(name,stats(p))
    rotations(p)
    base = [r for r in p if r['before'] is not None]
    print('background',len(base),sum(correct(r,'pick') for r in base),sum(correct(r,'before') for r in base))
    for k in ('clear','unique','isolated'):
        print(k,stats([r for r in p if r[k]]))
    print('ABB',stats([r for r in p if r['b']==r['c']]))
    for day in sorted({r['day'] for r in p}-{'?'}):
        print(day,stats([r for r in p if r['day']==day]),'omit',stats([r for r in p if r['day']!=day])[:3])
    if name=='xls-May':
        print('no140a',stats([r for r in p if not r['file'].startswith('sw140a')]))
        for day in ['2018-05-20','2018-05-23','both']:
            q = [r for r in p if r['roles'][0]!=r['roles'][2] and day in (r['day'],'both')]
            print('role',day,stats(q),sum(r['pick']==(r['roles'][0]==r['roles'][3]) for r in q),
                  sum(correct(r,'a' if r['roles'][0]==r['roles'][3] else 'c') for r in q))


if __name__=='__main__' and sys.argv[2]=='score':
    lines = []
    for name,p in sorted(panels.items()):
        score(name,p)
        if name.startswith('xls'):
            lines.extend(f"{r['file']}:{r['line']}:{int(r['pick'])}:{r['d']}\n" for r in p)
    print('worksheet digest',hashlib.sha256(''.join(sorted(lines)).encode()).hexdigest())


def choices(group,k):
    by = defaultdict(list)
    for r in group:
        by[r['file']].append(r)
    obs = exp = 0
    for q in by.values():
        na = sum(t[k] for t in q)
        same = [t['roles'][0]==t['roles'][3] for t in q]
        obs += sum(t[k]==u for t,u in zip(q,same))
        exp += (na*sum(same)+(len(q)-na)*(len(q)-sum(same)))/len(q)
    return int(obs),round(float(exp),2)


if __name__=='__main__' and sys.argv[2]=='score':
    for name,p in sorted(panels.items()):
        q = [r for r in p if r['strong']]
        print('strong',name,stats(q),'earlier level',sum(correct(r,'noise') for r in p))
    for tag in ('sw140a','sw140b','sw143a','all'):
        for omit in range(1+(tag!='all')):
            for unequal in [True,False]:
                q = [r for r in panels['xls-May'] if (r['file'].startswith(tag) != bool(omit) or tag=='all')
                     and (r['roles'][0]!=r['roles'][2])==unequal]
                print(tag,omit,unequal,stats(q),*(choices(q,k) for k in ('level','pick','noise') if unequal))


def mixed(p):
    by = defaultdict(list)
    for r in p:
        if r['roles'][0]!=r['roles'][2]:
            by[r['file']].append(r)
    tables = []
    for _,group in sorted(by.items()):
        def trial(j):
            role = hits = diff = 0
            for i,r in enumerate(group):
                a,c,_ = r['levels']
                z = group[(i-j)%len(group)]['levels'][2]
                take = abs(a-z)<abs(c-z)
                same = take==(r['roles'][0]==r['roles'][3])
                gain = correct(r,'a' if take else 'c')-correct(r,'a')
                role += int(same)
                hits += gain
                diff += int(same and gain!=0)
            return role,hits,diff
        tables.append([trial(j) for j in range(len(group))])
    rng = np.random.default_rng(1841)
    obs = np.sum([s[0] for s in tables],axis=0)
    sims = np.array([np.sum([s[rng.integers(len(s))] for s in tables],axis=0) for _ in range(999)])
    print('mixed',len(p),obs,(sims<obs).sum(0),(sims==obs).sum(0),sims.mean(0))


if __name__=='__main__' and sys.argv[2]=='score':
    may = panels['xls-May']
    for day in ['2018-05-20','2018-05-23','both']:
        mixed([r for r in may if day in ('both',r['day'])])
    for name,p in sorted(panels.items()):
        if name.startswith('xls'):
            for cls in 'acd':
                case = next((r for r in p if r['pick'] and
                             (r['d']==r[cls] if cls!='d' else r['d'] not in (r['a'],r['c']))),None)
                if case:
                    print(name,cls,case['file'],case['line'],[case[j] for j in 'abcd'])
