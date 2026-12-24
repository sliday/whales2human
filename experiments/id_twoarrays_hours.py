"""Rebuild automatic-only selection from a #1152 ZIP, GCS listing and FLAC headers."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import csv
import datetime as dt
import hashlib
import io
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import id_twoarrays_fetch as fetch

FIG = 'https://ndownloader.figshare.com/files/30718901'
HOUR = dt.timedelta(hours=1)
VETO = ('ValidatedSpermWhale', 'ValidatedSeismic', 'ValidatedSonar',
        'ValidatedMinkeWhale', 'AutomatedMinkeWhale', 'AutomatedDolphinClick',
        'ValidatedDolphinClick', 'AutomatedDolphinWhistle', 'ValidatedDolphinWhistle')


def eligible_hours(archive, spent):
    with (fetch.here/'adeon-onsets/metadata.csv').open() as f:
        pins = {r['path']: r['sha256'] for r in csv.DictReader(f)}
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == pins[FIG]
    with zipfile.ZipFile(archive) as z:
        for dep in ('3', '4'):
            name, = [k for k in pins if 'ADEON'+dep in k and k.endswith('_BLE.csv')]
            data = z.read(name)
            assert hashlib.sha256(data).hexdigest() == pins[name]
            hours = {}
            rows = csv.DictReader(io.StringIO(data.decode('latin1')))
            for line, row in enumerate(rows, 2):
                start = dt.datetime.strptime(row['Time(UTC)'], '%Y-%m-%d %H:%M')
                if start.date() in spent or not dt.date(2019, 10, 26) <= start.date() <= dt.date(2019, 11, 16):
                    continue
                labels = {k.split('(')[0]: v for k, v in row.items()}
                if labels['AutomatedSpermWhale'] == '1' and all(labels[k] == '0' for k in VETO):
                    hours[start] = line
            yield hours


def screen(archive):
    with fetch.manifest.open() as f:
        spent = {fetch.stamp(r['first']).date() for r in csv.DictReader(f)}
    assert len(spent) == 6
    hours3, hours4 = eligible_hours(archive, spent)
    files = [{k: fetch.stamp(k) for k in fetch.listing(u)} for u in ('384', '705')]
    candidates = []
    # The 16 kHz duty-cycle clips are under nine minutes (#1152).
    bound = dt.timedelta(seconds=540)
    for t, line3 in hours3.items():
        for u, line4 in hours4.items():
            low, high = max(t, u), min(t, u)+HOUR
            if (high-low).total_seconds() < 150:
                continue
            left, right = [{k: v for k, v in group.items() if low-bound < v < high}
                           for group in files]
            for a, ta in left.items():
                for b, tb in right.items():
                    start = max(ta, tb)
                    if start.date() not in spent and low <= start < high and abs(ta-tb) < bound:
                        candidates.append((a, b, start, high, line3, line4))
    names = sorted({k for pair in candidates for k in pair[:2]})
    with ThreadPoolExecutor(4) as pool:
        duration = dict(zip(names, pool.map(fetch.duration, names)))
    assert max(duration.values()) < 540
    days = defaultdict(list)
    for a, b, start, high, line3, line4 in candidates:
        ta, tb = files[0][a], files[1][b]
        end = min(ta+dt.timedelta(seconds=duration[a]), tb+dt.timedelta(seconds=duration[b]))
        seconds = (end-start).total_seconds()
        if end <= high and seconds >= 150:
            days[start.date()].append((start, a, b, int((ta-tb).total_seconds()), seconds, line3, line4))
    assert len(days) == 6 and sum(map(len, days.values())) == 58
    selected = []
    for day, pairs in sorted(days.items()):
        pairs.sort()
        print(day, len(pairs), pairs[0][1], pairs[-1][1])
        selected.extend([pairs[0][1:], pairs[-1][1:]])
    with (fetch.here/'id-twoarrays-extra.csv').open() as f:
        expected = [(r['first'], r['second'], int(r['offset']), float(r['seconds']),
                     int(r['line3']), int(r['line4'])) for r in csv.DictReader(f)]
    assert selected == expected
    print('Verified all 12 selected intervals and worksheet lines.')


if __name__ == '__main__':
    screen(Path(sys.argv[1]))
