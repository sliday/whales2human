"""Independent T-1522 older-course check from minute summaries, not audio.
python3 -I experiments/turn-audit/rebuild.py experiments/adeon
"""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from hashlib import sha256
from math import sin, cos
from pathlib import Path
import sys


def table(folder, stem, digest):
    p = folder / f'season-{stem}.csv'
    if sha256(p.read_bytes()).hexdigest() != digest:
        raise ValueError(p.name)
    with p.open() as f:
        return list(csv.DictReader(f))


def timestamp(name):
    return datetime.strptime(name.split('.')[1], '%Y%m%dT%H%M%SZ')


def reconstruct(data, row):
    # Direct two-variable normal equations. One total weight per track
    # before adjusting for each minute's reported uncertainty.
    xx, xy, yy, xu, yu = 2.16, 0., 2.16, 0., 0.
    if not data:
        return None
    for track in data.values():
        for minute in track:
            theta = float(minute['bearing'])
            x, y = -sin(theta), cos(theta)
            v = float(minute['speed'])
            w = 1 / (len(track) * (.49 + float(minute['error'])**2))
            xx += w*x*x
            xy += w*x*y
            yy += w*y*y
            xu += w*x*v
            yu += w*y*v
    return ((yy*xu-xy*yu)*float(row['axis_x']) + (xx*yu-xy*xu)*float(row['axis_y'])) / (xx*yy-xy*xy)


def main(folder):
    minutes = table(folder, 'windows', '824d28caaad9e8b7915c4d574960b28c49d918c91ab8cb3870b889269deb89e8')
    forecasts = table(folder, 'forecasts', 'b8cc08df85748d4d7f321e853e5e6deb503dbd78728ed661d8c9d690397bfbaa')
    files = table(folder, 'files', '45f06b655841253882d47c0efbb6ab65ad8ced90699f3ea620237b3ebb818cda')
    channels = defaultdict(set)
    for r in files:
        device, ch, stamp, ext = Path(r['file']).name.split('.')
        channels[f'{device}.{stamp}.{ext}'].add(ch)
    assert all(s == set('1234') for s in channels.values())
    sites = {'AMAR508': 'ble', 'AMAR501': 'ble', 'AMAR379': 'wil', 'AMAR511': 'wil'}
    for r in forecasts + minutes:
        name = r['recording']
        assert sites[name.split('.')[0]] + timestamp(name).strftime('%Y%m%d') == r['station_day']
    by_file = defaultdict(list)
    for m in minutes:
        assert 0 <= int(m['window']) < int(m['windows'])
        by_file[m['recording']].append(m)
    starts = {f: timestamp(f) for f in by_file}
    previous = set()
    exposed = []
    ownfiles = set()
    errors = []
    crossing = Counter()
    missing = Counter()
    beyond = Counter()
    cross_exposed = set()
    unmapped = set()
    for row in forecasts:
        focal = row['recording']
        ownfiles.add(focal)
        t = timestamp(focal)
        before = defaultdict(list)
        for f, tracks in by_file.items():
            if sites[f.split('.')[0]] != row['station_day'][:3]:
                continue
            if 0 < (t-starts[f]).total_seconds() <= 5400:
                for m in tracks:
                    before[f, m['whale']].append(m)
            elif f == focal:
                for m in tracks:
                    if 60*(int(m['window'])+1) <= int(row['second'])-240:
                        before[f, m['whale']].append(m)
        data = {key: track for key, track in before.items() if len(track) >= 2}
        prior = {k[0] for k in data} - {focal}
        previous.update(prior)
        if prior - channels.keys():
            exposed.append(row)
        val = reconstruct(data, row)
        errors.append(abs(val - float(row['older'])) if val is not None else float('inf'))
        if prior - channels.keys():
            covered = {k: v for k, v in data.items() if k[0] in channels}
            alt = reconstruct(covered, row)
            if alt is None:
                missing['no support'] += 1
            elif abs(alt - val) > .001:
                missing['change > 0.001'] += 1
            unmapped.update(prior - channels.keys())
        # Compare the nominal minute support to a literal forecast-relative
        # interval. Positive ages denote time before the listed forecast.
        start_ages = [(t - starts[k[0]]).total_seconds() + int(row['second']) - 60*int(m['window'])
                      for k in data for m in data[k]]
        if max(start_ages) > 5400:
            beyond['start older than 90 min'] += 1
        if max(start_ages)-60 > 5400:
            beyond['end older than 90 min'] += 1
        if min(start_ages)-60 < 240:
            beyond['end newer than 4 min'] += 1
        local = {k: v for k, v in data.items() if starts[k[0]].date() == t.date()}
        if len(local) < len(data):
            crossing['rows'] += 1
            cross_exposed.add(row['station_day'])
            alt = reconstruct(local, row)
            if alt is None:
                crossing['no support'] += 1
            elif abs(alt - val) > .001:
                crossing['change > 0.001'] += 1
    print('forecast/earlier/union/manifest recordings', len(ownfiles), len(previous),
          len(previous | ownfiles), len(channels))
    print('unlisted focal files', len(ownfiles - channels.keys()))
    print('unlisted earlier files', len(previous - channels.keys()))
    print('forecast rows/recordings/station-days exposed', len(exposed),
          len(set(r['recording'] for r in exposed)), len(set(r['station_day'] for r in exposed)))
    print('abs error <= .001 / total, maximum', sum(e <= .001 for e in errors), len(errors), max(errors))
    print('remove unlisted files', dict(missing))
    print('remove different file-start dates', dict(crossing), sorted(cross_exposed))
    print('nominal minute boundaries in rows', dict(beyond))
    print('unlisted earlier recording keys:', *sorted(unmapped), sep='\n')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
