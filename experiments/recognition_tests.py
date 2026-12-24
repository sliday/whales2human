"""Synthetic and exhaustive small checks for recognition_donors. No field data."""
from datetime import date
from fractions import Fraction as F
from itertools import combinations_with_replacement
from pathlib import Path
from hashlib import sha256
import runpy


def reference(donors, ticks, minimum, horizon):
    def group(x, level):
        t = x.bins
        key = (t[:2],len(t)==4)
        if level and len(t)==4:
            key += ((t[3]-1)//4 if level==1 else t[3],)
        return key

    def mean(values):
        return sum(values,F(0))/len(values)

    def label(x,level):
        return mean([d.hit for d in donors if group(d,level)==group(x,level)])

    fake = {d:tuple(label(d,j) for j in range(3)) for d in donors}
    prev = None
    for t in range(horizon+1):
        history = lambda path: tuple(q for q in path if q<=t)
        eligible = [d for d in donors if history(d.bins)==history(ticks)]
        if len(eligible)<minimum:
            assert prev is not None
            yield prev._replace(n=len(eligible), held=True)
            continue
        p = mean([d.hit for d in eligible])
        f,d,g = [mean([fake[x][j] for x in eligible]) for j in range(3)]
        four, five = [mean([len(x.bins)>=n for x in eligible]) for n in (3,4)]
        next4 = mean([any(t<q<=t+4 for q in x.bins) for x in eligible])
        remain = mean([max(0,x.bins[-1]-t) for x in eligible])/20
        prev = Estimate(p,f,d,g,len(eligible),False,four,five,next4,remain)
        yield prev


def row(*gaps,year=2006,clan='EC1',month=1):
    return {'Date':f'20-{month}-{year}','Clan':clan,'nClicks':str(len(gaps)+1),
            **{f'ICI{i}':g for i,g in enumerate(gaps,1)}}


def tests():
    a,b,c,d = [row('.25','.25',*r) for r in (('.125','.125'),('.2','.2'),('.125',),())]
    cutoff = [row('.245','.245','.175','.175'),row('.245','.245','.175','.1750001')]
    invalid = [row('.015','.015',year=2013),row('.01','.2'),row('.3','.2',''),
               row('.3','.2',clan='EC2'),row('.4'),row('.1','.1','.1','.1','0')]
    donors, flow = parse([a,b,c,d]+invalid)
    assert (len(donors),flow['short'],flow['hits'],flow['dates'])==(4,2,1,1)
    assert [z.hit for z in parse(cutoff)[0]]==[1,0]   # exact 1.4
    assert len(parse([row('.015','.015')])[0])==1
    assert bins(('.025','.025','.05','.01','.71'))==(1,1,2,3)
    assert bins(('.1','0','.2'))==(2,)
    model = Observer(donors)
    pos = model.trace((5,10,13,15),horizon=48)
    neg = model.trace((5,10,14,18),horizon=48)
    assert pos[:13]==neg[:13]
    assert pos[12]==Estimate(F(1,4),F(1,4),F(1,4),F(1,4),4,False,F(3,4),F(1,2),F(3,4),F(1,8))
    assert pos[13].p-pos[13].f==F(1,4) and neg[13].p-neg[13].f==-F(1,4)
    assert all(x.g==x.d==x.p for x in pos)
    assert pos[15:]==(pos[15],)*34
    never = model.trace((5,10,13,14))
    assert never[14].n==0 and never[14].held and never[14].p==never[13].p
    # Same fifth tick and different substructure: p varies, even with G.
    h, _ = parse([a,row('.25','.25','.25','.025'),row('.23','.23','.25','.04')])
    score = Observer(h).trace(h[0].bins)[15]
    assert (score.p,score.f,score.d,score.g)==(1,F(1,3),F(1,3),F(1,2))
    # With one whole date held out, remaining labels must be constant.
    folds = list(validate(parse([a,b | {'Date':'20/02/2006'}])[0]))
    assert len(folds)==2 and all(r[2]==(1.,)*4 for r in folds)
    # All small paths including coincident ticks, abstentions and unseen prefixes.
    paths = [t for n in (2,3,4) for t in combinations_with_replacement((1,2,4,8),n)]
    pool = [Donor(date(2006,1,1),t,int(len(t)==4 and t[2]==4)) for i,t in enumerate(paths) if i%4]
    scorer = Observer(pool)
    for ticks in paths+[(),(3,), (1,1,1,1)]:
        for minimum in (1,7):
            values = scorer.trace(ticks, minimum, 12)
            assert values==tuple(reference(pool,ticks,minimum,12))
            for j in range(13):
                prefix = tuple(t for t in ticks if t<=j)
                assert scorer.trace(prefix,minimum,j)[j]==values[j]
    print('Synthetic donor path checks passed',len(paths)+3,'queries, 2 thresholds, 13 ticks.')


if __name__=='__main__':
    source = Path(__file__).with_name('recognition_donors.py')
    if (not __debug__ or source.is_symlink() or source.stat().st_size>100_000 or
        sha256(source.read_bytes()).hexdigest() !=
        'ea276c466c0a7eac9458a04a1a34658388a8f12f07753d868b5d3771cab3f3ee'):
        raise ValueError('Check companion and enable assertions')
    local = runpy.run_path(str(source))
    Donor, Estimate, Observer, bins, parse, validate = (
        local[k] for k in ('Donor','Estimate','Observer','bins','parse','validate'))
    tests()
