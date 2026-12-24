"""Post hoc T-2225. Nearest and farthest calendar alternatives."""
import csv
from collections import Counter
from datetime import date
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).parent))
from id_ipilink import rows, ipi, write


def calendar():
    with (Path(__file__).parent/'id-ipilink-decisions.csv').open() as f:
        panel = {r['day']:r for r in csv.DictReader(f) if r['panel']=='nondev'}
    eligible = [r for r in rows if r['split']!='DEV' and r['pair_both_qual']=='1']
    assert len(panel)==68
    for r in eligible:
        near = [s for s in eligible if s!=r and
                all(s[k]==r[k] for k in ('site','season','amar'))]
        if len(near)<2:
            assert r['station_day'] not in panel
            continue
        target = panel[r['station_day']]
        gap = [abs((date.fromisoformat(r['date'])-date.fromisoformat(s['date'])).days) for s in near]
        delta = abs(ipi(r,'bef')-ipi(r,'aft'))
        assert delta==int(target['difference']) and len(near)+1==int(target['n'])
        out = dict(day=r['station_day'],site=r['site'],season=r['season'],amar=r['amar'],
                   tracks=int(r['n_whales']),paired=delta)
        for key,d in [('near',min(gap)),('far',max(gap))]:
            chosen = [s for s,g in zip(near,gap) if g==d]
            differences = [abs(ipi(r,'bef')-ipi(s,'aft')) for s in chosen]
            size = len(chosen)
            win = Fraction(sum(delta<v for v in differences),size)
            tie = Fraction(differences.count(delta),size)
            out.update({key+'_'+k:v for k,v in dict(days=d,
                rivals=' '.join(s['station_day'] for s in chosen),
                distances=' '.join(map(str,differences)),calendar_tie=int(size>1),
                wins=win,ties=tie,losses=1-win-tie,credit=win+tie/2,
                edge_ms=Fraction(sum(differences)-size*delta,size*10000),
                inside=Fraction(sum(v<=2500 for v in differences),size)).items()})
        yield out


def summary(data):
    splits = [('all',data),('equal_group',data),('one',[r for r in data if r['tracks']==1]),
              ('multiple',[r for r in data if r['tracks']>1])]
    for a,b in [(1,1),(2,7),(8,float('inf'))]:
        splits.append((f'{a}-{b} days',[r for r in data if a<=r['near_days']<=b]))
    for key in ('site','season','amar'):
        for val in sorted(set(r[key] for r in data)):
            splits.append((val,[r for r in data if r[key]==val]))
            if key!='amar':
                splits.append(('drop='+val,[r for r in data if r[key]!=val]))
    for split,pool in splits:
        if not pool:
            print(split,'empty')
            continue
        n = len(pool)
        sizes = Counter(r['amar'] for r in pool)
        def avg(k):
            return float(sum(r[k]*Fraction(1,len(sizes)*sizes[r['amar']] if split=='equal_group' else n)
                             for r in pool))
        out = dict(split=split,queries=n,groups=len(sizes))
        for mode in ('near','far'):
            for metric in ('calendar_tie','wins','ties','losses','credit','edge_ms','inside'):
                k = mode+'_'+metric
                out[k] = avg(k)
        out['credit_near_minus_far'] = out['near_credit']-out['far_credit']
        print(split,n,*(round(out[k],5) for k in ('near_credit','far_credit','credit_near_minus_far')))
        yield out


if __name__=='__main__':
    data = list(calendar())
    assert len(data)==68 and all(r['tracks']>=1 for r in data)
    write('calendar-decisions',[{k:float(v) if isinstance(v,Fraction) else v for k,v in r.items()} for r in data])
    write('calendar-summary',list(summary(data)))
    gaps = []
    for mode in ('near','far'):
        histogram = Counter(r[mode+'_days'] for r in data)
        gaps.extend(dict(mode=mode,days=k,count=v) for k,v in sorted(histogram.items()))
    write('calendar-gaps',gaps)
