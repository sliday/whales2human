"""Verify ADEON FLAC hashes and STREAMINFO in memory. No track reconstruction."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import sys
from time import sleep
from urllib.request import urlopen

from support import A, ROOT, history, read

BASE = 'https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/'


def sources(which):
    if which == 'first':
        for r in read(A, 'season-files.csv'):
            yield r['file'], int(r['bytes']), r['sha256']
        return
    cat = {r['recording']: r for r in read(ROOT/'dive-starts', 'recordings.csv')}
    if which == 'later':
        names = {r['recording'] for r in read(A, 'later-forecasts.csv')}
    elif which == 'earlier':
        files = {'.'.join(r['file'].split('/')[-1].split('.')[i] for i in (0,2,3))
                 for r in read(A, 'season-files.csv')}
        names = history(read(A, 'season-forecasts.csv'), files, cat)
    else:
        raise ValueError('choose first, earlier or later')
    for name in sorted(names):
        r = cat[name]
        site = r['recorder']
        folder = site[:3] + '/adeon_' + site
        if which == 'later':
            yield folder+'.1-2-3-4.16/audio/'+name, int(r['bytes']), r['sha256']
        else:
            for i, (size, digest) in enumerate(zip(r['bytes'].split(), r['sha256'].split(),
                                                    strict=True), 1):
                chan = str(i) + ('tr' if site == 'ble_amar501' and i == 2 else '')
                path = folder+'.'+chan+'/audio/'+name.replace('.', f'.{i}.', 1)
                yield path, int(size), digest


def check(item):
    path, size, digest = item
    for attempt in range(4):
        try:
            with urlopen(BASE+path, timeout=90) as f:
                head = f.read(42)
                total, h = len(head), sha256(head)
                while chunk := f.read(524288):
                    total += len(chunk)
                    h.update(chunk)
            break
        except OSError:
            if attempt == 3:
                raise
            sleep(2**attempt)
    if head[:4] != b'fLaC' or head[4] & 127 or total != size or h.hexdigest() != digest:
        raise ValueError(path)
    fields = int.from_bytes(head[18:26], 'big')
    return path, total, fields >> 44, 1+((fields >> 41) & 7), fields % (1 << 36)


if __name__ == '__main__':
    mode = sys.argv[1]
    groups = defaultdict(list)
    with ThreadPoolExecutor(5) as pool:
        for row in pool.map(check, sources(mode)):
            print(*row, flush=True)
            stem = row[0].split('/')[-1].split('.')
            groups[stem[0], stem[-2]].append(row[2:])
    for stamp, parts in groups.items():
        if (len(parts) != (1 if mode == 'later' else 4) or len(set(parts)) != 1 or
                parts[0][:2] != ((16000,4) if mode == 'later' else (8000,1))):
            raise ValueError(stamp)
    print('Verified recording starts', len(groups))
