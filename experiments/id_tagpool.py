"""Score frozen peak extensions on all eligible tag seconds."""
from pathlib import Path
from collections import Counter,defaultdict
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_tagpool_freeze import read,write,tag,here,frozen


def score(tagfile,rolefile):
    budget = read(frozen,'befa1932caf0521b14681aa00c0c7506c4ff41fb16abfc890f1c513dbee5d9b5')
    audio = {(r['second'],r['channel']):r for r in tag(tagfile)}
    roles = {(r['second'],r['channel']):r for r in read(rolefile,
        '677f25c023bb83ae90bfeda2878cf82fc8650aa94e677f0ca1e021ef4c14a200') if r['method']=='gap'}
    for r in budget:
        key = r['second'],r['channel']
        data = audio[key]
        t = np.fromstring(data['targets'],dtype=int,sep=' ')
        p = np.fromstring(data['picks'],dtype=int,sep=' ')
        k = int(r['k'])
        d = abs(t[:,None]-p)
        nearest = (d==d.min(axis=0))&(d<=240)
        credits = nearest/np.maximum(1,nearest.sum(axis=0))
        assert np.all(credits.sum(axis=1)<=1) and k==int(data['gap'])
        base = credits[:,:k].sum(axis=1)
        flags = np.full(len(t),-1)
        if key in roles:
            assert roles[key]['targets']==data['targets']
            flags = np.fromstring(roles[key]['roles'],dtype=int,sep=' ')
            np.testing.assert_array_equal(base,np.fromstring(roles[key]['credits'],sep=' '))
        for method in ('uniform','absolute','relative'):
            slots = int(r[method])
            gain = credits[:,k:k+slots].sum(axis=1)
            row = dict(channel=key[1],omit=r['omit'],method=method,second=key[0],
                       clip=data['clip'],cluster=data['cluster'],n=1,slots=slots,base=base.sum(),
                       added=gain.sum(),unmatched=slots-gain.sum(),mixed=int(key in roles),
                       mixed_slots=slots*int(key in roles))
            for role in (0,1):
                mask = flags==role
                row[f'n{role}'] = mask.sum()
                row[f'base{role}'] = base[mask].sum()
                row[f'gain{role}'] = gain[mask].sum()
            row['possible'] = int(min(row['n0'],row['n1'])>=2)
            row['joint_base'] = int(min(row['base0'],row['base1'])>=2)
            row['joint'] = int(min(row['base0']+row['gain0'],row['base1']+row['gain1'])>=2)
            yield row


def summary(rows):
    groups = defaultdict(list)
    for r in rows:
        key = r['channel'],r['omit'],r['method']
        groups[key+('all',)].append(r)
        if r['omit']=='none':
            groups[key+(r['cluster'],)].append(r)
    for (c,o,m,g),sub in groups.items():
        clips = Counter()
        for r in sub:
            if r['slots']:
                clips[r['clip']]+=r['slots']
        totals = {k:sum(r[k] for r in sub) for k in list(rows[0])[6:]}
        if g=='all':
            assert totals['slots']==len(sub)
        yield dict(channel=c,omit=o,method=m,cluster=g,**totals,
                   seconds_used=sum(r['slots']>0 for r in sub),
                   multi=sum(r['slots']>1 for r in sub),max_second=max(r['slots'] for r in sub),
                   clips_used=len(clips),max_clip=max(clips.values(),default=0))


if __name__=='__main__':
    rows = list(score(*map(Path,sys.argv[1:])))
    table = list(summary(rows))
    write(here/'id-tagpool-decisions.csv',rows)
    write(here/'id-tagpool-summary.csv',table)
