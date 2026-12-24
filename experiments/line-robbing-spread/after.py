"""Checks chosen AFTER the score. python3 -I after.py S1.docx station_rows.csv REPORT_DIR [sablefish.csv]
sablefish.csv: year,station,fish summed from the NOAA file (python3 -I after.py fish out.csv < the 853 MB file)."""
import collections, csv, importlib.util, os, random, sys
sp = importlib.util.spec_from_file_location('spread', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spread.py'))
S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S); mean = S.mean


def fish(out):
    rd = csv.reader(sys.stdin); h = next(rd)
    i = {k: h.index(k) for k in ('country', 'year', 'station_number', 'common_name', 'catch_freq')}
    c = collections.Counter(); names = collections.Counter()
    for r in rd:
        if r[i['country']] == 'United States' and int(r[i['year']]) >= 1998 and 'ablefish' in r[i['common_name']]:
            c[int(r[i['year']]), int(r[i['station_number']])] += float(r[i['catch_freq']] or 0); names[r[i['common_name']]] += 1
    print(names)
    with open(out, 'w', newline='') as f: csv.writer(f).writerows([(*k, v) for k, v in sorted(c.items())])


def main(a):
    pos, s2, present, flag, rep = S.load(a); M = S.Map(pos); Y = S.YEARS; G = set(S.GULF); R = random.Random(1)
    H = [sorted(flag[y] & present[y] & G) for y in Y]; d = M.away(H[0]); m = S.yearly(M, H); f = lambda q: S.later_minus_early(S.yearly(M, q))
    print('A. p with many more shuffles')
    for name, h in (('main', H), ('supplement for 1998-2010', [sorted(s2[y] & G) for y in range(1998, 2011)] + H[13:])):
        n, t = S.shuffled(M, h, R, f, 20000, 10 ** 7); print(f'  {name}: {f(h):.1f} km, p = {S.p_of(f(h), n):.4f} ({len(n)} of {t})')
    print('B. one year left out at a time: later minus early, km')
    lo = []
    for i in range(1, 26):
        q = list(m); q[i] = None; lo.append((round(S.later_minus_early(q)), Y[i]))
    print('  smallest', sorted(lo)[:4], 'largest', sorted(lo)[-3:])
    print('C. where: hits per surveyed year by side of the 1998 centre (common stations)')
    lon = mean([pos[s][1] for s in H[0]])
    for nm, ys in (('1999-2004', range(1999, 2005)), ('2005-2010', range(2005, 2011)), ('2011-2016', range(2011, 2017)), ('2017-2023', range(2017, 2024))):
        row = []
        for src in ([(y, s) for y in ys for s in flag[y] & present[y] & S.COMMON], [(y, s) for y in ys for s in present[y] & S.COMMON]):
            c = collections.Counter(('near' if d[s] <= 400 else 'west' if pos[s][1] < lon else 'east') for y, s in src)
            row.append({k: round(c[k] / len(ys), 1) for k in ('west', 'near', 'east')})
        print(f'  {nm}: damage {row[0]}; whales present {row[1]}')
    print('  stations beyond 400 km: west', sum(d[s] > 400 and pos[s][1] < lon for s in S.COMMON), 'east', sum(d[s] > 400 and pos[s][1] >= lon for s in S.COMMON), 'near', sum(d[s] <= 400 for s in S.COMMON))
    print('D. stations 1-61: year, stations with whales, with damage'); print('  ', [(y, len(present[y] - G), len((flag[y] & present[y]) - G)) for y in Y])
    print('E. one year to the next (correlation of yearly mean distances, 1999-2023)')
    v = m[1:]; c = lambda x, y: (lambda p, q: sum((a - p) * (b - q) for a, b in zip(x, y)) / (sum((a - p) ** 2 for a in x) * sum((b - q) ** 2 for b in y)) ** .5)(mean(x), mean(y))
    print(f'  {c(v[:-1], v[1:]):.2f}; shuffled years mean {mean([(lambda z: c(z[:-1], z[1:]))(R.sample(v, 25)) for _ in range(2000)]):.2f}')
    print('F. how often each made-up map gives a shift within 15 km of the real one, if it passes the 2014 test')
    W = S.Worlds(M, H, R); r = f(H)
    for nm, mk in (('fixed map', W.fixed), ('wandering, keeps 0.6', lambda: W.wander(.6)), ('wandering, keeps 0.85', lambda: W.wander(.85)),
                   ('spread 60', lambda: W.spread(60, 150, 60)), ('spread 81.3', lambda: W.spread(81.3, 150, 60)), ('spread 81.3, soft edge', lambda: W.spread(81.3, 150, 120)), ('spread 120', lambda: W.spread(120, 100, 60))):
        q = []; t = 0
        while len(q) < 500:
            t += 1; h = mk()
            if S.published(M, h[:13])[2]: q.append(f(h))
        print(f'  {nm}: {mean([abs(x - r) <= 15 for x in q]):.3f}; at least as large {mean([x >= r for x in q]):.3f}; passes the 2014 test {500 / t:.3f}', flush=True)
    print('G. all stations with whales present, same shuffle rule as the main test')
    P = [sorted(present[y] & G) for y in Y]; ok = S.published(M, P[:13]); print('  the 2014 test on presence, own 1998 centre:', [round(x, 2) for x in ok[:3]])
    ds = lambda hh: [mean([d[s] for s in h if s in S.COMMON]) for h in hh]
    q = ds(P); print('  yearly mean distance from the damage centre', [round(x) for x in q])
    print('  slope 1999-2010', round(S.line(range(12), q[1:13])[0], 1), 'p', S.p_of(S.line(range(12), q[1:13])[0], [S.line(range(12), R.sample(q[1:13], 12))[0] for _ in range(9999)]))
    print('H. other readings of the published distance (paper: 81.3, r2 0.55)')
    T = [sorted(s2[y] & G) for y in range(1998, 2011)]
    slope = [s for s in M.coast if s < 109]; along = {slope[0]: 0}
    for x, y in zip(slope, slope[1:]): along[y] = along[x] + S.km(pos[x], pos[y])
    al = lambda s: along[min(slope, key=lambda q: S.km(pos[q], pos[s]))]; c0 = mean([al(s) for s in T[0]])
    for nm, dist in (('straight', lambda s: d[s]), ('along the slope', lambda s: abs(al(s) - c0))):
        run = 0; seen = set(); front = []; wid = []; allw = []
        for h in T:
            seen |= set(h); front.append(max(dist(s) for s in seen)); e = [dist(s) if pos[s][1] >= lon else -dist(s) for s in h]
            wid.append(max(e) - min(e)); g = [dist(s) if pos[s][1] >= lon else -dist(s) for s in seen]; allw.append(max(g) - min(g))
        for k, y in (('farthest of the year', [max(dist(s) for s in h) for h in T]), ('farthest so far', front), ('width in the year', wid), ('width so far', allw)):
            b, r2, _, _ = S.line(range(13), y); print(f'  {nm}, {k}: {b:.1f}, r2 {r2:.2f}')
    if len(a) > 3:
        print('I. did the sablefish move? survey catch of sablefish, common stations, 1999-2017')
        F = {(int(y), int(s)): float(v) for y, s, v in csv.reader(open(a[3]))}
        z = [sum(F.get((y, s), 0) * d[s] for s in S.COMMON) / sum(F.get((y, s), 0) for s in S.COMMON) for y in range(1998, 2018)]
        print('  catch-weighted mean distance by year', [round(x) for x in z]); mm = mean
        print(f'  1999-2004 {mm(z[1:7]):.0f}, 2005-2010 {mm(z[7:13]):.0f}, 2011-2017 {mm(z[13:]):.0f} km; hits 2011-2017 {mm(m[13:20]):.0f} km')
        print(f'  year by year, catch against hits: r = {c(z[1:], m[1:20]):.2f}')
        for nm, ok in (('near', lambda s: d[s] <= 400), ('west', lambda s: d[s] > 400 and pos[s][1] < lon), ('east', lambda s: d[s] > 400 and pos[s][1] >= lon)):
            t = [mean([F.get((y, s), 0) for s in S.COMMON if ok(s)]) for y in range(1998, 2018)]
            print(f'   sablefish a station, {nm}: 1999-2004 {mm(t[1:7]):.0f}, 2005-2010 {mm(t[7:13]):.0f}, 2011-2017 {mm(t[13:]):.0f}')
    print('J. were the far stations robbed later because whales came more, or because whales there did damage more often?')
    far = [s for s in S.COMMON if d[s] > 400]
    for nm, ys in (('1998', [1998]), ('1999-2004', range(1999, 2005)), ('2005-2010', range(2005, 2011)), ('2011-2023', range(2011, 2024))):
        w = sum(s in present[y] for y in ys for s in far); g = sum(s in present[y] and s in flag[y] for y in ys for s in far); n = len(far) * len(ys)
        print(f'  {nm}: {n} visits to far stations, whales at {w} ({100 * w / n:.0f}%), damage at {g} of those ({100 * g / max(1, w):.0f}%)')


if __name__ == '__main__': fish(sys.argv[2]) if sys.argv[1] == 'fish' else main(sys.argv[1:])
