#!/usr/bin/env python3
"""The main number again, plain Python, no code shared with visits.py. Like visits.py it also takes comparison
hours 25 and 26 h away, where plan.md says 2 days. review_check.py gives the number under both readings.
python3 -I check.py HOURLY_CSV BARS_CSV"""
import csv, sys
from datetime import datetime as T, timedelta as dt
H = dt(hours=1); tab = {}
for r in csv.DictReader(open(sys.argv[1])):
    t = T.strptime(r['tbin'], '%m/%d/%Y %H:%M')
    if float(r['Effort_Bin']) > 0 and not (r['Site'] == 'CB' and T(2015, 7, 20) <= t < T(2015, 8, 12)):
        tab[r['Site'], t] = min(1, float(r['Count_Bin']) / float(r['Effort_Bin']))
bars = {}; busy = set()
for s, kind, a, b in csv.reader(open(sys.argv[2])):
    a, b = (T.strptime(x, '%Y-%m-%d %H:%M') for x in (a, b))
    if s == 'QC': continue
    if kind != 'click': bars.setdefault(s, []).append((a, b))
    t = a.replace(minute=0)
    while t < b or t == a.replace(minute=0): busy.add((s, t)); t += H
def state(s, t):
    x = [tab.get((s, t - k * H)) for k in (1, 2, 3)]
    if None in x: return None
    c = lambda v: 0 if v <= 0 else 1 if v <= .5 else 2
    return (c(x[0]), c((x[1] + x[2]) / 2), sum(x) > 0)
Y = C = n = 0; lost = {}
for s, L in bars.items():
    L.sort(); end = None
    for a, b in L:
        new = end is None or a - end >= 12 * H; end = b if new else max(end, b)
        if not new: continue
        t = a.replace(minute=0); st = state(s, t)
        if not st or not st[2]: lost['none around or no cover'] = lost.get('none around or no cover', 0) + 1; continue
        ks = [k for k in range(1, 7) if (s, t + k * H) not in busy][:3]; ks = [k for k in ks if (s, t + k * H) in tab]
        if not ks: lost['no quiet hour'] = lost.get('no quiet hour', 0) + 1; continue
        for span in (30, 60):
            v = []
            for d in range(-span, span + 1):
                for h in range(-2, 3):
                    u = t + dt(days=d) + h * H
                    if abs(u - t) <= 24 * H or state(s, u) != st: continue
                    if any((s, u + k * H) in busy for k in range(-12, 7)): continue
                    x = [tab.get((s, u + k * H)) for k in ks]
                    if None not in x: v.append(sum(x) / len(x))
            if len(v) >= 5: break
        else: lost['few controls'] = lost.get('few controls', 0) + 1; continue
        n += 1; Y += sum(tab[s, t + k * H] for k in ks) / len(ks); C += sum(v) / len(v)
print(f'visits {n}, clicks in {Y / n:.3f} of bins against {C / n:.3f}, missing share {1 - Y / C:+.3f}; left out {lost}')
