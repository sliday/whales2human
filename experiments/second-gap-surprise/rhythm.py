"""H03. Does conditional surprise predict a change in opening rhythm?"""
import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from math import log
from pathlib import Path
from statistics import mean
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import surprise as h2


def valid(b):
    return len(b.gaps) >= 2 and all(15_000 <= v <= 600_000 for v in b.gaps[:2])


def change(b, c):
    """Compare gap ratios with integer products, including the exact 5/4 boundary."""
    x = b.gaps[1] * c.gaps[0]
    y = c.gaps[1] * b.gaps[0]
    return int(4 * max(x, y) >= 5 * min(x, y)), abs(log(y / x))


def history(f):
    last = f.prior[-1]
    u, v = last.gaps[:2]
    prev = f.prior[0]
    missing = len(f.prior) < 2 or not valid(prev) or prev.t >= f.a.start
    delta = 0. if missing else change(prev, last)[1]
    return (log((u + v) / h2.SEC), log(v / u), abs(log(v / u)), delta, int(missing))


def collision(b, seq):
    return any(abs(x - y) <= h2.TOL for c in seq if c.row != b.row
               for x in b.marks[:3] for y in c.marks)


@dataclass(frozen=True)
class Event:
    case: h2.Case
    past: tuple
    switch: int
    delta: float
    overlap: bool

    @property
    def tag(self):
        return self.case.tag

    def features(self, level):
        return self.past + self.case.f.features(level)


def screen(cases, calls):
    by_rec = h2.group(calls, lambda c: c.rec)
    rows = []
    counts = {'development': Counter(), 'later': Counter()}
    for c in cases:
        f = c.f
        last = f.prior[-1]
        count = counts['development' if c.tag in h2.DEV else 'later']
        if not valid(last):
            count['invalid prior'] += 1
        elif last.t >= f.a.start:
            count['late prior'] += 1
        elif not valid(c.target):
            count['invalid next'] += 1
        else:
            count['included'] += 1
            overlap = any(collision(b, by_rec[f.a.rec]) for b in (last, c.target))
            rows.append(Event(c, history(f), *change(last, c.target), overlap))
    print('H03 screening', counts)
    return rows


def fit(rows, level, continuous=False):
    return h2.ridge([r.features(level) for r in rows],
                    [r.delta if continuous else r.switch for r in rows])


def clip(p):
    return min(1., max(0., p))


@dataclass(frozen=True)
class Score:
    event: Event
    pred: tuple
    continuous: tuple
    rotated: float | None

    @property
    def case(self):
        return self.event.case

    @property
    def loss(self):
        return tuple((p - self.event.switch)**2 for p in self.pred)


def score(rows, tags):
    scores = []
    for tag in tags:
        test = [r for r in rows if r.tag == tag]
        if not test:
            continue
        train = h2.training(rows, tag)
        frequency = mean(r.switch for r in train)
        models = [fit(train, k)[0] for k in range(1, 5)]
        continuous = [fit(train, k, True)[0] for k in (3, 4)]
        for block in h2.group(test, lambda r: (r.case.f.a.rec, r.case.f.a.role)).values():
            movable = len({r.case.f.bits for r in block}) > 1
            for r in block:
                pred = (frequency,) + tuple(clip(fn(r.features(k)))
                                            for k, fn in enumerate(models, 1))
                cont = tuple(fn(r.features(k)) for k, fn in enumerate(continuous, 3))
                rotated = None
                if movable:
                    # Every other bit score visits this case once under all nonzero shifts.
                    base = r.features(3)
                    rotated = mean((clip(models[-1](base + (d.case.f.bits,))) - r.switch)**2
                                   for d in block if d is not r)
                scores.append(Score(r, pred, cont, rotated))
    return scores


def losses(scores):
    return [h2.avg(scores, lambda s: s.loss[i]) for i in range(5)]


def gain(ls):
    return ls[3] - ls[4]


