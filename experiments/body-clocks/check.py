"""Recount forecasts, verify the sensor cutoff and audit near-onset matches.
Run with -I and assertions enabled. Does not import the scoring code.
"""
from collections import defaultdict
from decimal import Decimal
from functools import lru_cache
from math import ceil
from pathlib import Path
from runpy import run_path
from statistics import mean
import csv
import json
import sys
import numpy as np

EXP = Path(__file__).resolve().parents[1]
META = EXP/'galapagos-ocean/extensions/dominica'
LAB = EXP/'behaviour-labels'
MAT = run_path(str(EXP/'surface_chorus.py'))['mat_vectors']
S = 1000000
OFF = {'119a':('119b',1870161),'078a':('078c',2466838),
       '090a':('090b',1449715),'091a':('091b',2000202)}
MARCH = '2015-03-02'


def read(f):
    with f.open(encoding='utf-8-sig',newline='') as h:
        return list(csv.DictReader(h))


def records(root):
    d = {v['tag'][-4:]:v['date'] for v in read(META/'deployments.csv')}
    credit = {int(v['row']):v['dual_credit'] for v in read(META/'retag_context.csv')}
    sections = [(Decimal(v['TsTo']),v['REC'][6:9])
                for v in read(root/'sperm-whale-dialogues.csv') if v['REC'][:6]=='sw061b']
    rows = {}
    for i,r in enumerate(read(root/'retagged.csv'),2):
        tag = r['Tag'][-4:]
        rec,t = r['REC'],Decimal(r['TsTo'])
        if rec=='sw061b00':
            extra, = set(n for a,n in sections if abs(a-t)<=Decimal('0.0001'))
            rec+='/'+extra
        gaps = [Decimal(r[f'ICI{k}'] or 0) for k in range(1,int(r['nClicks']))] \
            if 3<=int(r['nClicks'])<=41 else []
        rows[i] = dict(t=round(t*S),day=d[tag],tag=tag,rec=rec,gaps=gaps,
                       a=r['Whale']=='1',local=r['Focal']=='0.0',role=r['Whale'],
                       ok=(r['Whale'],r['Focal'],credit[i])==('1','1.0','0'))
    return rows


@lru_cache(4)
def mat(root,tag):
    f, = root.glob('sw??_'+tag+'prh*.mat')
    v = MAT(f.read_bytes(),(b'A',b'M',b'pitch',b'p',b'fs'))
    x = np.column_stack([np.array(v[k],dtype=float).reshape(-1,3,order='F')
                         for k in ['A','M']]+[v['pitch'],v['p']])
    return float(v['fs'][0]),x


def fit(hz,y):
    # Solve all four coefficients together. The main pass removes
    # the trend from both waves in advance and uses orthogonal bases.
    t = np.arange(len(y))/hz-10
    base = np.column_stack([t,t**0])
    def ss(x):
        return np.linalg.lstsq(x,y,rcond=None)[1].reshape(2,3).sum(1)
    null = ss(base)
    freqs = np.arange(125,351,5)
    errors = []
    for f in freqs:
        z = np.exp(2j*np.pi*f*t/1000)
        errors.append(ss(np.column_stack([base,z.real,z.imag])))
    j,k = np.argmin(errors,axis=0)
    fa,fm = freqs[[j,k]]
    ok = (null[0]>=.02**2*len(t) and errors[j][0]<=.7*null[0] and
          errors[k][1]<=.8*null[1] and abs(fa-fm)<=30)
    return fa,fm,ok


def clip(tag,t,wear):
    a,b = wear[tag]
    return a+20*S<=t<b and not (tag=='091a' and 6432*S<=t<6452*S or
                                 tag=='078c' and t>=16316*S)


def prefix(root,tag,t):
    hz,x = mat(root,tag)
    stop = ceil(t*hz/S)
    # Discard the entire future before computing any feature.
    assert (stop-1)*S<t*hz<=stop*S
    pre = x[:stop][-int(20*hz):].copy()
    if len(pre)!=20*hz or not np.isfinite(pre).all():
        return None
    return hz,pre


def steady(ts):
    return len(ts)==3 and min(np.diff(ts))>=1250000 and max(np.diff(ts))<=10*S


