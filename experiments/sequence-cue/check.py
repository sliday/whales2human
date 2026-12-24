"""Reconstruct six-train and optional pooled windows with decimal clocks and refit via augmented least squares."""
from collections import Counter, defaultdict
from datetime import date
from decimal import Decimal as D
from math import log, sqrt
from pathlib import Path
import csv
import hashlib
import sys
import numpy as np
import xlrd

if len(sys.argv) not in (3, 4):
    raise SystemExit('usage: check.py DATA OUTPUT [REMOTE_ROOT]')
root, output = map(Path, sys.argv[1:3])
remote = Path(sys.argv[3]) if len(sys.argv) == 4 else None
exp = Path(__file__).resolve().parents[1]
sheets = {name: digest for digest, name in
          (s.split() for s in (exp/'inputs.sha256').read_text().splitlines() if s.strip())
          if name.startswith('S04/') and name.endswith('.xls')}
if len(sheets) != 27:
    raise ValueError('Expected the 27 launch worksheets')
pins = {'roles.csv': '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
        'dialogues.csv': '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2'}


def verify_inputs(folder, hashes):
    for name, expected in hashes.items():
        digest = hashlib.sha256((folder/name).read_bytes()).hexdigest()
        if digest != expected:
            raise ValueError(f'SHA-256 mismatch for {name}: {digest}')
        print('verified SHA-256', name, digest)


verify_inputs(root, {**pins, **sheets})
if remote:
    files = {name: digest for digest, name in
             (s.split() for s in (exp/'paired-opening.sha256').read_text().splitlines() if s.strip())
             if name.startswith('Remote/') and name.endswith('.xls')}
    if len(files) != 33:
        raise ValueError('Expected 33 remote sheets')
    verify_inputs(remote, files)


