"""Exploratory T-89 past-only exposure-rate positive control.

python3 -I experiments/positive_rate.py CSV [--episodes]
Per-episode TSV goes to stdout with --episodes; summaries go to stderr.
"""
import csv
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import product
from math import sqrt
from pathlib import Path
import random
import sys

SHA = 'a799d02b8ef790b66005969f33911f926817a714216d50e3bd691a710e8e6797'
EXPOSURES = ('SON 05', 'MFAS', 'LFAS', 'LFAS-DS', 'Killer whale sound PB')
CONTROLS = ('Control approach', 'Noise control PB')
LABELS = set(EXPOSURES + CONTROLS)


@dataclass(frozen=True)
class Row:
    line: int
    tag: str
    time: int
    buzz: int
    state: str
    label: str


@dataclass
class Episode:
    tag: str
    line: int
    label: str
    start: int
    rows: tuple
    stratum: str = ''
    baseline_n: int = 0
    baseline_b: int = 0
    observed: int = 0
    expected: Fraction = Fraction(0)
    exclusion: str = ''

    @property
    def minutes(self):
        return len(self.rows)

    def tsv(self):
        return '\t'.join(map(str, [self.tag, self.line, self.label, self.start, self.stratum,
                                    self.minutes, self.baseline_n, self.baseline_b, self.observed,
                                    f'{float(self.expected):.12f}', self.exclusion]))


def load(path):
    path = Path(path)
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError('Unexpected S23 checksum')
    tags = defaultdict(list)
    with path.open(newline='', encoding='utf-8') as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            tags[r['tagid']].append(Row(line, r['tagid'], round(float(r['sfromtot'])),
                                        int(r['buzz']), r['state'], r['experiment']))
    for rows in tags.values():
        rows.sort(key=lambda r: (r.time, r.line))
    return dict(tags)


def activity(rows):
    return str(sum(r.buzz for r in rows)) if sum(r.buzz for r in rows) < 2 else '2+'


def complete(rows):
    return len(rows) == 6 and all(b.time-a.time == 60 for a, b in zip(rows, rows[1:]))


def reference(rows, start, stratum, mode, state=None):
    selected = []
    for i, row in enumerate(rows):
        if row.time >= start or row.label != 'Baseline' or i < 5:
            continue
        if mode == 'local' and row.time < start-7200:
            continue
        history = rows[i-5:i+1]
        if not complete(history) or activity(history[:-1]) != stratum:
            continue
        if mode == 'state' and history[-2].state != state:
            continue
        selected.append(row)
    return selected


def build_episodes(tags, mode='primary'):
    out = []
    for tag, rows in tags.items():
        i = 0
        while i < len(rows):
            j = i+1
            while j < len(rows) and rows[j].label == rows[i].label:
                j += 1
            block = tuple(rows[i:j])
            if block[0].label in LABELS:
                ep = Episode(tag, block[0].line, block[0].label, block[0].time, block,
                             observed=sum(r.buzz for r in block))
                if i == 0:
                    ep.exclusion = 'unobservable_start'
                elif any(b.time-a.time != 60 for a, b in zip(block, block[1:])):
                    ep.exclusion = 'gap_in_episode'
                elif i < 5 or not complete(rows[i-5:i+1]):
                    ep.exclusion = 'incomplete_prior'
                else:
                    ep.stratum = activity(rows[i-5:i])
                    state = rows[i-1].state
                    base = reference(rows[:i], ep.start, ep.stratum, mode, state)
                    ep.baseline_n = len(base)
                    ep.baseline_b = sum(r.buzz for r in base)
                    if ep.baseline_n < 20:
                        ep.exclusion = 'baseline<20'
                    else:
                        ep.expected = ep.minutes*Fraction(ep.baseline_b+1, ep.baseline_n+2)
                out.append(ep)
            i = j
    return sorted(out, key=lambda e: (e.tag, e.start, e.line))


def coverage_ceiling(tags, episodes):
    starts = [e for e in episodes if e.label in EXPOSURES and e.exclusion != 'unobservable_start']
    supported = {tag for tag, rows in tags.items() if any(r.label == 'Baseline' for r in rows)}
    possible = sum(e.tag in supported for e in starts)
    return len(starts), possible, len(starts)-possible


def quantile(values, q):
    values = sorted(values)
    position = (len(values)-1)*q
    low = int(position)
    high = min(low+1, len(values)-1)
    return values[low]+(values[high]-values[low])*(position-low)


