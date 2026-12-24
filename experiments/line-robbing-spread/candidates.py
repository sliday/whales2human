"""The five measures compared before the plan, on made-up maps and (AFTER the score) on the real years.
python3 -I candidates.py S1.docx station_rows.csv REPORT_DIR [maps] [seed]     two to three minutes
The comparison before the plan used a scratch program that was not kept in the repository. This one repeats it with spread.py."""
import importlib.util, os, random, sys
sp = importlib.util.spec_from_file_location('spread', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'spread.py'))
S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S); mean = S.mean
NAMES = ('A 2011-2023 minus 1999-2010', 'B slope over 1999-2023', 'C 2011-2023 minus 1999-2004 (chosen)', 'D slope to 2010, then flat',
         'E share of hits beyond 400 km, 2011-2023 minus 1999-2010')


def five(M, H):
    d = M.away(H[0]); h = [[d[s] for s in q if s in S.COMMON] for q in H[1:]]; m = [mean(q) for q in h]; far = [mean([v > 400 for v in q]) for q in h]
    return (mean(m[12:]) - mean(m[:12]), S.line(range(25), m)[0], mean(m[12:]) - mean(m[:6]), S.line([min(t, 11) for t in range(25)], m)[0], mean(far[12:]) - mean(far[:12]))


def p5(M, H, R, need):
    a = five(M, H); null, _ = S.shuffled(M, H, R, lambda q: five(M, q), need, 10 ** 7)
    return a, [S.p_of(a[i] - 1e-9, [n[i] for n in null]) for i in range(5)]


pos, _, present, flag, _ = S.load(sys.argv[1:4]); n = int((sys.argv[4:] or [200])[0]); R = random.Random(int((sys.argv[5:] or [11])[0]))
M = S.Map(pos); H = [sorted(flag[y] & present[y] & set(S.GULF)) for y in S.YEARS]; W = S.Worlds(M, H, R)
for i, name in enumerate(NAMES): print(name)
print(f'share of {n} made-up maps with p <= .015 and, in brackets, p <= .05; only maps that pass the 2014 test; 199 shuffles each')
for name, mk in (('no spread, fixed map', W.fixed), ('no spread, more clumped', lambda: W.fixed(2)), ('no spread, wanders, keeps 0.85', lambda: W.wander(.85)),
                 ('spread 81.3 km a year', lambda: W.spread(81.3, 150, 60)), ('the same, blurred edge', lambda: W.spread(81.3, 150, 120)), ('spread 120 km a year', lambda: W.spread(120, 100, 60))):
    got = []
    while len(got) < n:
        h = mk()
        if S.published(M, h[:13])[2]: got.append(p5(M, h, R, 199)[1])
    print(f'  {name}: ' + '  '.join(f'{"ABCDE"[i]} {mean([g[i] <= .015 for g in got]):.2f} ({mean([g[i] <= .05 for g in got]):.2f})' for i in range(5)), flush=True)
a, p = p5(M, H, R, 20000); print('AFTER THE SCORE, the real order, 20,000 shuffles')
for x, q, name in zip(a, p, NAMES): print(f'  {name}: {x:.2f}, p = {q:.4f}')