def check_single(root,rows,wear,ledger):
    by_row = {v['i']:v for v in ledger}
    blocks = defaultdict(list)
    for i,z in rows.items():
        if z['a']:
            blocks[z['tag'],z['rec']].append((z['t'],i))
    daily = defaultdict(list)
    for (tag,rec),seq in sorted(blocks.items()):
        seq.sort()
        for k in range(2,len(seq)):
            t,i = seq[k]
            hist = seq[k-2:k+1]
            if not (steady([u for u,j in hist]) and all(rows[j]['ok'] for u,j in hist)
                    and clip(tag,t,wear)):
                continue
            data = prefix(root,tag,t)
            if data is None:
                continue
            hz,x = data
            v = by_row.pop(i)
            fa,fm,ok = fit(hz,x[:,:6])
            assert (fa,fm,ok)==(v['m']['a']['mhz'],v['m']['m']['mhz'],v['m']['m_ok']),i
            p = mean(np.diff([u for u,j in hist]))/S
            assert p==v['p']
            y = None
            if k+1<len(seq):
                future,line = seq[k+1]
                if rows[line]['ok'] and t<future<=t+15*S:
                    y = (future-t)/S
            assert y==v['y']
            if ok and y is not None:
                daily[rows[i]['day']].append([abs(y-p),abs(y-(p+1000/fa)/2)])
    assert not by_row
    for march,n,ref in [(False,95,[1.30836,1.42368]),(True,37,[.81268,.92354])]:
        v = [q for d,q in daily.items() if (d==MARCH)==march]
        assert sum(map(len,v))==n
        err = np.mean([np.mean(q,axis=0) for q in v],axis=0)
        np.testing.assert_allclose(err,ref,rtol=0,atol=.000005)
        print('Prefix replay',n,len(v),err)


def inspect_pair(root,rows,led):
    found = {q['i']:q for q in led}
    for left,(right,dt) in OFF.items():
        def valid(i):
            z = rows[i]
            return z['a'] and not (z['tag']=='078c' and z['t']>=16316*S or
                                  z['tag']=='091a' and z['t']<6432*S)
        def events(tag,shift):
            return sorted((z['t']+shift,i) for i,z in rows.items() if z['tag']==tag and valid(i))
        a,b = events(left,0),events(right,1000*dt)
        issued = set()
        for t,i in a:
            key = rows[i]['rec']
            recent = [(s,j) for s,j in b if s<=t+S]
            if not recent or recent[-1][0]<t-5*S:
                continue
            last = recent[-1][1]
            other = rows[last]['rec']
            ha = [(s,j) for s,j in a if s<=t+S and rows[j]['rec']==key][-3:]
            hb = [(s,j) for s,j in recent if rows[j]['rec']==other][-3:]
            if ha[-1][1]!=i or not all(rows[j]['ok'] for s,j in ha+hb):
                continue
            if not all(steady([s for s,j in seq]) for seq in [ha,hb]):
                continue
            u,v = [seq[-1][0]+mean([int(x) for x in np.diff([s for s,j in seq])])
                   for seq in [ha,hb]]
            if u<t+2*S or v<=t+S or (key,last) in issued:
                continue
            issued.add((key,last))
            na = [(s,j) for s,j in a if t+S<s<=t+15*S and rows[j]['rec']==key]
            nb = [(s,j) for s,j in b if t+S<s<=t+15*S and rows[j]['rec']==other]
            if not na or not nb or not (rows[na[0][1]]['ok'] and rows[nb[0][1]]['ok']):
                continue
            ea,eb = na[0][0]-u,nb[0][0]-v
            if not ea*eb:
                continue
            r = found.pop(i)
            assert [r['na'],r['nb']]==[na[0][1],nb[0][1]]
            assert (ea<0,eb<0,ea*eb>0)==(r['earlyA'],r['earlyB'],r['same'])
            for k,tag,end in [('x',left,t),('y',right,t-1000*dt)]:
                hz,q = prefix(root,tag,end)
                assert hz==10
                speed = (np.median(q[-10:,-1])-np.median(q[-110:-100,-1]))/10
                assert abs(r[k]['speed']-speed)<1e-6
                assert fit(hz,q[:,:6])[0]==r[k]['a']['mhz']
    assert not found and len(led)==11 and all(not r['speed'] for r in led)
    assert sum(r['cycles'] for r in led)==8 and not any(r['cycles'] and r['different'] for r in led)


