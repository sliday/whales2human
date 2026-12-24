"""T02. Timing compatibility of nonconsecutive RC starts. See skipped-replies-plan.md."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from itertools import product
import json
from math import dist, isfinite
from pathlib import Path
from statistics import median
import sys

# Only the repository's reviewed, digest-checking S299R reader from #649.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import sound_travel as st

SEC = 1_000_000
HOUR = 3600*SEC
LIM = 120*SEC
R = 2*SEC
BOUND = LIM+R
SHIFTS = [s for s in range(-120, 121) if abs(s) >= 20]


@dataclass(frozen=True)
class Event:
    t: int
    key: int
    pos: tuple

    def located(self):
        return all(map(isfinite, self.pos))


@dataclass(frozen=True)
class Chain:
    keys: tuple
    outer_b: bool
    start: int
    middle: int
    end: int
    r1: int   # nominal time gaps less modeled delays, before any correction
    r2: int
    lo: int   # closed interval for total b shift u in integer microseconds
    hi: int

    def sign(self):
        return -1 if self.outer_b else 1

    def residuals(self, u):
        return self.r1+self.sign()*u, self.r2-self.sign()*u

    def restrict(self, low, high):
        """Intersect with low <= sign*u <= high."""
        if self.outer_b:
            low, high = -high, -low
        return replace(self, lo=max(self.lo, low), hi=min(self.hi, high))


def intervals(events, speed=1500, cap=10, error=0, fixed=None):
    """Enumerate all chains possible anywhere in the control bank."""
    # The unshifted outside starts have the same tag. The other tag's
    # centre shifts by x = sign*u relative to them.
    out = []
    tol = round(2*error*SEC/speed)
    for b in (False, True):
        outer, inner = events[b], events[not b]
        ot = [i.t for i in outer]
        for m in inner:
            if not m.located():
                continue
            before, after = [], []
            left = bisect_left(ot, m.t-LIM-BOUND)
            right = bisect_right(ot, m.t+LIM+BOUND)
            for e in outer[left:right]:
                if not e.located():
                    continue
                tau = fixed*SEC if fixed is not None else round(dist(e.pos, m.pos)*SEC/speed)
                low, high = max(1, tau-tol), min(LIM, tau+cap*SEC+tol)
                f = m.t-e.t
                if max(-BOUND, low-f) <= min(BOUND, high-f):
                    before.append((e, f-tau, low-f, high-f))
                if max(-BOUND, -f-high) <= min(BOUND, -f-low):
                    after.append((e, -f-tau, -f-high, -f-low))
            for (p, r1, l1, h1), (q, r2, l2, h2) in product(before, after):
                lo, hi = max(l1, l2, -BOUND), min(h1, h2, BOUND)
                if lo <= hi:
                    assert p.t < q.t
                    out.append(Chain((p.key, m.key, q.key), b, p.t, m.t, q.t, r1, r2,
                                     -hi if b else lo, -lo if b else hi))
    return out


def variants(events, chains):
    adjacent, short, long = [], [], []
    times = [[e.t for e in seq] for seq in events]
    for c in chains:
        # max(0, first - second) >= 2 s, and its time reverse.
        short.append(c.restrict((c.r2-c.r1+R+1)//2, BOUND))
        long.append(c.restrict(-BOUND, (c.r2-c.r1-R)//2))
        a, b = times[c.outer_b], times[not c.outer_b]
        if bisect_right(a, c.end)-bisect_left(a, c.start) != 2:
            continue
        j = bisect_left(b, c.middle)
        # Including missing-position starts and any endpoint ties.
        low = c.end-b[j+1]+1 if j+1 < len(b) else -BOUND
        high = c.start-b[j-1]-1 if j else BOUND
        adjacent.append(c.restrict(low, high))
    return {k: [c for c in rows if c.lo <= c.hi]
            for k, rows in zip(('all', 'adjacent', 'short', 'long'),
                               (chains, adjacent, short, long))}


def pack(active, u):
    """The earliest finish leaves the largest available tail. No touching."""
    spans = [(c.end+c.outer_b*u, c.start+c.outer_b*u, c.keys, c) for c in active]
    result = []
    last = -float('inf')
    for end, start, _, chain in sorted(spans):
        if start > last:
            result.append(chain)
            last = end
    return result


def at(chains, u):
    return pack((c for c in chains if c.lo <= u <= c.hi), u)


def sweep(chains):
    """Constant-score cells. Include endpoint coincidences between opposite directions."""
    changes = defaultdict(list)
    for i, c in enumerate(chains):
        changes[c.lo].append((i, True))
        changes[c.hi+1].append((i, False))
    breaks = {-BOUND, BOUND+1, *changes}
    # Between feasibility changes only the sign of start_j - end_i
    # can alter admissible subsets. Insert both equality and its successor.
    first, second = [[c for c in chains if c.outer_b == b] for b in (False, True)]
    second.sort(key=lambda c: c.start)
    times = [c.start for c in second]
    for a in first:
        for b in second[bisect_left(times, a.start-2*LIM-BOUND):bisect_right(times,a.end+BOUND)]:
            for u in (a.end-b.start, a.start-b.end):
                if max(a.lo, b.lo) <= u <= min(a.hi, b.hi):
                    breaks.update((u, u+1))
    steps = sorted(breaks)
    active, sizes = {}, []
    for u in steps[:-1]:
        for i, add in changes.get(u, ()):
            if add:
                active[i] = chains[i]
            else:
                del active[i]
        sizes.append(len(pack(active.values(), u)))
    return steps, sizes


def best(curve, centre=0, radius=R):
    """Maximum, then nearest correction to zero, then smaller correction."""
    edges, sizes = curve
    left, right = centre-radius, centre+radius
    choices = []
    for i in range(bisect_right(edges,left)-1, bisect_right(edges,right)):
        d = min(max(centre, edges[i]), edges[i+1]-1)-centre
        choices.append((-sizes[i], abs(d), d))
    score, _, correction = min(choices)
    return [-score, correction]


def summary(k, controls):
    return dict(k=k, median=median(controls), excess=k-median(controls),
                ge=sum(x >= k for x in controls), low=min(controls), high=max(controls))


def bank(chains, radius=R):
    curve = sweep(chains)
    scores = {s:best(curve,s*SEC,radius) for s in [0]+SHIFTS}
    obs, delta = scores[0]
    stats = summary(obs,[scores[s][0] for s in SHIFTS])
    stats.update(d_us=delta, zero=best(curve,0,0)[0])
    return stats, scores


def counts(events):
    info = Counter()
    for b in (False, True):
        outside, inside = events[b], events[not b]
        for m in inside:
            prior = [e for e in outside if e.t < m.t]
            later = [e for e in outside if e.t > m.t]
            info['ordered'] += len(prior)*len(later)
            prior = [e for e in prior if m.t-e.t <= LIM]
            later = [e for e in later if e.t-m.t <= LIM]
            info['timed'] += len(prior)*len(later)
            if m.located():
                info['timed_located'] += sum(e.located() for e in prior)*sum(e.located() for e in later)
    return info


def example(events, c, u):
    low, high = c.start+c.outer_b*u, c.end+c.outer_b*u
    n = sum(low <= m.t+b*u <= high for b, seq in enumerate(events) for m in seq)
    return dict(keys=c.keys, outer='ab'[c.outer_b], skipped=n-3,
                gaps_s=[(c.middle-c.start+c.sign()*u)/SEC, (c.end-c.middle-c.sign()*u)/SEC],
                residual_s=[r/SEC for r in c.residuals(u)])


def analyse(day, events):
    chains = intervals(events)
    forms = variants(events, chains)
    rev = [[replace(e,t=-e.t) for e in reversed(seq)] for seq in events]
    reflected = variants(rev, intervals(rev))
    stats, curves = {}, {}
    for kind, rows in forms.items():
        stats[kind], curves[kind] = bank(rows)
        mirror = dict(short='long',long='short').get(kind,kind)
        reverse = bank(reflected[mirror])[1]
        assert all(pair[0] == reverse[-s][0] for s,pair in curves[kind].items())
    diff = {s:v[0]-curves['long'][s][0] for s,v in curves['short'].items()}
    stats['asymmetry'] = summary(diff[0], [diff[s] for s in SHIFTS])
    # Post hoc decomposition. Compare the gain from broadening the search
    # to the same difference in each shifted control.
    gains = {s:v[0]-curves['adjacent'][s][0] for s,v in curves['all'].items()}
    stats['skip_gain'] = summary(gains[0], [gains[s] for s in SHIFTS])
    opt = stats['all']['d_us']
    chosen = at(chains,opt)
    assert len(chosen) == stats['all']['k']
    common = {k: len(at(v,opt)) for k,v in forms.items()}
    for key, pars in [('slow',dict(speed=750)), ('fast',dict(speed=3000)),
                      ('fixed',dict(fixed=st.FIXED[day])),
                      ('1400',dict(speed=1400)), ('1600',dict(speed=1600)),
                      ('5s',dict(cap=5)), ('20s',dict(cap=20)),
                      ('1km',dict(error=1000)), ('5km',dict(error=5000))]:
        stats[key] = bank(intervals(events,**pars))[0]
    stats['uncorrected'] = bank(chains,0)[0]
    omissions = {}
    lo, hi = st.bounds(day,150)
    for h in range(lo//3600000, (hi-1)//3600000+1):
        kept = [c for c in chains if h not in (c.start//HOUR,c.middle//HOUR,c.end//HOUR)]
        omissions[h] = bank(kept)[0]
    return dict(rc=[len(seq) for seq in events],
                located=[sum(e.located() for e in seq) for seq in events],
                counts=counts(events), nominal_candidates=sum(c.lo<=0<=c.hi for c in chains),
                possible=sum(c.lo<=R and c.hi>=-R for c in chains),
                stats=stats, common=common, omissions=omissions,
                chosen=[example(events,c,opt) for c in chosen],
                reversal_checked=4*len(curves['all']),
                results={s:{k:v[s] for k,v in curves.items()} for s in [0]+SHIFTS})


def run(path):
    marks, audit = st.read(path,150)
    data = {'audit':audit}
    for day in st.WINDOWS:
        events = [[Event(m.t*1000,m.key,m.point()) for m in marks[day+t] if m.rc] for t in 'ab']
        data[day] = analyse(day,events)
    return data


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv',type=Path)
    print(json.dumps(run(parser.parse_args().csv),indent=2,sort_keys=True,allow_nan=False))
