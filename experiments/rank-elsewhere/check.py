"""Independent check of T-2593. Written by a second agent from the text of plan.md, before opening rank.py or recount.py.
Standard library only.   python3 -I check.py CALIFORNIA_gps.csv MEXICO_FastLoc_GPS_data.csv
The plan does not say how the 'worst' spike is chosen, so both readings are printed. The author drops 35 spikes in Mexico, this program 33
(equal spikes side by side: which one goes first is not in the plan). No moment and no score depends on it."""
import csv, math, random, statistics as st, sys
from bisect import bisect_left
from collections import defaultdict
from datetime import datetime, timezone

def load(path, worst):
    rows = []
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        if r['visible'] != 'true' or r['manually-marked-outlier'] not in ('', 'false') or not r['location-lat'] or not r['location-long']:
            continue
        t = datetime.strptime(r['timestamp'], '%Y-%m-%d %H:%M:%S.%f').replace(tzinfo=timezone.utc).timestamp()
        rows.append((r['individual-local-identifier'], t, float(r['location-long']), float(r['location-lat'])))
    kx = 111.32 * math.cos(math.radians(st.median(r[3] for r in rows)))
    byw = defaultdict(dict)
    for w, t, lo, la in rows:
        byw[w][int(t)] = (t, lo * kx, la * 111.13)
    out, spikes = {}, 0
    for w, d in byw.items():
        f = [d[k] for k in sorted(d)]
        while True:
            v = [math.dist(a[1:], b[1:]) * 1000 / (b[0] - a[0]) for a, b in zip(f, f[1:])]
            bad = [(worst(v[i - 1], v[i]), i) for i in range(1, len(f) - 1) if v[i - 1] > 4 and v[i] > 4]
            if not bad: break
            f.pop(max(bad)[1]); spikes += 1
        out[w] = f
    return out, spikes

class Track:
    def __init__(s, f): s.f, s.t = f, [x[0] for x in f]
    def at(s, t, gap):
        i = bisect_left(s.t, t)
        if i < len(s.t) and s.t[i] == t: return s.f[i][1:]
        if i == 0 or i == len(s.t) or s.t[i] - s.t[i - 1] > gap: return None
        a, b = s.f[i - 1], s.f[i]; u = (t - a[0]) / (b[0] - a[0])
        return a[1] + u * (b[1] - a[1]), a[2] + u * (b[2] - a[2])
    def near(s, t, lim):
        i = bisect_left(s.t, t)
        return any(0 <= j < len(s.t) and abs(s.t[j] - t) <= lim for j in (i - 1, i))

def year(t): return datetime.fromtimestamp(t, timezone.utc).year
def day(t): return datetime.fromtimestamp(t, timezone.utc).date()

def moments(tr, half=3600, gap=7200, near=1200, lo=.5, hi=5, vmin=.4, sep=1800):
    T = {w: Track(f) for w, f in tr.items()}; out = []; ids = sorted(T)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            A, B, last = T[a], T[b], -1e18
            for t in sorted(set(A.t) | set(B.t)):
                if t - last < sep or not (A.near(t, near) and B.near(t, near)): continue
                p = [X.at(t + h, gap) for X in (A, B) for h in (-half, 0, half)]
                if None in p: continue
                dx, dy = p[4][0] - p[1][0], p[4][1] - p[1][1]; r = math.hypot(dx, dy)
                cx = (p[2][0] - p[0][0] + p[5][0] - p[3][0]) / 2; cy = (p[2][1] - p[0][1] + p[5][1] - p[3][1]) / 2
                v = math.hypot(cx, cy) * 1000 / (2 * half)
                if not (lo <= r <= hi and v >= vmin): continue
                last = t
                out.append(dict(a=a, b=b, t=t, r=r, v=v, th=math.atan2(dy, dx) - math.atan2(cy, cx),
                    dv=math.hypot(p[5][0]-p[3][0]-p[2][0]+p[0][0], p[5][1]-p[3][1]-p[2][1]+p[0][1])*1000/(2*half)))
    return out

def groups(ms):
    par = {}
    def find(x):
        while par.setdefault(x, x) != x: x = par[x]
        return x
    for m in ms: par[find((year(m['t']), m['a']))] = find((year(m['t']), m['b']))
    g = defaultdict(list)
    for m in ms: g[find((year(m['t']), m['a']))].append(m)
    return list(g.values())

def daymeans(g, least=3):
    d = defaultdict(list)
    for m in g: d[day(m['t'])].append((math.cos(2 * m['th']), math.sin(2 * m['th'])))
    return [(st.mean(x[0] for x in d[k]), st.mean(x[1] for x in d[k])) for k in sorted(d) if len(d[k]) >= least]

def combine(gs, w): return sum(w(n) * x for x, n in gs) / sum(w(n) for _, n in gs)

def report(name, ms, w=math.sqrt, n=4000, least=3):
    D = [d for d in (daymeans(g, least) for g in groups(ms)) if d]
    c = [(st.mean(x[0] for x in d), len(d)) for d in D]; s = [st.mean(x[1] for x in d) for d in D]
    R = random.Random(1); real = combine(c, w)
    b = sorted(combine(R.choices(c, k=len(c)), w) for _ in range(n))
    low = 0
    for _ in range(n):
        q = []
        for (x, k), y in zip(c, s):
            f = R.random() * 2 * math.pi; q.append((x * math.cos(f) - y * math.sin(f), k))
        low += combine(q, w) <= real
    print(f'{name:44s} {real:+.4f} ({b[int(.025*n)]:+.3f} to {b[int(.975*n)-1]:+.3f})  p {(low+1)/(n+1):.3f}  {len(c)} groups {sum(k for _, k in c)} days')
    return real

def main():
    for label, worst in (('spike worst = faster leg', max), ('spike worst = slower leg', min)):
        allm = []
        for p in sys.argv[1:3]:
            tr, sp = load(p, worst); m = moments(tr); allm += m
            print(label, '| whales', len(tr), 'fixes', sum(map(len, tr.values())), 'spikes', sp, 'moments', len(m))
        gs = groups(allm); kept = 0; whales = set()
        for g in sorted(gs, key=lambda g: g[0]['t']):
            d = daymeans(g); days = defaultdict(int)
            for m in g: days[day(m['t'])] += 1
            k = sum(x for x in days.values() if x >= 3); kept += k
            if d: whales |= {x for m in g for x in (m['a'], m['b'])}
            print('  ', min(days), 'to', max(days), 'whales', len({x for m in g for x in (m['a'], m['b'])}), 'pairs', len({(m['a'], m['b']) for m in g}),
                  'moments', len(g), 'kept', k, 'days', len(d), 'score', f"{st.mean(x[0] for x in d):+.4f}" if d else '-')
        print('  moments', len(allm), 'kept', kept, 'whales in scored groups', len(whales))
        real = report('PLANNED SCORE', allm)
    big = max(gs, key=lambda g: len(daymeans(g)))
    report('without the largest group', [m for g in gs if g is not big for m in g])
    report('each day alike', allm, lambda k: k)
    report('each group alike', allm, lambda k: 1)
    return allm, gs

if __name__ == '__main__': main()
