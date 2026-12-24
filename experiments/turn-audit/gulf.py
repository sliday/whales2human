"""Read the original GC14 distribution and NOAA public map. No sound or track scoring."""
from collections import Counter, defaultdict
import csv
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from math import asin, cos, hypot, radians, sin, sqrt
from pathlib import Path
import sys
from urllib.parse import urlencode
from urllib.request import urlopen

NAME = 'SEFSC_BeakedWhale_3DLocalizations_GC14'
BUCKET = 'noaa-passive-bioacoustic'
BASE = 'https://storage.googleapis.com/' + BUCKET + '/listen/products/detections/' + NAME.lower() + '/'
SERVICE = ('https://services2.arcgis.com/C8EMgrsFcRFL6LrL/arcgis/rest/services/'
           'passive_acoustic_data_230911/FeatureServer/')
INPUTS = {
    'data/Database_BeakedWhale.csv': 'e78a4566a7f12f97a3e801694343800562102f107958142cf87ea1a2979f7dc7',
    'docs/ReadMe.txt': '81844a7c348b456e2fb397a59d977147ac9abf7a0223d70d3092c09414f88ecd',
    f'metadata/{NAME}.json': '79a81dfab1edf1a0507eafd16cdb6368de3de2a71218a0e448679ef2efc8ce9f',
}


def fetch(folder):
    folder.mkdir(exist_ok=True, parents=True)
    for key, digest in INPUTS.items():
        path = folder / Path(key).name
        if not path.exists():
            with urlopen(BASE+key, timeout=60) as response:
                data = response.read()
            if sha256(data).hexdigest() != digest:
                raise ValueError('release changed: '+key)
            path.write_bytes(data)
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('wrong input: '+key)


def inventory():
    listing = 'https://storage.googleapis.com/storage/v1/b/'+BUCKET+'/o?'
    with urlopen(listing+urlencode(dict(prefix='listen/', fields='items(name,size),nextPageToken')),
                 timeout=60) as f:
        objects = json.load(f)
    if 'nextPageToken' in objects:
        raise ValueError('archive expanded, repeat with pagination')
    print('listen/ objects', len(objects['items']), sum(int(r['size']) for r in objects['items']))
    for obj in objects['items']:
        print(obj['name'])
    audio = []
    for layer in ('0', '1'):
        params = dict(where="PROJECT_NAME='LISTEN'", returnGeometry='false', f='json',
                      outFields='DATA_COLLECTION_NAME,SUB_TYPE,CLOUD_PATH,NUMBER_CHANNELS,'
                                'START_DATE,END_DATE,SAMPLING_DETAILS,DATA_QUALITY')
        with urlopen(SERVICE+layer+'/query?'+urlencode(params), timeout=60) as f:
            result = json.load(f)
        if 'error' in result or result.get('exceededTransferLimit'):
            raise ValueError('incomplete layer '+layer)
        print('layer', layer, 'entries', len(result['features']))
        audio.extend(r['attributes'] for r in result['features'] if r['attributes']['SUB_TYPE']=='Audio')
    print('channels', Counter(d['NUMBER_CHANNELS'] for d in audio),
          'audio cloud paths', sum(bool(d['CLOUD_PATH']) for d in audio))
    spans = defaultdict(list)
    for d in sorted(audio, key=lambda x: x['DATA_COLLECTION_NAME']):
        if d['NUMBER_CHANNELS'] != 4:
            continue
        name = d['DATA_COLLECTION_NAME']
        sampling = json.loads(d['SAMPLING_DETAILS'])
        quality = json.loads(d['DATA_QUALITY'])
        if len(sampling) != 1 or len(quality) != 1:
            raise ValueError('recheck segments for '+name)
        s = sampling['1']
        hz = s['Sample Rate (Hz)'] if 'Sample Rate (Hz)' in s else 1000*s['Sample Rate (kHz)']
        start, stop = map(datetime.fromisoformat, s['Date Range'].split(' to '))
        spans[name.rsplit('_', 2)[0]].append((start, stop))
        end = datetime.fromtimestamp(d['END_DATE']/1000, timezone.utc).date()
        print(name, int(hz), start, stop, 'quality', quality['1']['Quality'], 'outer end', end)
    for site, intervals in spans.items():
        if len(intervals) == 2:
            print(site, 'nominal overlap', min(b for a,b in intervals)-max(a for a,b in intervals))
        else:
            print(site, len(intervals), 'four-channel record(s)')


def distance(meta):
    a, b = meta['DEPLOYMENT']['LOCATIONS']
    lat1, lat2 = (radians(float(x['LATITUDE'])) for x in (a,b))
    dlon = radians(float(b['LONGITUDE'])-float(a['LONGITUDE']))
    h = sin((lat1-lat2)/2)**2+cos(lat1)*cos(lat2)*sin(dlon/2)**2
    horizontal = 2*6371008.8*asin(sqrt(h))
    dz = abs(float(a['INSTRUMENT_DEPTH'])-float(b['INSTRUMENT_DEPTH']))
    print('receiver separation m, horizontal / vertical / slant',
          round(horizontal,2), dz, round(hypot(horizontal,dz),2))


def millis(stamp):
    delta = datetime.strptime(stamp, '%m/%d/%Y %H:%M:%S.%f') - datetime(1970,1,1)
    if delta.microseconds % 1000:
        raise ValueError('sub-ms time')
    return delta // timedelta(milliseconds=1)


def missed(values):
    # Largest number that can fit a common unknown offset, closed bounds.
    values.sort()
    left = best = 0
    for right, v in enumerate(values):
        while v-values[left] > 1120:
            left += 1
        best = max(best, right-left+1)
    return len(values)-best


def check(folder):
    fetch(folder)
    distance(json.loads((folder/(NAME+'.json')).read_text()))
    species, labels, delays = Counter(), defaultdict(set), defaultdict(list)
    one, two = defaultdict(list), defaultdict(list)
    outside = 0
    with (folder/'Database_BeakedWhale.csv').open(newline='') as f:
        for r in csv.DictReader(f):
            s, k = r['Species'], r['ID']
            species[s] += 1
            labels[s].add(k)
            a,b = map(millis, (r['TDet_GC01'],r['TDet_GC02']))
            one[s,k,a].append(b)
            two[s,k,b].append(a)
            delays[s,k,a//60000].append(b-a)
            outside += abs(b-a)*1400 > 772000
    for s in sorted(species):
        print(s, species[s], 'ID labels', len(labels[s]))
    for pairs in (one,two):
        multi = [len(v) for v in pairs.values() if len(set(v))>1]
        print('times, multi, rows in multi, max partners', len(pairs), len(multi),
              sum(multi), max(len(set(v)) for v in pairs.values()))
    lost = [missed(v) for v in delays.values()]
    print('outside zero-offset bound', outside)
    print('minutes, incompatible minutes, minimum outside', len(lost),
          sum(x > 0 for x in lost), sum(lost))


if __name__ == '__main__':
    check(Path(sys.argv[1]))
    if '--inventory' in sys.argv:
        inventory()
