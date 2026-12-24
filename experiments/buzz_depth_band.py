"""Frozen S601Z forecast. Argument: directory containing manifest.csv and DSWP files."""
import csv
import hashlib
import json
import math
import statistics
import sys
from collections import defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(sys.argv[1])
MANIFEST = 'd261f8e68e5da7cdbdac05dbb1954bf3b6c7809cfb0085ccdbb1efb16068f17d'


def rows(name):
    with (ROOT / name).open(newline='') as f:
        yield from csv.DictReader(f)


def check(name, digest):
    if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
        raise ValueError(f'Wrong version of {name}')


@dataclass
class Event:
    key: str
    j: int
    motion: tuple
    duration: int
    dispersion: Fraction
    exit: int
    past: int
    stable: int


def measure(e, times, xyz, omitted):
    key = e['event_id']
    if (list(times) != list(range(1, 22)) or times[1] != 0 or
            any(times[i] >= times[i+1] for i in range(1, 21))):
        omitted[key] = 'prefix'
        return
    j = math.floor(25 * (Decimal(e['buzz_start_s']) + times[21]))
    a = j - 6
    if a < 1000 or j + 756 >= len(xyz):
        omitted[key] = 'window'
        return
    z = xyz[:, 2]
    # Common distance unit is 1/3,000,000 including the optional pace term.
    motion = [round(z[a].item() * 1000) * 60, a * 400]
    for left, right, seconds in [(a-250, a-50, 8), (a-50, a, 2)]:
        delta = xyz[right] - xyz[left]
        v = round(delta[2].item() * 1000 / seconds)
        speed = round(math.hypot(*delta) * 1000 / seconds)
        motion.extend([3000*v, 3000*abs(v), 3000*speed])
    ticks = [round(t * 1000000) for t in times.values()]
    spread = Fraction(sum((b-u)**2 for u, b in zip(ticks, ticks[1:])), ticks[-1]**2)
    return Event(key, j, tuple(motion), ticks[-1], spread,
                 int(np.max(abs(z[j+6:j+757] - z[a])) >= 10),
                 int(np.max(abs(z[a-1000:a-249] - z[a-250])) >= 10),
                 int(np.max(abs(z[a-250:a+1] - z[a])) <= 2))


def sign(event, matches):
    center = statistics.median(m.dispersion for m in matches)
    return (event.dispersion > center) - (event.dispersion < center)


def forecast(events, tag, out, omitted):
    scored = []
    for e in sorted(events, key=lambda x: (x.j, x.key)):
        history = [m for m in events if m.j + 756 <= e.j - 6]
        if len(history) < 5:
            omitted[e.key] = 'history'
            continue

        def distance(m, pace=False):
            d = sum(abs(x-y) for x, y in zip(e.motion, m.motion))
            return d + (3 * abs(e.duration - m.duration) if pace else 0), m.key

        near = sorted(history, key=distance)[:5]
        pace = sorted(history, key=lambda m: distance(m, True))[:5]
        latest = sorted(history, key=lambda m: (m.j, m.key))[-5:]
        scored.append((e, near, latest, pace, sign(e, near), sign(e, pace)))

    for i, (e, near, latest, pace, s, sp) in enumerate(scored):
        rotated = scored[i-1][4]
        base, recent, fast = [10*(1+sum(m.exit for m in group))
                              for group in (near, latest, pace)]
        old = 10*(1+sum(m.past for m in near))
        probs = [base, base+7*s, recent, base+7*rotated, old, old+7*s, fast, fast+7*sp]
        ids = [[m.key for m in group] for group in (near, latest, pace)]
        out[e.key] = [*tag, e.j, e.exit, e.past, e.stable, *ids, s, rotated, sp, probs]