def summary(label, scores):
    if not scores:
        print(label, 'empty')
        return
    ls = losses(scores)
    print(label, 'n', len(scores), 'switches', sum(s.event.switch for s in scores),
          'dates', len({s.case.tag for s in scores}), 'Brier', h2.fmt(ls),
          'gain', round(gain(ls), 7), 'gain %', round(100 * gain(ls) / ls[3], 5)
          if ls[3] else 'undefined')


def report(label, scores):
    print(label, 'frequency / pace+history / raw / marginal / conditional')
    by_date = h2.group(scores, lambda s: s.case.tag)
    gains = []
    for tag, block in by_date.items():
        summary(tag, block)
        gains.append(gain(losses(block)))
    summary(label, scores)
    if len(gains) > 1:
        drops = [(sum(gains) - g) / (len(gains) - 1) for g in gains]
        print('improved dates', sum(g > 0 for g in gains), '/', len(gains),
              'deletion gain range', h2.fmt([min(drops), max(drops)]))
    movable = [s for s in scores if s.rotated is not None]
    if movable:
        print('movable', len(movable), 'dates', len({s.case.tag for s in movable}),
              'aligned vs rotations', h2.fmt([h2.avg(movable, lambda s: s.loss[4]),
                                               h2.avg(movable, lambda s: s.rotated)]))
    for key, keep in [('lead>300ms', lambda s: s.case.seconds > .3),
                      ('concordant', lambda s: s.case.agree),
                      ('B collision', lambda s: s.event.overlap),
                      ('no B collision', lambda s: not s.event.overlap)]:
        summary(key, [s for s in scores if keep(s)])
    if scores:
        print('absolute log change, mean and two MSEs', h2.fmt([
            h2.avg(scores, lambda s: s.event.delta),
            *(h2.avg(scores, lambda s: (s.continuous[i] - s.event.delta)**2) for i in (0, 1))]))


def save(path, scores):
    with path.open('w', newline='') as stream:
        out = csv.writer(stream)
        out.writerow(['tag', 'rec', 'role', 'B_before', 'B_last', 'A', 'B_next', 'lead_s',
                      'agree', 'marginal_bits', 'bits', 'collision', 'switch', 'change',
                      'frequency', 'pace', 'raw', 'marginal', 'conditional',
                      'change_marginal', 'change_conditional', 'rotation_loss'])
        for s in scores:
            c, f = s.case, s.case.f
            out.writerow([c.tag, f.a.rec, f.a.role, f.prior[0].row if len(f.prior)==2 else '',
                          f.prior[-1].row, f.a.row, c.target.row, c.seconds, int(c.agree),
                          f.extra[0], f.bits, int(s.event.overlap), s.event.switch, s.event.delta,
                          *s.pred, *s.continuous, s.rotated])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path)
    parser.add_argument('--cases', type=Path)
    args = parser.parse_args()
    retag, original = [h2.read(args.inputs / name) for name in h2.HASH]
    inherited = h2.select(retag, original)
    if len(inherited) != 186:
        raise ValueError('H02 selection changed')
    rows = screen(inherited, retag)
    dev = [r for r in rows if r.tag in h2.DEV]
    largest = Counter(r.tag for r in dev).most_common(1)[0][0]
    reduced = [r for r in rows if r.tag != largest]
    print('development slope per bit', fit(dev, 4)[1], 'without', largest,
          fit([r for r in dev if r.tag != largest], 4)[1])
    scores = []
    for label, tags in [('development', h2.DEV), ('later', h2.TEST)]:
        panel = score(rows, tags)
        scores.extend(panel)
        report(label, panel)
        summary('refit without ' + largest, score(reduced, tags))
    if args.cases:
        save(args.cases, scores)
    print('S01 recount')
    recount = screen(h2.select(original, retag), original)
    for label, tags in [('development', h2.DEV), ('later', h2.TEST)]:
        summary('S01 ' + label, score(recount, tags))


if __name__ == '__main__':
    main()
