"""Blind first stage. Row numbers are opaque keys, never tie-breakers."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
AUDIT = HERE / 's07-join-audit'
for file, digest in [('common.py', '016eb68df012dbc0cf32c306db93cefe301ee446019d4c6d47e1b59a10e4c7b6'),
                     ('score.py', '4e69e03e3cc683e9684201ab4fdd39848e694c7a9a19ac9792b86a073181d6d2')]:
    if sha256((AUDIT / file).read_bytes()).hexdigest() != digest:
        raise ValueError(file)
sys.path.insert(0, str(AUDIT))
from common import clip_detections, pattern, read_pcm
from score import anchored, SCALES, WIN, STEP, TOL


def write(name, rows):
    with (HERE / ('id-fourjoin-' + name + '.csv')).open('w') as f:
        out = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def inputs(root):
    table = root / 'S01/DominicaCodas.csv'
    paths = {i:root / f'S07/{i}.wav' for i in range(1,363)}
    if sha256(table.read_bytes()).hexdigest() != '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45':
        raise ValueError(table)
    if sha256(b''.join(sha256(p.read_bytes()).digest() for p in paths.values())).hexdigest() != '3c02bccd108d3d51cd061994f83c9c3ee04246d69d28efe95138da51a94d88f3':
        raise ValueError(root)
    rows = {}
    with table.open(encoding='utf-8-sig') as f:
        for i,r in enumerate(csv.DictReader(f),2):
            n = int(r['nClicks'])
            if 2 <= n <= 10:
                ici = [float(r[f'ICI{k}'] or 0) for k in range(1,n)]
                if min(ici) > 0:
                    rows[i] = (float(r['Duration']), pattern(ici))
    return paths, rows


def components(paths):
    pcm = {i:read_pcm(str(p))[0][:,0].astype(np.int64) for i,p in paths.items()}
    blocks = defaultdict(list)
    w = 1102
    for i,x in pcm.items():
        for j in range(0,len(x)-w+1,w):
            b = x[j:j+w]
            if np.ptp(b):
                blocks[b @ b].append((i,j))
    keys = np.array(sorted(blocks))
    labels = {i:i for i in pcm}
    for i,x in pcm.items():
        s = np.r_[0,np.cumsum(x*x)]
        e = s[w:]-s[:-w]
        for j in np.flatnonzero(np.r_[keys,-1][np.searchsorted(keys,e)] == e):
            for k,h in blocks[e[j]]:
                if labels[i] != labels[k] and np.array_equal(x[j:j+w],pcm[k][h:h+w]):
                    a,b = sorted((labels[i],labels[k]))
                    labels = {u:a if v==b else v for u,v in labels.items()}
    return labels


def distinct(t,p):
    offs = np.arange(.5-WIN,.5+WIN+STEP/2,STEP)
    for scale in SCALES:
        for start in offs:
            hits = np.where(np.abs((p*scale+start)[:,None]-t)<=TOL)
            if len(set(hits[0])) == len(set(hits[1])) == 4:
                return True
    return False


def choose(hits, rows):
    valid = [j for j,v in hits.items() if len(rows[j][1]) == 4 and v == 4
             and max((h for k,h in hits.items() if k != j),default=0)<=2]
    return valid[0] if len(valid)==1 else 0


def run(root):
    paths,rows = inputs(root)
    groups = components(paths)
    four = {i:p for i,(_,p) in rows.items() if len(p)==4}
    print('valid rows, four, components', len(rows),len(four),len(set(groups.values())))
    indices = np.array(list(four))
    preds = np.stack(list(four.values()))
    results, candidates = [],[]
    for i,path in paths.items():
        fs,dur,ts,_,_ = clip_detections(str(path))
        t = np.sort(ts[0])
        assert fs==44100 and len(ts)==1 and np.all(np.diff(t)>2*TOL)
        hits,rev = {},{}
        for j,(d,p) in rows.items():
            if abs(d+1-dur)*fs > 1.00001:
                continue
            hits[j] = rev[j] = anchored([t],p)
            near = ''
            if len(p)==4:
                alt = p[-1]-p[::-1]
                near = int(np.max(np.abs(alt-p))<=.004)
                rev[j] = anchored([t],alt)
                if hits[j]==4 and not distinct(t,p):
                    hits[j]=3
                if rev[j]==4 and not distinct(t,alt):
                    rev[j]=3
            candidates.append(dict(clip=i,line=j,n=len(p),hits=hits[j],reverse=rev[j],near=near))
        # Necessary loose screen at each of four positions before the exact joint fit.
        possible = np.zeros(len(indices),bool)
        for scale in SCALES:
            q = preds*scale+.5
            z = np.searchsorted(t,q)
            near = np.minimum(np.abs(np.r_[t,np.inf][z]-q),np.abs(np.r_[t,-np.inf][z-1]-q))
            possible |= (near<=.007001).all(axis=1)
        n = len(four)-sum(j in four for j in hits)
        m = sum(distinct(t,four[j]) for j in indices[possible] if j not in hits)
        results.append(dict(clip=i,component=groups[i],eligible=len(hits),four=len(four)-n,
                            outside=n,full=m,proposal=choose(hits,rows),placebo=choose(rev,rows)))
    for key in ('proposal','placebo'):
        counts = Counter(r[key] for r in results if 4*r['full']<=r['outside'] and r[key])
        for r in results:
            r[key+'_final']=r[key] if counts[r[key]]==1 and 4*r['full']<=r['outside'] else 0
        print(key, 'raw screened unique',sum(bool(r[key]) for r in results),sum(counts.values()),
              sum(x==1 for x in counts.values()))
    print('outside hits/total',sum(r['full'] for r in results),sum(r['outside'] for r in results))
    write('candidates',candidates)
    write('blind',results)


if __name__ == '__main__':
    run(Path(sys.argv[1]))
