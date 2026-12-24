"""Checks without a vote, fixed before the score. python3 -I checks.py CLALL TAGS dev|score"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score import *

SQUARE = ['z0', 'zw', 'v', 'v2', 'prev']
LEVEL = ['z0', 'zw', 'v', 'v2', 'prev', 'mprev']

if __name__ == '__main__':
    clall, tags, mode = sys.argv[1:4]; place, S = read(clall, tags)
    dev, early = rows(place, S, 'dev'), rows(place, S, 'dev', win=120., late=60.)
    for n in (['dev'] if mode == 'dev' else SIDES[1:] + SEAS):
        R, E = rows(place, S, n), rows(place, S, n, win=120., late=60.); D = sorted({r['date'] for r in R}); print(n)
        for r in R:
            for c in SQUARE: r[c + '_2'] = r[c] ** 2 / 1000
            r['zv'] = r['zw'] * r['v2'] / 100
        frozen = lambda Q, T: gain(Q, mat(Q, BASE) @ fit(T, BASE), mat(Q, BASE + ['d_beat']) @ fit(T, BASE + ['d_beat']))
        if n == 'dev': frozen = lambda Q, T: gain(Q, lodo(Q, BASE), lodo(Q, BASE + ['d_beat']))
        show('1 beat of the previous dive', within(R, 'stale')); show('  own beat, previous one known', within(R, 'beat', INNER + ['stale']))
        show('2 curved terms known', within(R, 'beat', INNER + [c + '_2' for c in SQUARE] + ['zv']))
        Q = [r for r in R if not r['last']]
        show('3 last run of a record left out', frozen(Q, dev)); show('  within whale', within(Q))
        if len(D) > 2:
            L = [within([r for r in R if r['date'] != q]) for q in D]
            print('  4 one date left out                slope %.0f to %.0f, largest p %.4f' % (min(q['slope'] for q in L), max(q['slope'] for q in L), max(q['p'] for q in L)))
        show('5 one minute earlier', frozen(E, early)); show('  within whale', within(E))
        if len(D) > 7:
            show('6 same sea, levels', gain(R, lodo(R, LEVEL, 'y'), lodo(R, LEVEL + ['beat'], 'y'), 'y'))
            show('7 same sea, no earlier dives', gain(R, lodo(R, LEVEL[:4], 'y'), lodo(R, LEVEL[:4] + ['beat'], 'y'), 'y'))