def reconstruct():
    check('manifest.csv', MANIFEST)
    hashes = {r['path'][10:]: r['sha256'] for r in rows('manifest.csv')
              if r['path'].startswith('data/dswp/')}
    for name in ('buzz_events.csv', 'buzz_clicks.csv', 'trajectory_index.csv'):
        check(name, hashes[name])
    times = defaultdict(dict)
    for r in rows('buzz_clicks.csv'):
        i = int(r['click_index'])
        if i <= 21:
            times[r['event_id']][i] = Decimal(r['click_time_from_buzz_start_s'])
    dives = defaultdict(list)
    omitted, out = {}, {}
    for e in rows('buzz_events.csv'):
        dives[e['trajectory_id']].append(e)
        omitted[e['event_id']] = 'path'
    fields = ('individual_id', 'deployment_id', 'dive_id')
    for r in rows('trajectory_index.csv'):
        name = r['file']
        check(name, hashes[name])
        with np.load(ROOT / name, allow_pickle=False) as data:
            xyz = data['xyz_m']
        assert xyz.shape == (int(r['n_samples']), 3) and np.isfinite(xyz).all()
        assert float(r['sampling_rate_hz']) == 25
        tag = [r[k] for k in fields]
        events = []
        for e in sorted(dives[r['trajectory_id']],
                        key=lambda x: (Decimal(x['buzz_start_s']), x['event_id'])):
            assert [e[k] for k in fields] == tag
            key = e['event_id']
            del omitted[key]
            event = measure(e, times[key], xyz, omitted)
            if event:
                events.append(event)
        forecast(events, tag, out, omitted)
    return omitted, out


def counts(group):
    return dict(n=len(group), exits=sum(e[4] for e in group),
                dives=len({e[2] for e in group}), stable=sum(e[6] for e in group))


def metrics(group):
    costs = [[] for _ in range(8)]
    misses = [0]*8
    stable = []
    for e in group:
        for i, p in enumerate(e[-1]):
            y = e[5] if i in (4, 5) else e[4]
            costs[i].append((p - 70*y)**2)
            misses[i] += (p >= 35) != y
        if e[6]:
            stable.append(costs[0][-1] - costs[1][-1])
    loss = [statistics.mean(c)/4900 for c in costs]
    return dict(**counts(group), losses=loss, misses=misses, gain=loss[0]-loss[1],
                stable_gain=statistics.mean(stable)/4900 if stable else None)


def summarize(omitted, out):
    events = list(out.values())

    def groups(i):
        return {k: metrics([e for e in events if e[i] == k]) for k in {e[i] for e in events}}

    wearers = groups(0)
    gains = {k: m['gain'] for k, m in wearers.items()}
    n = len(gains)
    drop = {k: statistics.mean(v for w, v in gains.items() if w != k) for k in gains}
    avg = statistics.mean(gains.values())
    sd = statistics.stdev(gains.values())
    margin = (2.093 if n == 20 else 2.262)*sd/math.sqrt(n)
    stable = statistics.mean(m['stable_gain'] for m in wearers.values()
                             if m['stable_gain'] is not None)
    loss = [statistics.mean(col) for col in zip(*(m['losses'] for m in wearers.values()))]
    overall = dict(**counts(events), losses=loss, gain=avg, stable_gain=stable, sd=sd)
    verdict = 'INCONCLUSIVE'
    if n >= 10 and 100 <= overall['exits'] <= len(events)-100:
        if avg+margin < 0 and max(drop.values()) < 0:
            verdict = 'REFUTED'
        elif (avg-margin > 0 and min(drop.values()) > 0 and loss[1] < min(loss[2:4])
              and stable > 0 and avg > loss[4]-loss[5]):
            verdict = 'CONFIRMED'
    return dict(omitted=omitted, events=out, wearers=wearers, deployments=groups(1),
                overall=overall, drop=drop, interval=[avg-margin, avg+margin], verdict=verdict)


def rounded(x):
    if isinstance(x, dict):
        return {k: rounded(v) for k, v in x.items()}
    if isinstance(x, list):
        return [rounded(v) for v in x]
    return round(x, 9) if isinstance(x, float) else x


if __name__ == '__main__':
    print(json.dumps(rounded(summarize(*reconstruct())), sort_keys=True))
