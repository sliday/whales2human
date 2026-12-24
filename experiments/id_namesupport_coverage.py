"""Rejoin the complete tag peak grid to isolated marks without matching scores."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import sys

here = Path(__file__).parent.resolve()


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(key,rows):
    with (here/f'id-namesupport-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def category(values):
    if any(v in ['-','?','x'] for v in values):
        return 'incomplete'
    k = tuple(sorted(Counter(values).values(),reverse=True))
    return {(4,):'4+0',(3,1):'3+1',(2,2):'2+2'}.get(k,'other')


def support(ap,prior):
    refs = read(ap,'5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69')
    meta = {r['clip']:r for r in read(here/'id-pooledlag-features.csv',
        '3948bbc6301399eaf31054cfd7277c903ef10c659bd0030dc7207a2a254b24e8')}
    data = read(prior/'id-namedaypool-peaks.csv','3e1b14af030838a13058e92a39cfff4b5d5f66213be26a1fa893cacc1b283180')
    labels = {(r['component'],r['second']):r for r in read(prior/'id-namedaypool-decisions.csv',
        '424410ed8fee2ba640a0384250b086fc18d9515545bba0ab54bdebe67861942b')}
    freq = Counter(r['window'] for r in refs)
    pool = defaultdict(list)
    for r in refs:
        pool[r['component']].append((int(r['local'])+int(r['offset']),r['clip'],r['window'],int(r['offset'])))
    for r in data:
        c,s = r['component'],r['second']
        rows = pool[c]
        origin = min(x[3] for x in rows)
        assert origin==int(r['origin'])
        a = origin+44100*int(s)
        peaks = list(map(int,r['picks'].split()))[:4]
        assert len(peaks)==4 and min(abs(p-q) for p in peaks for q in peaks if p!=q)>441
        names,clips = [],[]
        for p in peaks:
            near = sorted((abs(t-a-p),t,i,w) for t,i,w,_ in rows if a<=t<a+44100 and abs(t-a-p)<=88)
            code = '-'
            if near:
                dist,t,i,w = near[0]
                if len(near)>1 and near[1][0]==dist:
                    code = '?'
                elif freq[w]>1 or sum(abs(t-u)<=441 for u,*_ in rows)>1:
                    code = 'x'
                else:
                    code = i
            clips.append(code)
            names.append(meta[code]['label'] if code in meta else code)
        source = labels[c,s]
        assert source['assignment'].split()[:4]==names
        assert {meta[i]['day'] for t,i,w,o in rows}=={source['day']}
        yield dict(component=c,second=s,day=source['day'],peaks=' '.join(map(str,peaks)),
                   names=' '.join(names),clips=' '.join(clips),category=category(names),
                   clip_category=category(clips),clipped=r['clipped'])


if __name__=='__main__':
    rows = list(support(*map(Path,sys.argv[1:])))
    assert len(rows)==257
    write('support',rows)
    cats = ('4+0','3+1','2+2','other','incomplete')
    days = sorted({r['day'] for r in rows})
    print('day n',*cats,'mismatches')
    for day in ['all',*days]:
        sub = [r for r in rows if day=='all' or r['day']==day]
        print(day,len(sub),*(sum(r['category']==k for r in sub) for k in cats),
              sum(r['category']!=r['clip_category'] for r in sub))
    for k in cats:
        sub = [r for r in rows if r['category']==k]
        print(k,'components',len({r['component'] for r in sub}),'days',len({r['day'] for r in sub}))
    for k in (2,3):
        print('common',k,[d for d in days if set((cats[0],cats[2]) if k==2 else cats[:3])
                          <= {r['category'] for r in rows if r['day']==d}])
