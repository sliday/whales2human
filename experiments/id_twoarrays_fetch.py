"""Reproduce the overlap screen or fetch the pinned paired recordings."""
from pathlib import Path
import base64
import csv
import datetime as dt
import hashlib
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode

here = Path(__file__).resolve().parent
manifest = here/'id-twoarrays.csv'
bucket = 'https://storage.googleapis.com/noaa-passive-bioacoustic/'
api = 'https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'


def get(url, *args):
    return subprocess.check_output(['curl', '-fsS', '--max-time', '150', '--retry', '3', *args, url])


def stamp(name):
    return dt.datetime.strptime(name.split('.')[1], '%Y%m%dT%H%M%SZ')


def path(name):
    return 'adeon/audio/ble/adeon_ble_'+name.split('.')[0].lower()+'.1-2-3-4.16/audio/'+name


def listing(unit):
    prefix = path('AMAR'+unit)+'.'
    params = dict(prefix=prefix, startOffset=prefix+'20191026', endOffset=prefix+'20191117',
                  fields='items(name,size,md5Hash),nextPageToken')
    records = {}
    while True:
        response = json.loads(get(api+urlencode(params)))
        for r in response.get('items', []):
            if r['name'].endswith('.flac'):
                records[Path(r['name']).name] = r
        if not response.get('nextPageToken'):
            return records
        params['pageToken'] = response['nextPageToken']


def duration(name):
    b = get(bucket+path(name), '--range', '0-41', '--max-filesize', '42')
    assert len(b) == 42 and b[:4] == b'fLaC' and b[4] & 127 == 0
    a = int.from_bytes(b[18:26], 'big')
    assert a >> 44 == 16000 and (a >> 41) & 7 == 3
    return (a & ((1 << 36)-1))/16000


def pairs(records):
    a, b = [sorted(d) for d in records]
    selected = set()
    with (here/'adeon-onsets/hours.csv').open() as f:
        for h in csv.DictReader(f):
            if h['site'] != 'BLE' or h['status'] == 'flag':
                continue
            for names in (a, b):
                if h['first'] in names:
                    pos = names.index(h['first'])
                    group = names[pos:pos+3]
                    assert len(group) == 3 and stamp(group[-1])-stamp(group[0]) < dt.timedelta(hours=1)
                    selected.update(group)
    stamps = {k: stamp(k) for k in a+b}
    choices = [(x, y) for x in a for y in b if (x in selected or y in selected)
               and abs((stamps[x]-stamps[y]).total_seconds()) < 540]
    files = sorted({k for pair in choices for k in pair})
    with ThreadPoolExecutor(4) as pool:
        durations = dict(zip(files, pool.map(duration, files)))
    for x, y in choices:
        offset = int((stamps[x]-stamps[y]).total_seconds())
        overlap = min(durations[x], durations[y]-offset)-max(0, -offset)
        if overlap >= 150:
            yield x, y, offset, round(overlap, 4)


def download(name):
    p = folder/name
    data = p.read_bytes() if p.exists() else get(bucket+path(name))
    sha = hashlib.sha256(data).hexdigest()
    if name in expected:
        assert sha == expected[name]
    else:
        r = archive[name]
        assert int(r['size']) == len(data)
        assert base64.b64encode(hashlib.md5(data).digest()).decode() == r['md5Hash']
    if not p.exists():
        p.write_bytes(data)
    print(name, sha, flush=True)
    return sha


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True, parents=True)
    if '--extra' in sys.argv:
        assert '--screen' not in sys.argv
        manifest = here/'id-twoarrays-extra.csv'
    expected = {}
    if '--screen' in sys.argv:
        records = [listing(unit) for unit in ('384', '705')]
        archive = {**records[0], **records[1]}
        rows = list(pairs(records))
        print(len(rows), 'paired intervals', flush=True)
    else:
        with manifest.open() as f:
            rows = []
            for r in csv.DictReader(f):
                for key in ('first', 'second'):
                    expected[r[key]] = r[key+'_sha256']
                rows.append((r['first'], r['second'], int(r['offset']), float(r['seconds'])))
    names = sorted({k for row in rows for k in row[:2]})
    with ThreadPoolExecutor(4) as pool:
        hashes = dict(zip(names, pool.map(download, names)))
    if not expected:
        with (folder/'pairs.csv').open('w') as f:
            w = csv.writer(f, lineterminator='\n')
            w.writerow(['first', 'second', 'offset', 'seconds', 'first_sha256', 'second_sha256'])
            for row in rows:
                w.writerow([*row, hashes[row[0]], hashes[row[1]]])