def score(episodes, labels, bootstrap=True):
    selected = [e for e in episodes if e.label in labels and not e.exclusion]
    by_tag = defaultdict(list)
    for ep in selected:
        by_tag[ep.tag].append(ep)
    tags = sorted(by_tag)
    totals = {tag: (sum(e.observed for e in by_tag[tag]),
                    sum((e.expected for e in by_tag[tag]), Fraction(0))) for tag in tags}
    observed = sum(v[0] for v in totals.values())
    expected = sum((v[1] for v in totals.values()), Fraction(0))
    z = [(o-e)/sqrt(float(e)) for o, e in totals.values()]
    observed_z = sum(z)
    if len(z) <= 20:
        assignments = product((-1, 1), repeat=len(z))
        tails = [sum(sign*x for sign, x in zip(signs, z)) for signs in assignments]
    else:
        rng = random.Random(0)
        tails = [sum(rng.choice((-1, 1))*x for x in z) for _ in range(100000)]
    p = sum(t <= observed_z+1e-12 for t in tails)/len(tails) if tails else float('nan')
    interval = (float('nan'), float('nan'))
    if bootstrap and tags:
        rng = random.Random(0)
        ratios = []
        for _ in range(10000):
            sample = [rng.choice(tags) for _ in tags]
            o = sum(totals[tag][0] for tag in sample)
            e = sum((totals[tag][1] for tag in sample), Fraction(0))
            ratios.append(float(o/e))
        interval = quantile(ratios, .025), quantile(ratios, .975)
    omissions = []
    for omitted in tags:
        o = observed-totals[omitted][0]
        e = expected-totals[omitted][1]
        omissions.append((omitted, float(o/e) if e else float('inf')))
    return {'episodes': selected, 'tags': tags, 'periods': len(selected), 'O': observed, 'E': expected,
            'ratio': float(observed/expected) if expected else float('nan'), 'p': p,
            'interval': interval, 'omissions': omissions, 'totals': totals}


def verdict(exposure, control):
    covered = exposure['periods'] >= 20 and len(exposure['tags']) >= 6
    effect = exposure['ratio'] <= 2/3 and exposure['p'] < .05
    precise = exposure['interval'][1] < 1
    robust = bool(exposure['omissions']) and len(exposure['omissions']) > 1 and all(
        ratio < 1 for _, ratio in exposure['omissions'])
    control_pass = control['ratio'] <= 2/3 and control['p'] < .05
    if effect and precise and robust and control_pass:
        return 'CONFOUNDED'
    if not covered:
        return 'INCONCLUSIVE_FOR_COVERAGE'
    if effect and precise and robust:
        return 'PASS'
    return 'NOT_SENSITIVE_ENOUGH'


def report_score(name, result, log):
    print(f'{name}: periods={result["periods"]} tags={len(result["tags"])} O={result["O"]} '
          f'E={float(result["E"]):.6f} ratio={result["ratio"]:.6f} p={result["p"]:.6f} '
          f'CI95=({result["interval"][0]:.6f},{result["interval"][1]:.6f})', file=log)
    if result['omissions']:
        values = [v for _, v in result['omissions']]
        print(f'{name} leave-one-tag-out: min={min(values):.6f} max={max(values):.6f}; '
              + '; '.join(f'{tag}={value:.6f}' for tag, value in result['omissions']), file=log)
    for tag, (observed, expected) in sorted(result['totals'].items()):
        print(f'{name} tag {tag}: O={observed} E={float(expected):.6f} '
              f'ratio={float(observed/expected):.6f}', file=log)


def run(path, episodes_out=False, log=sys.stderr):
    tags = load(path)
    primary = build_episodes(tags)
    if episodes_out:
        for ep in primary:
            print(ep.tsv())
    exposure = score(primary, EXPOSURES)
    control = score(primary, CONTROLS)
    total, possible, zero_baseline = coverage_ceiling(tags, primary)
    print(f'COVERAGE_CEILING {possible}/{total}; zero-baseline starts={zero_baseline}', file=log)
    report_score('EXPOSURE', exposure, log)
    report_score('CONTROL', control, log)
    print('VERDICT', verdict(exposure, control), file=log)
    for label in EXPOSURES:
        report_score('TYPE '+label, score(primary, (label,), bootstrap=False), log)
    print('EXCLUSIONS', {reason: sum(e.exclusion == reason for e in primary)
                         for reason in sorted({e.exclusion for e in primary if e.exclusion})}, file=log)
    for mode in ('local', 'state'):
        variant = build_episodes(tags, mode)
        report_score('SENSITIVITY '+mode+' EXPOSURE', score(variant, EXPOSURES), log)
        report_score('SENSITIVITY '+mode+' CONTROL', score(variant, CONTROLS), log)
    return primary, exposure, control


if __name__ == '__main__':
    run(sys.argv[1], '--episodes' in sys.argv)