def read(path):
    with path.open(encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def shape(n, gaps):
    if not 3 <= n <= 41 or n != len(gaps)+1 or min(gaps) <= 0:
        return None
    return np.array([log(n), log(sum(gaps)/(n-1)), log(gaps[-1]*(n-2)/sum(gaps[:-1]))])


dates = {'sw'+v[5:]: date.fromisoformat(r['date']) for r in read(exp.parent/'tools/encounters.csv')
         for v in r['views'].split() if v.startswith('S19A:')}
parts = [(D(r['TsTo']), r['REC'][6:9]) for r in read(root/'dialogues.csv')
         if r['REC'].startswith('sw061b')]
blocks = defaultdict(list)
for i, r in enumerate(read(root/'roles.csv'), 2):
    role = int(r['Whale'])
    if role not in (1, 2):
        continue
    tag, rec, t = r['Tag'], r['REC'], D(r['TsTo'])
    if rec == 'sw061b00':
        part, = {v for u, v in parts if abs(u-t) <= D('.0001')}
        rec += '_'+part
    n = int(r['nClicks'])
    gaps = [D(r['ICI'+str(j)]) for j in range(1, n)] if 3 <= n <= 41 else []
    blocks[dates[tag], tag, rec].append((t, i, role, t+sum(gaps), shape(n, gaps)))

for name in sheets:
    path = root/name
    sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
    if not set(sh.col_values(1)[1:]) <= {0, 1}:
        continue
    dt = date(2018, 5, 23 if path.stem.startswith('sw143') else 20)
    for j in range(1, sh.nrows):
        train = sorted(D(str(x)) for x in sh.row_values(j)[4:] if x != '')
        if train:
            gaps = [b-a for a, b in zip(train, train[1:])]
            h = shape(len(train), gaps) if sh.cell_value(j, 0) == len(train) else None
            blocks[dt, path.stem, ''].append((train[0], j+1, 2-int(sh.cell_value(j, 1)), train[-1], h))

cases = []
for (day, tag, rec), records in sorted(blocks.items()):
    events = sorted(records)
    for t, i, role, end, target in events:
        if role != 1:
            continue
        streams = [[v for v in events if v[2] == r and t-30 <= v[0] < t] for r in (1, 2)]
        history = streams[0][-2:] + streams[1][-3:]
        if len(history) != 5 or any(v[4] is None or v[3] >= t for v in history):
            continue
        if t-history[-1][3] < D('.1') or target is None:
            continue
        first, last, a, b, c = [v[4] for v in history]
        time = [float(t-v[0]) for v in history]
        recent = [sum(v[0] >= t-10 for v in group) for group in streams]
        x = np.r_[first, last, c, time, recent, float(t-history[-1][3])]
        pair, diff = (a+b)/2, b-a
        cases.append((day, tag, i, target[2], np.r_[x, pair, abs(diff), diff, diff*(c-pair)]))


def predict(x, y, weights, test):
    mu = np.average(x, axis=0, weights=weights)
    sd = np.sqrt(np.average((x-mu)**2, axis=0, weights=weights))
    sd[sd < 1e-10] = 1
    design = np.column_stack([np.ones(len(x)), (x-mu)/sd])
    matrix = np.vstack([design*np.sqrt(weights[:, None]), sqrt(.5)*np.eye(len(mu)+1)[1:]])
    rhs = np.r_[y*np.sqrt(weights), np.zeros(len(mu))]
    beta = np.linalg.lstsq(matrix, rhs, rcond=None)[0]
    return beta[0] + ((test-mu)/sd)@beta[1:]


def verify_cases(rows, pooled=False):
    token = 'pooled' if pooled else 'case'
    found = {}
    for line in output.read_text().splitlines():
        if line.startswith(token+' '):
            _, d, label, num, *vals = line.split()
            key = date.max if d == 'undated' else date.fromisoformat(d), label, int(num)
            if key in found:
                raise ValueError(f'Duplicate {key}')
            found[key] = np.array(vals, dtype=float)
    expected = {r[:3] for r in rows}
    if not expected or expected != found.keys():
        raise ValueError(f'Expected {len(expected)}, got {len(found)}. Examples: {sorted(expected ^ found.keys())[:6]}')

    for d in sorted({r[0] for r in rows}):
        train = [r for r in rows if r[0].year < 2018 and abs((d-r[0]).days) > 1]
        test = [r for r in rows if r[0] == d]
        counts = Counter(r[0] for r in train)
        w = np.array([1/counts[r[0]] for r in train])
        x, y = np.stack([r[4] for r in train]), np.array([r[3] for r in train])
        u, v = np.stack([r[4] for r in test]), np.array([r[3] for r in test])
        size = 8 if pooled else 17
        reverse = u.copy()
        reverse[:, size+6:] *= -1
        preds = [predict(x[:, :size+m], y, w, a[:, :size+m]) for a, m in
                 [(u, 0), (u, 6), (u, 9), (u, 12), (reverse, 9)]]
        if pooled:
            preds.append(u[:, 2])
        else:
            reduced = [0, 1, 2, 3, 4, 5] + list(range(9, 17))
            preds.extend([predict(x, y, w, reverse), u[:, 5], np.full(len(v), np.average(y, weights=w)),
                          predict(x[:, reduced], y, w, u[:, reduced])])
        np.testing.assert_allclose(np.stack([found[r[:3]] for r in test]), np.column_stack([v, *preds]),
                                   atol=1e-8, rtol=0, err_msg=str(d))
        print('verified', token, d if d != date.max else 'undated', len(v), 'MAE',
              *np.mean(abs(np.column_stack(preds)-v[:, None]), axis=0))


verify_cases(cases)
if remote:
    # Date assignment from remote-shortage-checks.md. date.max is an undated sentinel.
    days = {'CETI22-027': date(2022, 7, 9)}
    for number, day in [(70, 1), (86, 2), (104, 3), (109, 4), (116, 4), (157, 7),
                        (184, 10), (192, 10), (205, 13), (221, 13), (225, 13), (232, 15)]:
        days[f'CETI23-{number:03d}'] = date(2023, 3, day)
    for name in files:
        path = remote/name
        sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
        for j in range(sh.nrows):
            train = [D(str(t)) for t in sh.row_values(j) if t != '']
            if len(train) < 2:
                continue
            h = shape(len(train), [b-a for a, b in zip(train, train[1:])])
            key = days.get(path.stem, date.max), path.stem, ''
            blocks[key].append((train[0], j+1, None, train[-1], h))
    pooled = []
    for (dt, tag, rec), records in blocks.items():
        events = sorted(records)
        for t, i, _, _, target in events:
            recent = [r for r in events if t-30 <= r[0] < t]
            prior = recent[-3:]
            if len(prior) < 3 or any(r[4] is None or r[3] >= t for r in prior):
                continue
            lag = t-prior[-1][3]
            if lag < D('.1') or target is None:
                continue
            a, b, c = [r[4] for r in prior]
            pair, diff = (a+b)/2, b-a
            x = np.r_[c, [float(t-r[0]) for r in prior], sum(r[0] >= t-10 for r in recent), float(lag)]
            pooled.append((dt, tag, i, target[2], np.r_[x, pair, abs(diff), diff, diff*(c-pair)]))
    verify_cases(pooled, pooled=True)
