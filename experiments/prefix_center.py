"""Additional phone 2 sensitivity for the Hawaiian two-opening comparison."""
from hashlib import sha256
from pathlib import Path
from runpy import run_path
from types import SimpleNamespace
import sys
import numpy as np


def read_detector():
    name=Path(__file__).with_name('prefix_phones.py')
    pin='e106b737700fd3ae729658c8a1f630a43dffe7fbcaaf36a1b058686380659256'
    if (name.is_symlink() or name.stat().st_size>100_000 or
        sha256(name.read_bytes()).hexdigest()!=pin):
        raise ValueError('Check phone detector')
    return SimpleNamespace(**run_path(str(name)))


def shifted(p,audio,t,d,width,change):
    first,second,back=audio
    anchor=p.find6(back,t,d,width)
    assert anchor is not None
    h=p.FRAME
    _,long,short=p.projection(d)
    v,r,g=p.match(back[anchor-h:anchor+h],first,anchor+long,width)
    k,q,gap=p.match(first[v-h:v+h],second,v+(short if change else 0),400)
    error=k-v-short
    return (min(r,q)>=.60 and min(g,gap)>=.04 and abs(error)<=50,
            2*error,r,g,q,gap,2*short,2*(k-v))


def check(p,audio,marks,delays):
    for width in (375,750,1500):
        for change in (False,True):
            for group in p.GROUPS:
                for i in group:
                    hits,unique=[],[]
                    for j,t in enumerate(marks[i],1):
                        keep={}
                        for other in group:
                            outcome=shifted(p,audio,t,delays[other],width,change)
                            keep[other]=outcome[0]
                            if not change:
                                assert keep[other]==p.test_mark(audio,t,delays[other],width)[0]
                            if (i,j,other)==(421,2,420):
                                print("421 click 2 at 420 delay",width,change,
                                      "pass, error us, two scores and margins, predicted and selected us",*outcome)
                        hits.append(int(keep[i]))
                        unique.append(int(keep[i] and sum(keep.values())==1))
                    print(width,"predicted" if change else "zero",i,
                          ''.join(map(str,hits)),''.join(map(str,unique)))


if __name__=="__main__":
    if not __debug__:
        raise ValueError("Enable assertions")
    p=read_detector()
    p.synthetic()
    if len(sys.argv)>1:
        root=Path(sys.argv[1])
        p.check(root)
        times,directions=p.catalog(root)
        raw=sys.stdin.buffer.read((60-p.OFFSET)*p.FS*12+1)
        if sha256(raw).hexdigest()!='bfa6871aa4d353ff81fb86652ae425bdcaa0e99f6bb156c5628d6a1500df1d55':
            raise ValueError("Check decoded input")
        wave=np.frombuffer(raw,"<i2").reshape(-1,6)
        check(p,[p.filter_audio(wave[:,j]) for j in (0,1,5)],times,directions)
