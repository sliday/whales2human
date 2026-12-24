"""After the score, from the review by @siriusfreak: hits by year, and what to do with years that had no newly hit station.
python3 -I recount.py S1.docx station_rows.csv REPORT_DIR [orders] [seed]     under a minute"""
import importlib.util, os, random, sys
sp = importlib.util.spec_from_file_location('spread', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spread.py'))
S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
PLAN = [4, 13, 7, 7, 9, 5, 13, 10, 8, 12, 21, 10, 10, 14, 10, 10, 14, 15, 15, 19, 21, 18, 17, 8, 9, 12]    # the table in plan.md

pos, _, present, flag, _ = S.load(sys.argv[1:4]); M = S.Map(pos); G = set(S.GULF)
H = [sorted(flag[y] & present[y] & G) for y in S.YEARS]; N = [len(h) for h in H]
print('1. HITS BY YEAR'); print('  1998-2010', N[:13], sum(N[:13])); print('  2011-2023', N[13:], sum(N[13:]), '; all', sum(N))
print('  the plan lists for 2011-2023', PLAN[13:], sum(PLAN[13:]), '; its first 13 years agree:', PLAN[:13] == N[:13])
for y, a, b in zip(S.YEARS, PLAN, N):
    if a != b: print(f'  {y}: plan {a}, counted {b}; hits at stations numbered above 149: {sorted(s for s in flag[y] & present[y] if s > 149)}')
print('  damage noted at any station that is not among the 73:', {y: sorted(flag[y] - G) for y in S.YEARS if flag[y] - G})
print('  the same with a whale seen:', {y: sorted((flag[y] & present[y]) - G) for y in S.YEARS if (flag[y] & present[y]) - G})


def fronts(h):
    """Points (year, km) of the 2014 test for one order, under each reading."""
    d = M.away(h[0]); seen = set(); new, any_, zero, held = [], [], [], []; far = 0
    for t, q in enumerate(h[:13]):
        n = [d[s] for s in q if s not in seen]; seen |= set(q); any_.append((t, max(d[s] for s in q)))
        far = max([far] + n); zero.append((t, max(n, default=0))); held.append((t, max(n) if n else far))
        if n: new.append((t, max(n)))
    return new, any_, zero, held


def fit(p):
    if len(p) < 5: return 0, 0, False
    b, r2, t, _ = S.line(*zip(*p)); return b, r2, b > 0 and abs(t) > S.T05[len(p) - 2]


NAMES = ['left out (the program)', 'farthest hit of each year, new or not', 'counted as 0 km', 'given the farthest station reached so far']
main = lambda h: S.later_minus_early(S.yearly(M, h)); real = main(H)
print('2. YEARS WITHOUT A NEWLY HIT STATION'); f = fronts(H)
print('  such years in 1998-2010:', [y for y, t in zip(S.YEARS, range(13)) if t not in dict(f[0])])
ok = [fit(p)[2] for p in f]
for n, p in zip(NAMES, f): print(f'  {n}: {len(p)} points, slope {fit(p)[0]:.1f} km a year, r2 {fit(p)[1]:.2f}, passes {fit(p)[2]}')
R = random.Random(int((sys.argv[5:] or [2624])[0])); T = int((sys.argv[4:] or [400000])[0]); k = [[0, 0] for _ in range(5)]; few = 0
for _ in range(T):
    h = R.sample(H, 26); p = fronts(h); o = [fit(q)[2] for q in p]; few += len(p[0]) < 5; o.append(o[0] and o[1])
    if any(o):
        v = main(h) >= real - 1e-9
        for c, a in zip(k, o): c[0] += a; c[1] += a and v
print(f'3. MAIN TEST, {real:.1f} km, {T} orders; an order is kept if its first 13 years pass the 2014 test')
for n, c, a in zip(NAMES + ['left out, and also farthest hit of each year'], k, ok + [ok[0] and ok[1]]):
    print(f'  {n}: kept {c[0]}, p = {(1 + c[1]) / (1 + c[0]):.4f}' + ('' if a else '   (the real years do not pass this reading)'))
print('  orders with fewer than 5 points when such years are left out:', few)
