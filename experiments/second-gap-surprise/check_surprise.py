"""Audit saved S19A cases without importing the primary implementation."""
import csv
from collections import defaultdict
from decimal import Decimal
from math import exp, log, log2, sqrt
from statistics import mean
import sys

DEV = '106a 114b 119a 061b 078a 085a 090a'.split()
EPS = Decimal('.002')


def stamp(v):
    return Decimal(v).quantize(Decimal('.000001'))


def source(path):
    records = defaultdict(list)
    identity = {}
    with open(path, encoding='utf-8-sig', newline='') as stream:
        for i, r in enumerate(csv.DictReader(stream), 2):
            if r['Whale']=='1':
                tag = r['REC'][2:6]
                if identity.setdefault(tag,r['IDN']) != r['IDN']:
                    raise ValueError(f'Inconsistent wearer on {tag}')
            t = [stamp(r['TsTo'])]
            for k in range(1, int(r['nClicks'])):
                interval = stamp(r.get('ICI'+str(k)) or '0')
                if interval <= 0:
                    break
                t.append(t[-1]+interval)
            records[r['REC']].append((i, int(r['Whale']), t, len(t)==int(r['nClicks'])))
    return records, identity


def intervals(t):
    return (t[1]-t[0], t[2]-t[1])


def bins(t):
    return tuple(sum(v*1000 >= k for k in [50,80,110,150,200,270,370])
                 for v in intervals(t))


def valid(i, t, rows):
    if len(t) < 3 or not all(15 <= v*1000 <= 600 for v in intervals(t)):
        return False
    for j, _, marks, _ in rows:
        if j == i:
            continue
        if any(abs(u-v)<=EPS for u in marks if u<=t[2] for v in t[:3]):
            return False
        if (len(marks)>=3 and marks[2]<=t[2] and 0<t[0]-marks[0]<=1 and
                max(abs(a-b) for a,b in zip(intervals(t), intervals(marks)))<=EPS):
            return False
    return True


def features(row, rows):
    ai = int(row['A'])
    role = int(row['role'])
    t, = [t for i,r,t,_ in rows if i==ai and r==role and r>1]
    assert valid(ai, t, rows)
    b = sorted((u[0],i,u,ok) for i,r,u,ok in rows if r==1)
    prior = [p for p in b if p[0]<t[0]][-2:]
    target = next(p for p in b if p[0]>t[2])
    assert [p[1] for p in prior] == [int(row[k]) for k in ('B_before','B_last') if row[k]]
    assert prior[-1][0]>=t[0]-10 and not any(t[0]<=v<=t[2] for p in b for v in p[2])
    latency = float(target[0]-t[2])
    assert target[1]==int(row['B_next']) and .1<latency<=5 and latency==float(row['lead_s'])
    previous = [u for j,r,u,_ in rows if r==role and
                len(u)>=3 and u[2]<t[0] and valid(j,u,rows)]
    x,y = bins(t)
    h = [bins(u) for u in previous]
    assert h
    support = sum(i==x for i,j in h)
    p = (1+2*sum(j==y for i,j in h))/(8+2*len(h))
    q = (4*p+h.count((x,y)))/(4+support)
    assert abs(log2(q)+float(row['bits']))<1e-10
    assert abs(log2(p)+float(row['marginal_bits']))<1e-10
    u,v = map(float, intervals(t))
    roles = [r for _,r,c,_ in rows if t[0]-10<=c[0]<t[0]]
    raw = [log(float(t[2]-prior[-1][0])),
           log(float(prior[-1][0]-prior[0][0])) if len(prior)==2 else 0,
           int(len(prior)<2), roles.count(1), log(u), log(v), abs(log(v/u)),
           u+v, len(roles)-roles.count(1), log(1+len(h))]
    row['quiet'] = all(ok and c[-1]<t[0] for _,_,c,ok in prior)
    row['x'] = raw+[-log2(p), log(1+support), -log2(q)]
    row['y'] = log(latency)


def fit(train, indices, *, transform=lambda y: min(5., max(.1, exp(y)))):
    # Coordinate descent on centered, unscaled columns. Equivalent penalty
    # for each column is 10 * population variance on the training rows.
    means = [mean(c['x'][i] for c in train) for i in indices]
    z = [[c['x'][i]-m for c in train] for i,m in zip(indices,means)]
    offsets = mean(c['y'] for c in train)
    residual = [c['y']-offsets for c in train]
    denom = [sum(v*v for v in col) for col in z]
    w = [0.]*len(z)
    for _ in range(1500):
        max_step = 0.
        for j,col in enumerate(z):
            if denom[j]==0:
                continue
            update = (sum(x*y for x,y in zip(col,residual))/denom[j]+w[j])/(1+10/len(train))
            change = update-w[j]
            residual = [r-change*x for r,x in zip(residual,col)]
            w[j] = update
            max_step = max(max_step,abs(change))
        if max_step<1e-11:
            break
    else:
        raise ArithmeticError('No convergence')
    def forecast(case):
        y = offsets+sum(a*(case['x'][i]-m) for a,i,m in zip(w,indices,means))
        return transform(y)
    return forecast, w[-1]


def main(file, cases):
    data, wearers = source(file)
    with open(cases, newline='') as stream:
        rows = list(csv.DictReader(stream))
    assert len({c['B_next'] for c in rows})==len(rows)
    for c in rows:
        features(c, data[c['rec']])
    training = [c for c in rows if c['tag'] in DEV]
    identity = {c['tag']:wearers[c['tag']] for c in rows}
    delta = 0.
    models = {'raw_s':list(range(10)), 'marginal_s':list(range(12)),
              'full_s':list(range(13)), 'only':list(range(10))+[12]}
    for tag in sorted(identity):
        train = [c for c in training if identity[c['tag']] != identity[tag]]
        for key,idx in models.items():
            predict,_ = fit(train,idx)
            for c in rows:
                if c['tag']==tag:
                    pred = predict(c)
                    if key!='only':
                        delta=max(delta, abs(float(c[key])-pred))
                    c[key] = (log(pred)-c['y'])**2
    assert delta<1e-7
    print(len(rows), 'verified, max seconds discrepancy',delta)
    print('raw + conditional only slope', fit(training,models['only'])[1])
    print('raw marginal full raw+conditional')
    for dev in [True,False]:
        sample = [c for c in rows if (c['tag'] in DEV)==dev]
        for mode in ['equal date','complete prior','pooled']:
            block = [c for c in sample if mode!='complete prior' or c['quiet']]
            dates = {c['tag'] for c in block}
            def score(k):
                if mode=='pooled':
                    return mean(c[k] for c in block)
                return mean(mean(c[k] for c in block if c['tag']==t) for t in dates)
            print(mode, len(block), len(dates), *(round(score(k),7) for k in models))


if __name__ == '__main__':
    main(*sys.argv[1:])
