"""Post hoc checks for #2589. Same two pinned inputs and leave-date-out rule."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import median, mean
import sys
import openpyxl


def read_files(photos, book):
    assert sha256(photos.read_bytes()).hexdigest() == 'edee5098c567f9d4d506df1621d8e209a55917fe652222d803027cff1500a774'
    assert sha256(book.read_bytes()).hexdigest() == '8e54f3e28d422e004c0f9be8ede57bc4be7744584ef63f45cf6561229749927e'
    keys = {}
    for line in photos.read_text().splitlines()[2:41]:
        unit, name, day, file = [s.strip() for s in line.split('|')[1:5]]
        keys[unit, file] = (name, day)
    assert len(keys) == 39
    rows = defaultdict(list)
    wb = openpyxl.load_workbook(book, read_only=True, data_only=True)
    for ws in wb:
        for year, kind, _, file, t, *x in ws.iter_rows(min_row=2, max_col=8, values_only=True):
            k = (ws.title, str(file).strip())
            if year in (2015, 2016) and str(kind).startswith('1') and k in keys:
                rows[k].append((float(t), x))
    wb.close()

    def valid(y):
        return isinstance(y, (float, int)) and y > 0

    panels = {'planned': defaultdict(list), 'phase': defaultdict(list)}
    missing = also_invalid = 0
    for k, (name, day) in keys.items():
        first = [x for t, x in sorted(rows[k], key=lambda z: z[0])[:5]]
        assert len(first) == 5 and all(valid(x[0]) for x in first)
        phase = [Decimal(str(x[0])) for x in first]
        item = (name, day, phase[0], median(phase))
        panels['phase'][k[0]].append(item)
        if all(valid(y) for x in first for y in x):
            panels['planned'][k[0]].append(item)
        else:
            assert all(x[1] is None for x in first)
            missing += 1
            also_invalid += any(not valid(x[2]) for x in first)
    print('Five valid phase values:', len(keys), 'empty cepstrum:', missing,
          'of these also invalid autocorrelation:', also_invalid)
    return panels


def predictions(units, rng=None):
    for unit, files in units.items():
        names = [f[0] for f in files]
        if rng is not None:
            rng.shuffle(names)
        grouped = defaultdict(list)
        for who, (_, day, one, five) in zip(names, files):
            grouped[who, day].append(five)
        centers = [(who, day, median(vals)) for (who, day), vals in grouped.items()]
        for who, (_, day, one, five) in zip(names, files):
            ref = defaultdict(list)
            for w, d, x in centers:
                if d != day:
                    ref[w].append(x)
            if who not in ref or len(ref) < 2:
                continue
            gallery = {w: median(xs) for w, xs in ref.items()}

            def nearest(x):
                distances = {w: abs(v - x) for w, v in gallery.items()}
                winners = [w for w, v in distances.items() if v == min(distances.values())]
                return Fraction(int(who in winners), len(winners))

            yield unit, day, nearest(one), nearest(five), Fraction(1, len(ref))


def daily_scores(pred):
    groups = defaultdict(list)
    for _, day, *scores in pred:
        groups[day].append(scores)
    return [tuple(map(mean, zip(*group))) for group in groups.values()]


def check(label, units):
    pred = list(predictions(units))
    days = daily_scores(pred)
    print(label, 'usable', sum(map(len, units.values())), 'scored', len(pred), 'dates', len(days))
    print('sheet scored credit1 credit5 expected')
    for s in sorted(units):
        z = [row[2:] for row in pred if row[0] == s]
        print(s, len(z), *(str(sum(c)) for c in zip(*z)))
    observed, five, guess = map(mean, zip(*days))
    print('date means (one, five, guess)', *[round(float(x), 6) for x in (observed, five, guess)])
    gains = [one - g for one, _, g in days]
    loo = [(sum(gains) - g) / (len(gains) - 1) for g in gains]
    print('omit one test date, gain range', round(float(min(loo)), 6), round(float(max(loo)), 6))

    rng = Random(2589)
    n = 9999
    raw = adjusted = 0
    sizes = []
    for _ in range(n):
        draws = list(predictions(units, rng))
        sizes.append(len(draws))
        assert draws
        x, _, y = map(mean, zip(*daily_scores(draws)))
        raw += x >= observed
        adjusted += x - y >= observed - guess
    print('shuffles', n, 'scored range', min(sizes), max(sizes))
    print('one-click score >= observed', raw, 'p', (1 + raw) / (n + 1))
    print('gain over guess >= observed', adjusted, 'p', (1 + adjusted) / (n + 1))


if __name__ == '__main__':
    for label, panel in read_files(*map(Path, sys.argv[1:])).items():
        check(label, panel)
