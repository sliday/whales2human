# Does the released table fit what the plan says about it? No planned test is computed here.
# usage: second_fit.py INPUT.csv OUTPUT_FOLDER
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from second_lib import *
sha, n, reps = load()
E = {g: r for g, r in reps.items() if r['loc'] == 'HEL'}; W = {g: r for g, r in reps.items() if r['loc'] == 'BAL'}
print('n range', min(r['n'] for r in reps.values()), max(r['n'] for r in reps.values()))
print('>=50 rows', sum(r['n'] >= 50 for r in W.values()), 'BAL', sum(r['n'] >= 50 for r in E.values()), 'HEL (plan 18, 22)')
print('Jul/Aug', sum(r['first'].month in (7, 8) for r in W.values()), 'of 26,', sum(r['first'].month in (7, 8) for r in E.values()), 'of 42 (plan 19, 42)')
print('years', len({r['first'].year for r in W.values()}), 'BAL', sorted({r['first'].year for r in E.values()}), 'HEL (plan 12, 7)')
d = defaultdict(list)
for g, r in E.items(): d[r['first']].append((g, r['unit']))
print('eastern dates with two repertoires', [(str(k), v) for k, v in sorted(d.items()) if len(v) > 1])
print('positive repertoires: grpvar, unit, dialect, date, foreign rows / rows')
for g, r in reps.items():
    fs = WEST_TYPES if r['loc'] == 'HEL' else EAST_TYPES
    c = Counter(t for t in r['types'] if t in fs)
    if c or r['dialect'] == ('slow' if r['loc'] == 'HEL' else 'fast'):
        m = sum(c.values()); print(' ', g, r['loc'], r['unit'], r['dialect'], r['first'], dict(sorted(c.items())), f"{m}/{r['n']} = {100*m/r['n']:.1f}%", f"type 41 {100*r['types'].count(41)/r['n']:.1f}%")
print('type 82 in BAL, whole repertoires', sum(82 in r['types'] for r in W.values()))
o = sorted(W.values(), key=lambda r: r['first'])
print('gaps between western repertoires in days', [(b['first'] - a['last']).days for a, b in zip(o, o[1:])])
print('union of names: strings with two real names', sorted({r['unit'] for r in E.values() if len(unit_names(r['unit'])) > 1}))
def km(a, b):
    a, b = [tuple(map(math.radians, p)) for p in (a, b)]
    h = math.sin((a[0]-b[0])/2)**2 + math.cos(a[0])*math.cos(b[0])*math.sin((a[1]-b[1])/2)**2
    return 2 * 6371 * math.asin(math.sqrt(h))
rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
for g in sorted(reps):
    P = {(float(r['lat']), float(r['long'])) for r in rows if int(r['grpvar']) == g and r['lat'] not in ('', 'NA')}
    s = max((km(a, b) for a in P for b in P), default=0)
    if s > 60: print('  positions far apart in', g, reps[g]['loc'], f'{s:.0f} km')
