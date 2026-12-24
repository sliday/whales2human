"""Post hoc. Explain why the April event is dropped with a wider gap tolerance."""
import sys
import json
from pathlib import Path
from unittest.mock import patch
from decimal import Decimal
import two_listeners as tp
from quiet_offsets import windows


def inspect(path):
    marks=[x for x in tp.load(path) if x.day=='2015-04-01' and 4<=len(x.gaps)<=39 and min(x.gaps)>0]
    byline={x.line:x for x in marks}
    a,b=byline[2637],byline[2728]
    results={}
    for ms in (1,2,5,10):
        with patch.object(tp,'GAP',Decimal(ms)/1000):
            pairs,_,_=tp.inventory(marks,False)
            pool=[(x,y) for x,y in pairs if x.rec==a.rec and y.rec==b.rec]
            witnesses=[(x.line,y.line) for x,y in pool if x.end<a.onset and y.end<b.onset
                       and 0<a.onset-x.onset<=120 and 0<b.onset-y.onset<=120]
            other_distances=[float(abs(m.onset-ref.onset)) for z,ref in [(a,b),(b,a)]
                             for m in marks if m.external and m.tag==ref.tag and m!=ref
                             and tp.same(z.gaps,m.gaps)]
            results[ms]=dict(max_gap_difference_ms=float(1000*max(abs(x-y) for x,y in zip(a.gaps,b.gaps))),
                  minimum_extra_separation_s=min(other_distances,default=None),selected=any(x==a and y==b for x,y in windows(path)),
                  qualified=(a,b) in pairs,neighbors=witnesses,
                  competitors={str(z.line):[m.line for m in marks if
                     m.external and m.tag!=z.tag and tp.same(z.gaps,m.gaps)] for z in (a,b)},
                  focal_alternatives=[m.line for m in marks if m.wearer and
                                      any(tp.same(z.gaps,m.gaps) for z in (a,b))])
    return results


if __name__=='__main__':
    print(json.dumps(inspect(Path(sys.argv[1])),indent=2))
