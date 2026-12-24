"""Prefix observer from historical Dominica calls. Uses no listener outcomes."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
from datetime import date, datetime
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from itertools import islice
from math import ceil, inf
from pathlib import Path
from statistics import fmean
from typing import NamedTuple


class Donor(NamedTuple):
    day: date
    bins: tuple
    hit: int


class Estimate(NamedTuple):
    p: F
    f: F
    d: F
    g: F
    n: int
    held: bool
    four: F
    five: F
    next4: F
    remain: F


def bins(gaps):
    """Arrival ticks of clicks 2 through 5, relative to click 1. Input seconds."""
    end = F(0)
    out = []
    for gap in islice(gaps, 4):
        x = F(gap or 0)
        if x <= 0:
            break
        end += x
        out.append(ceil(20*end))
    return tuple(out)


def parse(rows):
    # #611 selection. The #204 target uses original intervals, before binning.
    donors, flow = [], Counter()
    for row in rows:
        day = datetime.strptime(row['Date'].replace('-', '/'), '%d/%m/%Y').date()
        if not (2005 <= day.year <= 2012 and row['Clan'] == 'EC1'):
            continue
        flow['historical'] += 1
        n = int(row['nClicks'])
        if n < 3:
            flow['under_three'] += 1
            continue
        gaps = [F(row[f'ICI{i}'] or 0) for i in range(1, min(n, 10))]
        if min(gaps) <= 0:
            flow['missing_or_nonpositive'] += 1
            continue
        if min(gaps[:2]) < F(15,1000):
            flow['early_under_15ms'] += 1
            continue
        a, b = gaps[:2], gaps[2:4]
        hit = n >= 5 and min(a) > max(b) and 5*sum(a) >= 7*sum(b)
        donors.append(Donor(day, bins(gaps), int(hit)))
        flow['donors'] += 1
        flow['short'] += n < 5
        flow['hits'] += hit
    flow['dates'] = len({d.day for d in donors})
    return tuple(donors), flow


def load(data):
    """Sharma et al. S01 catalogue, dates, clan and timing only."""
    p = Path(data) / 'S01' / 'DominicaCodas.csv'
    if p.is_symlink() or not p.is_file() or p.stat().st_size > 32_000_000:
        raise ValueError('Check S01 catalogue')
    raw = p.read_bytes()
    if sha256(raw).hexdigest() != '53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45':
        raise ValueError('Check S01 catalogue release')
    return parse(DictReader(StringIO(raw.decode('utf-8-sig'))))


class Observer:
    """Hold only training donors. All four dictionaries are rebuilt per fold."""
    def __init__(self, donors):
        groups = defaultdict(list)
        items = []
        for _, ticks, hit in donors:
            # F holds the first two binned arrivals and presence of a fifth.
            # D also preserves the 200 ms ceiling of the first-to-fifth span.
            key = ticks[:2] + (len(ticks) == 4,)
            long_key = key + ((ticks[3]+3)//4 if key[-1] else None,)
            exact_key = long_key + (ticks[3] if key[-1] else None,)
            groups[key].append(hit)
            groups[long_key].append(hit)
            groups[exact_key].append(hit)
            items.append((ticks + (inf,)*(4-len(ticks)), hit, key, long_key, exact_key, ticks))
        flags = {k:F(sum(v),len(v)) for k,v in groups.items()}
        self.paths = []
        self.sums = [(0,F(0),F(0),F(0),0,0,0,0,0)]
        # Missing marks sort after any observed tick. Each prefix therefore
        # maps to a contiguous slice, including donors still waiting to click.
        for path,hit,k,d,g,ticks in sorted(items):
            self.paths.append(path)
            row = (hit,flags[k],flags[d],flags[g],len(ticks)>=3,len(ticks)==4,
                   ticks[-1] if len(ticks)==2 else 0,
                   ticks[-1] if len(ticks)==3 else 0,ticks[-1] if len(ticks)==4 else 0)
            self.sums.append(tuple(x+y for x,y in zip(row,self.sums[-1])))

    def trace(self, bins, minimum=1, horizon=40):
        """One estimate per age 0..horizon. Supply ordered arrival bins after click 1."""
        if not 1 <= minimum <= len(self.paths) or horizon < 0:
            raise ValueError('Insufficient donors or invalid horizon')
        out = []
        prefix = ()
        ticks = tuple(bins[:4])
        for age in range(horizon+1):
            while len(prefix)<len(ticks) and ticks[len(prefix)]<=age:
                prefix += (ticks[len(prefix)],)
            k = len(prefix)
            lo = bisect_left(self.paths, prefix + ((age+1,) if k<4 else ()))
            hi = bisect_right(self.paths, prefix + (inf,)*(4-k))
            n = hi-lo
            if n < minimum:
                out.append(out[-1]._replace(n=n,held=True))
                continue
            h,f,d,g,four,five,end3,end4,end5 = (x-y for x,y in zip(self.sums[hi],self.sums[lo]))
            soon = bisect_left(self.paths, prefix + (age+5,), lo, hi)-lo if k<4 else 0
            remaining = 0
            if k < 2:
                # A three-click donor can also have its final mark pending.
                remaining = end3-age*(n-four)
            if k < 3:
                remaining += end4-age*(four-five)
            if k < 4:
                remaining += end5-age*five
            out.append(Estimate(F(h,n),f/n,d/n,g/n,n,False,F(four,n),F(five,n),
                                F(soon,n),F(remaining,20*n)))
        return tuple(out)


def validate(donors, minimum=1):
    """Historical leave-date-out Brier losses for H, F, D and G at ages .30..1.20 s."""
    by_day = defaultdict(list)
    for donor in donors:
        by_day[donor.day].append(donor)
    for day, test in sorted(by_day.items()):
        model = Observer(row for row in donors if row.day != day)
        paths = [model.trace(x.bins, minimum, 24)[6:] for x in test]
        errors = tuple(fmean((float(y[k])-x.hit)**2 for x,ys in zip(test,paths) for y in ys)
                       for k in range(4))
        yield day, len(test), errors, sum(y.held for ys in paths for y in ys)
