"""Chronological prediction with a fixed enrollment anchor and day-end feedback."""
import csv
from hashlib import sha256
from pathlib import Path
import numpy as np

here = Path(__file__).resolve().parent
first = '2005-01-23'
names = ('5560','5561','5703','5727')
rows = []
for stem,digest in [
    ('features','3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8'),
    ('absent','20a76be7b42c95bc7fc8cb2b72a889f48ed39b9dfca383833669ca99114e8741')]:
    path = here/f'id-pooledlag-{stem}.csv'
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        rows.extend(csv.DictReader(f))
with (here/'id-adaptday-quality.csv').open() as f:
    gaps = {r['clip']:int(r['gap']) for r in csv.DictReader(f)}
assert len(gaps)==231
date = np.array([r.get('day','2007-02-15') for r in rows])
truth = np.array([r['label'] for r in rows])
clean = np.array([r.get('clean','1')=='1' for r in rows])
stable = np.array([gaps[r['clip']]<=4.41 if 'day' in r else False for r in rows])


def profile(prefix, start):
    x = np.array([[float(r[prefix+str(j)]) for j in range(start,start+30)] for r in rows])
    x -= x.mean(axis=1,keepdims=True)
    norm = np.linalg.norm(x,axis=1,keepdims=True)
    u = x/np.where(norm==0,1,norm)
    return 1-np.clip(u@u.T,-1,1)


lag = np.array([float(r['x39']) for r in rows])
cost = np.log1p(abs(lag[:,None]-lag))+profile('x',9)+profile('c',0)


def replay(ids, roster, mode, labels):
    # Vector entries for future queries are independent evaluations of the
    # same cost function. Only past decisions can change its references.
    scores, radii = {}, {}
    for k in roster:
        ref = sorted(i for i in ids if date[i]==first and labels[i]==k)
        scores[k] = np.median(cost[:,ref],axis=1)
        leave = [np.median(cost[i,[j for j in ref if j!=i]]) for i in ref]
        radii[k] = np.quantile(leave,.90,method='inverted_cdf')
    results = {}
    for d in sorted(set(date[ids])-{first}):
        updates = {k:[] for k in roster}
        for i in ids:
            if date[i]!=d:
                continue
            (a,k),(b,_) = sorted((scores[n][i],n) for n in roster)[:2]
            forced = k if a<b else ''
            issued = k if a<=radii[k] and b-a>=.25 else ''
            add = issued if mode in ('confidence','both') else forced
            if mode=='oracle':
                add = labels[i] if labels[i] in roster else ''
            if mode in ('stable','both','oracle') and not stable[i]:
                add = ''
            if mode=='fixed' or d.startswith('2007'):
                add = ''
            if add:
                updates[add].append(i)
            results[i] = forced,issued,add
        for k,selected in updates.items():
            if selected:
                scores[k] = .75*scores[k]+.25*cost[:,sorted(selected)].mean(axis=1)
    return results


def run(ids,mode):
    full = replay(ids,names,mode,truth)
    masks = {}
    for omit in names:
        roster = tuple(n for n in names if n!=omit)
        decisions = replay(ids,roster,mode,truth)
        masks.update({i:r[1] for i,r in decisions.items() if truth[i]==omit})
    if mode!='oracle':
        hidden = np.where(date==first,truth,'?')
        for d in sorted(set(date[ids])-{first}):
            prefix = [i for i in reversed(ids) if date[i]<=d]
            assert replay(prefix,names,mode,hidden)=={i:r for i,r in full.items() if date[i]<=d}
    return [(i,*r,masks.get(i,'')) for i,r in full.items()]


def summary(data):
    known = [r for r in data if truth[r[0]] in names]
    absent = [r for r in data if truth[r[0]] not in names]
    return [len(known),sum(k==truth[i] for i,k,*_ in known),
            sum(c==truth[i] for i,_,c,_,_ in known),
            sum(bool(c) and c!=truth[i] for i,_,c,_,_ in known),
            sum(bool(m) for *_,m in known),
            len(absent),sum(bool(c) for _,_,c,_,_ in absent),
            sum(bool(a) for _,_,_,a,_ in data),
            sum(bool(a) and a!=truth[i] for i,_,_,a,_ in data),
            sum(bool(a) for _,_,_,a,_ in absent)]


if __name__=='__main__':
    print('panel rule group known forcedHit issuedHit issuedWrong masked absent false adds badAdds outsiderAdds')
    with (here/'id-adaptday-decisions.csv').open('w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('panel rule date clip channel label stable forced issued update masked'.split())
        for panel in ('all','clean'):
            ids = [i for i in range(len(rows)) if panel=='all' or clean[i]]
            for mode in ('fixed','both','confidence','stable','all','oracle'):
                if panel=='clean' and mode not in ('fixed','both'):
                    continue
                data = run(ids,mode)
                for i,*r in data:
                    out.writerow([panel,mode,date[i],rows[i]['clip'],rows[i].get('channel',0),
                                  truth[i],int(stable[i]) if i<231 else '',*r])
                early = [r for r in data if r[0]<231]
                groups = {'total':early}
                for ch in ('1','2'):
                    groups['ch'+ch] = [r for r in data if rows[r[0]].get('channel')==ch]
                daily = {}
                for d in sorted(set(date[r[0]] for r in early)):
                    groups[d] = [r for r in early if date[r[0]]==d]
                    n,h = summary(groups[d])[:2]
                    if d>='2005-02-01' and n:
                        daily[d] = h/n
                for n in (*names,'5130'):
                    groups[n] = [r for r in early if truth[r[0]]==n]
                for k,subset in groups.items():
                    print(panel,mode,k,*summary(subset))
                if mode=='fixed':
                    base = daily
                gain = np.array([daily[d]-base[d] for d in daily])
                print(panel,mode,'mean/gain/omit',round(np.mean(list(daily.values())),6),
                      round(gain.mean(),6),*np.round((gain.sum()-gain)/(len(gain)-1),6))
