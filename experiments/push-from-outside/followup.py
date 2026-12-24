"""Two questions the review left open. Chosen after the score and after the review, so they decide nothing.

python3 -I followup.py CSV_DIR
1. Does the response wear off? With the paper's own measure: whistles in seconds 0-4 minus the five seconds before, raw counts.
   Then the straight-line slope over pings 2 to 24 of each group, by this measure and by the planned one, with and without sound.
2. Does the change of recorder during the trial matter? Keep only pings heard on the recorder used just before the trial.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check import QUIET, SONAR, excess, load, mean, sd, test, train, tval

BLOCKS = [(0, 1), (1, 6), (6, 12), (12, 18), (18, 24)]


def slope(pairs):
    mx, my = mean([a for a, _ in pairs]), mean([b for _, b in pairs])
    return sum((a - mx) * (b - my) for a, b in pairs) / sum((a - mx) ** 2 for a, _ in pairs)


def main():
    data = {n: load(sys.argv[1], n) for n in SONAR + QUIET}
    pre = {n: [a for a in d[0][:600] if a is not None] for n, d in data.items()}
    keep = [n for n in data if sum(pre[n]) >= 100]
    z = {n: [None if a is None else a / sd(pre[n], 0) for a in data[n][0]] for n in keep}
    S, C = {n: z[n] for n in SONAR if n in z}, {n: z[n] for n in QUIET if n in z}
    grid = [600 + 25 * i for i in range(24)]

    print('1. WHISTLES IN THE 5 s AFTER A PING BEGINS MINUS THE 5 s BEFORE, per second')
    print('   group     ', ' '.join(f'{f"{a + 1}-{b}":>7}' for a, b in BLOCKS))
    rows = {}
    for n in S:
        x = data[n][0]
        d = [mean(x[t:t + 5]) - mean(x[t - 5:t]) if None not in x[t - 5:t + 5] else None for t in grid]
        rows[n] = [mean([v for v in d[a:b] if v is not None]) for a, b in BLOCKS]
        print(f'   {n}   ', ' '.join(f'{v:+7.2f}' for v in rows[n]))
    for label, names in (('all 8', list(rows)), ('first > 1', [n for n in rows if rows[n][0] > 1])):
        cols = [[rows[n][k] for n in names] for k in range(len(BLOCKS))]
        print(f'   {label:10}', ' '.join(f'{mean(c):+7.2f}' for c in cols), '| t', ' '.join(f'{tval(c):+.2f}' for c in cols), f'| {len(names)} groups')

    m = train([x[:600] for x in S.values()] + list(C.values()))
    print('   change over pings 2 to 24 (slope times 22), SD units, mean over groups (t; groups falling)')
    for label, group in (('sonar', S), ('no sound', C)):
        raw = [slope([(i, mean(x[t:t + 5]) - mean(x[t - 5:t])) for i, t in enumerate(grid) if i and None not in x[t - 5:t + 5]]) * 22 for x in group.values()]
        plan = [slope([(i, e[0][0]) for i, t in enumerate(grid) if i and (e := excess(x, [t], m))]) * 22 for x in group.values()]
        for name, v in (("paper's measure", raw), ('planned burst', plan)):
            print(f'   {label:8} {name:15} {mean(v):+.2f} (t {tval(v):+.2f}; {sum(a < 0 for a in v)} of {len(v)}), 2.365 needed')

    print('2. ONLY PINGS ON THE RECORDER USED JUST BEFORE THE TRIAL')
    same = {n: [t for t in grid if len(set(data[n][2][599:t + 15])) == 1] for n in S}
    print('   pings kept:', {n: len(v) for n, v in same.items()})
    test('   planned test', S, same, m)


main()