def rotations(v):
    seqs = defaultdict(list)
    for z in v:
        seqs[z['tag'],tuple(z['key'])].append(z)
    totals = np.zeros(3)
    for s in seqs.values():
        if len(s)>1:
            a,b = [[r[k] for r in s] for k in ['earlyA','earlyB']]
            counts = [np.sum(np.equal(a,np.roll(b,j))) for j in range(len(s))]
            totals += [len(s),counts[0],mean(map(int,counts))]
    return totals


def audit(rows,wear,view):
    def usable(z):
        a,b = wear[z['tag']]
        return z['ok'] and a<=z['t']<b and not (z['tag']=='078c' and z['t']>=16316*S or
                                              z['tag']=='091a' and z['t']<6432*S)

    @lru_cache(None)
    def twin(i,other,offset,ms):
        z = rows[i]
        g = z['gaps']
        if not g or min(g)<=0:
            return None
        found = [j for j,v in rows.items() if v['tag']==other and v['local']
                 and abs(v['t']+offset-z['t'])<=500000 and len(v['gaps'])==len(g)
                 and min(v['gaps'])>0 and max(abs(x-y) for x,y in zip(g,v['gaps']))*1000<=ms]
        return found[0] if len(found)==1 else None

    def count(aa,bb,delay):
        # Maximum cardinality by dynamic programming on prefixes.
        prev = [0]*(len(bb)+1)
        for i in aa:
            curr = [0]
            for k,j in enumerate(bb):
                hit = abs(rows[i]['t']-rows[j]['t']-delay)<=250000
                curr.append(max(prev[k+1],curr[-1],prev[k]+hit))
            prev = curr
        return prev[-1]
    result = {}
    for strict in (False,True):
        counts = defaultdict(int)
        eligible = 0
        for tag,(other,d) in OFF.items():
            delay = d*1000
            aa = [r['i'] for r in view if r['tag']==tag and
                  (not strict or twin(r['i'],other,delay,2))]
            bb = sorted([j for j,z in rows.items() if z['tag']==other and usable(z)
                         and (not strict or twin(j,tag,-delay,2))],key=lambda j:rows[j]['t'])
            eligible+=len(aa)
            for s in range(-9,10):
                counts[s]+=count(aa,bb,delay+s*S)
        center = counts.pop(0)
        refs = list(counts.values())
        print('Recount, both checked' if strict else 'Recount, original',
              eligible,center,'shift min/mean/max',min(refs),mean(refs),max(refs))
        assert center==(4 if strict else 14)
    for r in view:
        if 'peer' not in r:
            continue
        i,j = r['i'],r['peer']
        a,b = rows[i],rows[j]
        assert a['ok'] and b['ok'] and b['tag']==OFF[a['tag']][0]
        offset = 1000*OFF[a['tag']][1]
        assert b['t']+offset-a['t']==r['lag']
        result[i]=[]
        for ms in (2,5,10):
            ia = twin(i,b['tag'],offset,ms)
            jb = twin(j,a['tag'],-offset,ms)
            local = None
            if ia and jb:
                local = [(rows[jb]['t']-a['t'])/1000,(b['t']-rows[ia]['t'])/1000]
            if ms==2:
                assert bool(local)==r['reciprocal']
            result[i].append(local)
        print(i,j,r['lag']/1000,'ms. On A and B at 2/5/10 ms',result[i])
    print('Both series found for 2/5/10 ms',*[sum(bool(x) for x in col)
          for col in zip(*result.values())])


def main(root,file):
    v = json.loads(file.read_text())
    rows = records(root)
    wear = {z['tag'][-4:]:(int(z['on_whale_s'])*S,int(z['off_whale_s'])*S)
            for z in read(LAB/'deployments.csv')}
    check_single(root,rows,wear,v['single'])
    inspect_pair(root,rows,v['direct'])
    for seq,ref in [(v['direct'],[10,5,13/3]),
                    ([z for z in v['context'] if z['day']!=MARCH],[61,33,27.4]),
                    ([z for z in v['context'] if z['day']==MARCH],[124,64,62+1/30]),
                    ([z for z in v['context'] if z['day']==MARCH and z['speed']],[56,25,28])]:
        np.testing.assert_allclose(rotations(seq),ref)
    assert {(q['i'],q['peer']) for q in v['starts0'] if 'peer' in q}=={
           (q['peer'],q['i']) for q in v['starts1'] if 'peer' in q}
    audit(rows,wear,v['starts0'])
    print('OK. Same data and researcher. No new encounter.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    main(*map(Path,sys.argv[1:]))
