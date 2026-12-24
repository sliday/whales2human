"""Post hoc reselection, including ambiguity, order, the focal veto and all controls."""
from collections import defaultdict
from decimal import Decimal
import contextlib
import io
import json
from pathlib import Path
import sys
from unittest.mock import patch
import quiet_offsets as alternate
import two_listeners as pairing
import matched_settling as motion


def recalibrate(root,tol,original):
    table=root/'retagged.csv'
    with patch.object(pairing,'GAP',Decimal(tol)/1000):
        pairs,_,_=pairing.inventory(pairing.load(table),False)
        groups=defaultdict(list)
        for x,y in pairs:
            groups[x.rec,y.rec].append((x,y))
        aligned=0
        for x,y in pairs:
            delay=pairing.offset(x,y,groups[x.rec,y.rec])
            if delay is not None and abs(x.onset-y.onset-delay)<=pairing.ALIGN:
                aligned+=1
        windows=list(alternate.windows(table))
    panel=[(x.day[:4]+x.tag[2:5],x.tag[2:],y.tag[2:],x.onset,y.onset,x.line,y.line) for x,y in windows]
    ids={(x.line,y.line) for x,y in windows}
    with patch.object(motion,'select',return_value=panel):
        eligible,missing=motion.collect(root)
    assert len(eligible)+len(missing)==len(ids)
    scores=motion.stats(eligible)
    robust=(scores['n']>=26 and len(scores['days'])==4 and scores['gain']>=.1
            and min(scores['omit'].values())>=.1 and sum(v['gain']>0 for v in scores['days'].values())>=3)
    return dict(raw=len(pairs),aligned=aligned,anchors=len(windows),intersection=len(ids&original),
                eligible_intersection=len({tuple(e['rows']) for e in eligible} & original),
                main=scores,robust=robust)


def main(root):
    with contextlib.redirect_stdout(io.StringIO()):
        original={(i,j) for *_,i,j in motion.select(root/'retagged.csv')}
    data={t:recalibrate(root,t,original) for t in (1,2,5,10)}
    d=data[2]
    assert (d['raw'],d['aligned'],d['anchors'],d['intersection'])==(111,92,51,51)
    assert d['main']['yes']==14 and d['main']['n']==41
    assert abs(d['main']['gain']-0.2763888888888889)<1e-10
    return data


if __name__=='__main__':
    print(json.dumps(main(Path(sys.argv[1])),indent=2))
