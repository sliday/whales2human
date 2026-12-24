"""Independent program for the section "Added after review on 23 December 2026" of plan-v3.md, points 1 to 4.

python3 -I rechecks.py TABLES_FOLDER DATES_FILE|- OUT.csv
Uses recount.py (stops, runs, tests) and reecho.py (echoes) beside it. OUT.csv: one row per case and stop with
echoes on the case's date, the case's own stop included. dates-shared.txt is read from the folder above.
"""
import sys, os, csv, math, time, datetime as dt
from bisect import bisect_left, bisect_right
from functools import lru_cache
from multiprocessing import Pool
from multiprocessing.pool import ThreadPool
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import recount as R, reecho as Q

NEIGHBOURS = {'20170317', '20170319'}
P = dict(lead=0.0,          # the second quiet stretch begins this many s before the run began
         until='fourth',    # and ends at the fourth click | 'forecast'
         echo=0.0)          # slow clicks up to this many s after the case's four click times are ignored

@lru_cache(None)
def slow_hour(folder, h):
    """times and levels of the slow clicks (step 5) of one recorded hour"""
    n = f"{dt.date.fromordinal(h//24).strftime('%Y%m%d')}_{h%24:02d}"
    w, q = R.read(folder, n, 'w'), R.read(folder, n, 'l')
    if w is None or q is None: return (), ()
    q = q[(q[:, 1] >= 8.5) & (q[:, 2] <= 25) & (q[:, 3] >= 9) & (q[:, 4] <= np.maximum(6, q[:, 3]-7))]
    return tuple(q[:, 0]+h//24*86400), tuple(q[:, 1])

def slow_near(folder, stop):
    H = [slow_hour(folder, h) for h in range(int((stop-40)//3600), int((stop+310)//3600)+1)]
    return [t for a in H for t in a[0]], [v for a in H for v in a[1]]

def quiet_rule(c, s):
    """point 2: is stop s as quiet as the run of case c had to be, at the same silence?"""
    t, lv = s['slow']; at = s['stop']-c['stop']; r = [x+at for x in c['run']]; thr = c['first_level']-6
    n = lambda a, b: sum(lv[q] > thr and not any(0 <= t[q]-x <= P['echo'] for x in r if P['echo'])
                         for q in range(bisect_left(t, a), bisect_right(t, b)))
    return n(r[0]-30, r[0]-1) <= 1 and n(r[0]-P['lead'], r[3] if P['until'] == 'fourth' else c['F']+at) <= 1

def compare(cases, stops, rule):
    """copies of the cases with their peers' shares (step 7, ten counted as in point 4)"""
    out = []
    for c in cases:
        d = c['F']-c['stop']; k = R.cls(c['clock']); n = dict(c)
        peers = [s for s in stops if s is not c and s['next'] > s['stop']+d and s['end'] >= s['stop']+d
                 and not (s['run'] and s['run'][3] <= s['stop']+d) and (not rule or quiet_rule(c, s))]
        near = [s for s in peers if s['date'] != c['date'] and abs(s['level']-c['level']) <= 3]
        m = [s for s in near if R.cls(s['clock']) == k]
        if len(m) < 10: m = near
        for name, f in (('', R.quiet), ('2', R.back35)):
            for ref, L in (('matched', m), ('same', [s for s in peers if s['date'] == c['date']])):
                o = [x for x in (f(s, s['stop']+d) for s in L) if x is not None]
                n[ref+name] = float(np.mean(o)) if o else None
        out.append(n)
    return out

def show(title, cases, which=('matched', 'same', 'model', 'second')):
    print(f'\n{title}')
    for w in which:
        print(f"  {dict(second='back in 10-35 min, matched').get(w, w):27s}", R.test(cases, 'out2' if w == 'second' else 'out', 'matched2' if w == 'second' else w))

def sod(s): return s['stop']-s['stop']//86400*86400
def inside(s): return 200 <= sod(s) <= 86400-400

def again(f, *a):
    for k in range(4):
        try: return f(*a)
        except Exception:
            if k == 3: raise
            time.sleep(5*(k+1))

def hunting_echoes(a):
    """echoes of the last hunting clicks before a stop, as in step 9"""
    folder, s = a; hc = Q.hunting_clicks(folder, s['date'], sod(s), False)
    if not hc: return []
    t0, t1 = max(0, math.floor(min(hc)-5)), min(86400, math.ceil(max(hc)+5)); x = again(Q.fetch, s['date'], t0, t1)
    return Q.echoes(Q.curve(*Q.energy_floor(x, 'w'), [t-t0 for t in hc], 'sample'))

def slow_echoes(c):
    day = c['stop']//86400*86400; sc = [t-day for t in c['run']]
    t0, t1 = max(0, math.floor(min(sc)-5)), min(86400, math.ceil(max(sc)+5)); x = again(Q.fetch, c['date'], t0, t1)
    return Q.echoes(Q.curve(*Q.energy_floor(x, 'l'), [t-t0 for t in sc], 'sample'))

def same_date(title, use, others):
    """point 1: own stop against the share of the others. others(c): list of stops with echoes"""
    rows = []
    for c in use:
        o = [Q.hit(c['s'], s['h']) for s in others(c)]
        if o: rows.append(dict(date=c['date'], own=int(Q.hit(c['s'], c['h'])), share=float(np.mean(o)), n=len(o), k=sum(o), stop=c['stop']))
    print(f'\n{title}\n  ', R.test(rows, 'own', 'share'))
    return rows

def main():
    folder, datesfile, outfile = (sys.argv[1:]+[None]*3)[:3]; Pr = Pool(max(1, min(8, (os.cpu_count() or 4)-2)))
    with Pr as pool: dates, _, stops, cases = R.run(folder, datesfile, pool)
    for s in stops: s['slow'] = slow_near(folder, s['stop'])
    for c in cases: c['first_level'] = dict(zip(*c['slow']))[c['run'][0]]
    print(f'{len(dates)} dates, {len(stops)} eligible stops, {len(cases)} cases')
    plain, quiet = compare(cases, stops, False), compare(cases, stops, True)
    show('PLAIN, peers of step 7', plain); show('POINT 2, peers under the quiet rule (the model has no peers)', quiet)
    cs, st = ([s for s in L if s['date'] not in NEIGHBOURS] for L in (cases, stops))
    print(f'\nPOINT 3, 17 and 19 March 2017 in this set: {sorted(NEIGHBOURS & set(dates)) or "no"}')
    show('plain, both dates taken out of cases and peers', compare(cs, st, False)); show('quiet, both dates taken out of cases and peers', compare(cs, st, True))
    if NEIGHBOURS & set(dates):
        for t, L in (('plain', plain), ('quiet', quiet)): show(f'{t}, taken out of the cases only', [c for c in L if c['date'] not in NEIGHBOURS])
    shared = set(open(os.path.join(HERE, '..', 'dates-shared.txt')).read().split())
    show(f'plain, the {len(shared & set(dates))} dates in dates-shared.txt', [c for c in plain if c['date'] in shared])
    show(f'plain, the {len(set(dates)-shared)} other dates', [c for c in plain if c['date'] not in shared])

    test = [c for c in cases if c['run'][0]-c['stop'] <= 90 and inside(c)]
    with ThreadPool(6) as tp:
        for c, h, s in zip(test, tp.map(hunting_echoes, [(folder, c) for c in test], 1), tp.map(slow_echoes, test, 1)): c['h'], c['s'] = h, s
        use = [c for c in test if c['h'] and c['s']]; days = {c['date'] for c in use}
        todo = [s for s in stops if s['date'] in days and inside(s) and 'h' not in s]
        for s, h in zip(todo, tp.map(hunting_echoes, [(folder, s) for s in todo], 1)): s['h'] = h
    with_echo = [s for s in stops if s.get('h') and s['date'] in days]
    print(f"\nPOINT 1. {len(test)} cases within 90 s, {len(use)} with echoes in both on {len(days)} dates; "
          f"{sum(s['date'] in days and inside(s) for s in stops)} stops on these dates, {len(with_echo)} with an echo")
    print('against other dates (step 9):', Q.score(use))
    rows = same_date('against all other stops of the date', use, lambda c: [s for s in with_echo if s['date'] == c['date'] and s is not c])
    small = same_date('against the other cases of the echo test on the date', use, lambda c: [s for s in use if s['date'] == c['date'] and s is not c])
    same_date('against all other cases of the date, also with a run after 90 s', use, lambda c: [s for s in with_echo if s['run'] and s['date'] == c['date'] and s is not c])
    A, B = ({r['stop']: r for r in L} for L in (rows, small)); f = lambda r: f"{r['k']}/{r['n']}" if r else 'none'
    print('\ncase | fits own | fits among other stops | among other cases')
    for c in use: print(R.utc(c['stop']), '|', int(Q.hit(c['s'], c['h'])), '|', f(A.get(c['stop'])), '|', f(B.get(c['stop'])))
    if outfile:
        with open(outfile, 'w', newline='') as g:
            csv.writer(g).writerows([['case_utc', 'stop_utc', 'fits']]+[[R.utc(c['stop']), R.utc(s['stop']), int(Q.hit(c['s'], s['h']))]
                for c in use for s in with_echo if s['date'] == c['date']])
    return cases, stops, use, with_echo

if __name__ == '__main__': main()
