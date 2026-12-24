"""Scores the real names (plan.md, sections 7 to 13 and 16). Usage: score.py CSV [XLSX of the paper]"""
import collections, sys
import numpy as np
import core
from core import A, B


def replication(rows, xlsx):
    ids = collections.Counter(r['IDN'] for r in rows)
    print(f"rows {len(rows)}, clan EC2 {sum(r['Clan'] == 'EC2' for r in rows)}")
    left = {k: v for k, v in ids.items() if v >= 200 and k not in ('0', '5151', '5560', '5586')}
    print('left after the program\'s removal rule', left, 'printed in the paper: 258 each')
    print('removed by hand', {k: ids[k] for k in ('0', '5151', '5560', '5586')})
    if xlsx:
        import openpyxl
        it = openpyxl.load_workbook(xlsx, read_only=True)['codas'].iter_rows(values_only=True)
        head = [str(h) for h in next(it)]
        paper = {int(r[head.index('codaNUM2018')]): dict(zip(head, r)) for r in it if r[0] is not None}
        num = ['Duration'] + ['ICI%d' % i for i in range(1, 10)]
        same = sum(r['num'] in paper and str(paper[r['num']]['IDN']) == r['IDN'] and
                   all(abs(float(paper[r['num']][c]) - float(r[c])) < 1e-9 for c in num) for r in rows)
        print(f'rows equal to the paper\'s own table in name, duration and intervals: {same} of {len(paper)}')


def test(rows, a, b, kind=None):
    """S, both p values and the table of blocks. kind='type': neighbours of the same coda type only."""
    two = core.pair_rows(rows, a, b)
    names, block = core.blocks_of(two)
    real = core.design(names, a)[0]
    X = np.array([core.vector(r['ici']) for r in two])
    day = np.array([r['day'] for r in two])
    allowed, use = None, np.ones(len(two), bool)
    if kind:
        t, w = np.array([r['CodaType'] for r in two]), real[block]
        allowed = t[:, None] == t[None, :]
        other = allowed & (day[:, None] != day[None, :])
        use = np.minimum((other & (w == 1)).sum(1), (other & (w == 0)).sum(1)) >= 5
    V = core.votes(X, day, block, len(names), allowed)
    s = core.scores(V, block, real, use)[0]
    p = []
    for inside in (False, True):
        null = core.scores(V, block, core.every(names, inside, a), use)
        null = null[~np.isnan(null)]
        p.append(((null >= s - core.EPS).mean(), len(null), null.mean()))
    return dict(two=two, names=names, block=block, real=real, X=X, day=day, V=V, use=use, s=s, p=p)


def show(r, a, b, table=True):
    ok = (r['V'] @ r['real'] > core.K / 2) == r['real'][r['block']]
    if table:
        for i, (w, d) in enumerate(r['names']):
            m = (r['block'] == i) & r['use']
            print(f'  {w} {d} {m.sum():4d} ' + (f'{ok[m].mean():.3f}' if m.any() else '  -  ')
                  + ('' if m.sum() >= core.MIN_BLOCK else '  not scored'))
    for w, v in ((a, 1), (b, 0)):
        m = (r['real'][r['block']] == v) & r['use']
        print(f'  {w}: {ok[m].sum()} of {m.sum()} codas right')
    for lab, (p, n, mean) in zip(('p', 'p_year'), r['p']):
        print(f'  S {r["s"]:.4f}  {lab} {p:.5f} over {n} arrangements (their mean S {mean:.3f})')


def count_rule(rows):
    """Prediction from the number of clicks alone."""
    two = core.pair_rows(rows)
    names, block = core.blocks_of(two)
    n = collections.Counter((r['IDN'], r['day'], r['nClicks']) for r in two)
    tot = collections.Counter((r['IDN'], r['nClicks']) for r in two)
    right = []
    for r in two:
        w, o = r['IDN'], B if r['IDN'] == A else A
        c = [tot[x, r['nClicks']] - n[x, r['day'], r['nClicks']] for x in (w, o)]
        right.append(.5 if c[0] == c[1] else float(c[0] > c[1]))
    right = np.array(right)
    share = [(w, right[block == i].mean()) for i, (w, _) in enumerate(names) if (block == i).sum() >= core.MIN_BLOCK]
    return np.mean([np.mean([v for w, v in share if w == x]) for x in (A, B)]), right.mean()


def main(path, xlsx=None):
    rows = core.read(path)
    replication(rows, xlsx)
    main_ = test(rows, A, B)
    n = np.bincount(main_['block'])
    assert sorted((w, d, int(k)) for (w, d), k in zip(main_['names'], n)) == sorted(core.BLOCKS), 'counts differ from the plan'
    print('\nPRIMARY: whole dates left out')
    show(main_, A, B)

    print('\nOne date dropped altogether')
    out = []
    for d in sorted({r['day'] for r in main_['two']}):
        r = test([x for x in rows if x['day'] != d], A, B)
        out.append((r['s'], d))
        print(f"  without {d}: S {r['s']:.4f}  p {r['p'][0][0]:.5f}  p_year {r['p'][1][0]:.5f}")
    print('  lowest', min(out), 'highest', max(out))

    s, share = count_rule(rows)
    print(f'\nCHECK 1, number of clicks alone: S_count {s:.4f}, share of codas right {share:.4f}')

    print('\nCHECK 2, neighbours of the same coda type only')
    r = test(rows, A, B, 'type')
    enough = True
    for w, v in ((A, 1), (B, 0)):
        codas = ((r['real'][r['block']] == v) & r['use']).sum()
        size = [((r['block'] == i) & r['use']).sum() for i in range(len(r['names'])) if r['real'][i] == v]
        good = sum(k >= core.MIN_BLOCK for k in size)
        types = collections.Counter(x['CodaType'] for x, u in zip(r['two'], r['use']) if u and x['IDN'] == w)
        print(f'  {w}: {codas} codas, {good} blocks, {dict(types)}')
        enough &= codas >= 40 and good >= 4
    if enough:
        show(r, A, B)
    else:
        print('  ABSTAIN: too few codas or blocks')

    print('\nCHECK 3, pairs with the whale removed by hand')
    for a, b in ((A, B), ('5560', A), ('5560', B)):
        r = test(rows, a, b)
        print(f"  {a} and {b}: {len(r['two'])} codas, {len(set(r['day']))} dates, "
              f"S {r['s']:.4f}  p {r['p'][0][0]:.7f} ({r['p'][0][1]})  p_year {r['p'][1][0]:.7f} ({r['p'][1][1]})")

    print('\nCHECK 4, size of the leak (share of codas right)')
    y = main_['real'][main_['block']]
    rnd = []
    for seed in range(20):
        fold = np.random.default_rng(seed).permutation(len(y)) % 10
        V = core.votes(main_['X'], fold, main_['block'], len(main_['names']))
        rnd.append(((V @ main_['real'] > core.K / 2) == y).mean())
    print(f"  random split {np.mean(rnd):.4f}, whole dates left out {((main_['V'] @ main_['real'] > core.K / 2) == y).mean():.4f}")


if __name__ == '__main__':
    main(*sys.argv[1:])
