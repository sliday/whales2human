"""Join recordings by the earlier-course rule. Reconstruct 2017–18 history."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np

from replay import read as checked_read, report, FILES

ROOT = Path(__file__).resolve().parents[1]
A = ROOT / 'adeon'
DIGESTS = {**FILES,
    'season-windows.csv': '824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8',
    'season-files.csv': '45f06b655841253882d47c0efbb6ab65ad8ced90699f3ea620237b3ebb818cda',
    'recordings.csv': 'a9a69d44b38319fc5532dfd813c3f4357f77772ec9bd398707ddb0f8aafe69af',
}


def read(directory, name):
    return checked_read(directory, name, DIGESTS)


def start(name):
    return datetime.strptime(name.split('.')[-2], '%Y%m%dT%H%M%SZ')


def connected(rows):
    times = defaultdict(list)
    cross = Counter()
    for r in rows:
        name, day = r['recording'], r['station_day']
        t = start(name)
        if day[3:] != t.strftime('%Y%m%d'):
            raise ValueError(name)
        anchor = t + timedelta(seconds=int(r['second']))
        times[day].append((name.split('.')[0], t, anchor))
        if anchor.date() != t.date():
            cross[name] += 1
    print('recordings, anchors, crossing', len({r['recording'] for r in rows}),
          len({(r['recording'], r['second']) for r in rows}), dict(cross))
    groups = {key: key for key in times}
    for a in sorted(times):
        for b in sorted(times):
            if b <= a or a[:3] != b[:3]:
                continue
            link = min(y[1] for y in times[b]) - max(x[1] for x in times[a])
            earlier = timedelta(0) < link <= timedelta(minutes=90)
            overlap = any(x[0] == y[0] and abs(x[2]-y[2]) <= timedelta(minutes=92)
                          for x in times[a] for y in times[b])
            if earlier or overlap:
                print(a, b, 'file gap', link, 'anchor overlap', overlap)
            if earlier:
                groups = {k: groups[a] if v == groups[b] else v for k, v in groups.items()}
    return [dict(r, station_day=groups[r['station_day']]) for r in rows]


def history(rows, files, catalog):
    # Recover track-wise normal equations from rounded windows, not forecast columns.
    tracks = defaultdict(lambda: defaultdict(list))
    for r in read(A, 'season-windows.csv'):
        tracks[r['recording']][r['whale']].append(r)
    t = {f: start(f) for f in tracks}
    def parts(f, stop=None):
        for track in tracks[f].values():
            valid = [w for w in track if stop is None or (int(w['window'])+1)*60 <= stop]
            if len(valid) < 2:
                continue
            angles = np.array([float(w['bearing']) for w in valid])
            q = np.column_stack((-np.sin(angles), np.cos(angles)))
            weight = 1/(.49 + np.array([float(w['error']) for w in valid])**2)
            z = np.array([float(w['speed']) for w in valid])
            yield (q.T * weight) @ q / len(z), q.T @ (weight*z) / len(z)

    full = {f: list(parts(f)) for f in tracks}
    errors, used, missing, crossed = [], set(), Counter(), Counter()
    affected = 0
    for r in rows:
        f, day = r['recording'], r['station_day']
        prev = [g for g in tracks if full[g] and catalog[g]['recorder'][:3] == day[:3]
                and timedelta(0) < t[f]-t[g] <= timedelta(minutes=90)]
        used.update(prev)
        missing.update(g for g in prev if g not in files)
        affected += bool(set(prev) - set(files))
        axis = np.array([float(r[k]) for k in ('axis_x', 'axis_y')])
        def estimate(names):
            evidence = list(parts(f, int(r['second']) - 240))
            for g in names:
                evidence.extend(full[g])
            if not evidence:
                return None
            matrices, vectors = zip(*evidence)
            return axis @ np.linalg.solve(2.16*np.eye(2)+sum(matrices), sum(vectors))
        original = estimate(prev)
        errors.append(abs(original-float(r['older'])))
        same = [g for g in prev if t[g].date() == t[f].date()]
        if len(prev) > len(same):
            other = estimate(same)
            crossed['total'] += 1
            if other is None:
                crossed['lost'] += 1
            elif abs(original-other) > .001:
                crossed['changed'] += 1
    if not errors or max(errors) > .001:
        raise ValueError('older course did not reproduce')
    print('older projections, max error, outside .001', len(errors), max(errors),
          sum(e > .001 for e in errors))
    print('prior files, missing in 396, file-row links', len(used), len(missing), sum(missing.values()))
    print('exposed rows', affected, 'cross-day projection', dict(crossed))
    return set(missing)


def main():
    first, later = (read(A, f) for f in ('season-forecasts.csv', 'later-forecasts.csv'))
    all_rows = first + later
    catalog = {r['recording']: r for r in read(ROOT/'dive-starts', 'recordings.csv')}
    files = defaultdict(set)
    for r in read(A, 'season-files.csv'):
        device, channel, stamp, extension = Path(r['file']).name.split('.')
        key = '.'.join((device, stamp, extension))
        files[key].add(r['sha256'])
    if len(files) != 99 or not all(len(v) == 4 and v == set(catalog[k]['sha256'].split()) for k,v in files.items()):
        raise ValueError('channel manifest mismatch')
    scored = {r['recording'] for r in all_rows}
    if {r["recording"] for r in first} - files.keys():
        raise ValueError("first season focal recording missing")
    if scored - catalog.keys():
        raise ValueError('missing recording in #1523')
    print('file sets in #1523, first-season manifest', len(scored), len(files))
    for path in (ROOT/'adeon-listener.sha256', ROOT/'adeon-onsets/audio.sha256'):
        pairs = [line.split() for line in path.read_text().splitlines() if line.endswith(".flac")]
        old = {Path(p).name: h for h,p in pairs}
        common = scored & old.keys()
        if any(catalog[k]['sha256'] != old[k] for k in common):
            raise ValueError('digest mismatch')
        print(path.name, len(old), 'shared files, device-days', len(common),
              len({f[:16] for f in scored} & {f[:16] for f in old}))
    missing = history(first, files, catalog)
    if len(missing) != 34:
        raise ValueError('check earlier-file inventory')
    joined = connected(all_rows)
    report('joined', joined[:len(first)], 'older')
    for mode in ('older', 'pooled'):
        report('joined', joined, mode)


if __name__ == '__main__':
    main()
