"""Additional analyses after observing the main outcomes, conditional on fixed anchors."""
from collections import Counter,defaultdict
from decimal import Decimal as D
from pathlib import Path
import sys
import json
from quiet_offsets import windows
from two_listeners import inventory, load, offset, ALIGN, workbook
from visibility import project, DAYS
from noise_agreement import data


def comparison(root,noise):
    table=root/'retagged.csv'
    marks=load(table)
    byline={m.line:m for m in marks}
    tags=defaultdict(list)
    for m in marks:
        tags[m.tag[2:]].append(m)
    _,urn=workbook(noise/'Results.xlsx',marks)
    linked,_,_=inventory(marks,False)
    clips=defaultdict(list)
    for x,y in linked:
        clips[x.rec,y.rec].append((x,y))
    def aligned(x,y):
        lag=offset(x,y,clips[x.rec,y.rec])
        return lag is not None and abs(x.onset-y.onset-lag)<=ALIGN
    pre={(x.line,y.line) for x,y in linked if aligned(x,y)}
    post={(x.line,y.line) for x,y in windows(table)}
    assert len(pre)==92 and len(post)==51
    output={}
    for direction in ('forward','reverse'):
        f=Counter()
        for pair in DAYS:
            a,b=pair if direction=='forward' else pair[::-1]
            rows,_=project(tags[a],tags[b],root/'S06',urn)
            for e in rows:
                if e['role']!='ext':
                    continue
                q=byline[e['line']]
                nearby=[m for m in tags[b] if m.rec==e['group'][2] and abs(m.onset-e['bt'])<=ALIGN]
                f['selected']+=1
                f['any']+=bool(nearby)
                f['prefix']+=any(len(m.gaps)>=3 and max(abs(i-j) for i,j in
                    zip(m.gaps[:3],q.gaps[:3]))<=D('.002') for m in nearby)
                equal=[m for m in nearby if len(m.gaps)==len(q.gaps)]
                f['same_length']+=bool(equal)
                for ms in (1,2,5,10):
                    match=[m for m in equal if all(abs(i-j)<=D(ms)/1000 for i,j in zip(m.gaps,q.gaps))]
                    f[str(ms)+'ms']+=bool(match)
                    if ms==2:
                        assert bool(match)==e['full']
                        check={(q.line,m.line) if direction=='forward' else (m.line,q.line) for m in match}
                        f['aligned_parent']+=bool(check&pre)
                        f['thinned_parent']+=bool(check&post)
                        f['external']+=any(m.external for m in match)
        output[direction]=dict(f)
    events,_=data(noise,root/'S06')
    for s in ('0','1'):
        counts=Counter()
        for e in events:
            if e['noise']==s and e['automated']:
                hand=e['category']
                auto=hand if not e['err'] else ('a' if hand=='i' else 'i')
                counts[hand+'->'+auto]+=1
        output['urn_'+s]=dict(counts)
    return output


if __name__=='__main__':
    print(json.dumps(comparison(Path(sys.argv[1]),Path(sys.argv[2])),indent=2))
