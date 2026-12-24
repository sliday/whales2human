#!/usr/bin/env python3
"""Independent catalogue recount using line-delimited JSON objects, not raw_decode."""
from collections import Counter
from hashlib import sha256
import json
import re
from lzma import open as xopen
from pathlib import Path
import sys


def load(p):
    obj = []
    with xopen(p, 'rt') as f:
        for line in f:
            obj.append(line)
            if line.strip() == '}' and line.startswith('}'):
                yield json.loads(''.join(obj))
                obj = []
    assert not ''.join(obj).strip()


def scan(p):
    allrows = list(load(p))
    assert len({x['record_number'] for x in allrows}) == len(allrows)
    selected = []
    for r in allrows:
        if {x.get('name', '').lower() for x in r['animal']['genus']} & {'physeter catodon', 'physeter macrocephalus'}:
            selected.append(r)
    unknown = sum(not r['observation_date'] for r in selected)
    desired = {'1991-10-%02d' % d for d in range(16, 31)}
    target = [x for x in selected if (x['observation_date'] or '')[:10] in desired]
    print('sha256', sha256(Path(p).read_bytes()).hexdigest())
    print('all, sperm, missing, target', len(allrows), len(selected), unknown, len(target))
    print('dates', sorted(Counter(x['observation_date'][:10] for x in target).items()))
    print('prefixes', sorted(Counter(x['record_number'][:5] for x in target).items()))
    key = [x for x in target if any(t in x['note'].lower() for t in ('tag','transponder','track','sonar'))]
    print('keyword count', len(key), 'prefix count',len({x['record_number'][:5] for x in key}))
    print('vocal-list count', sum(bool(x['animal']['vocal']) for x in target))
    print('tutorial date', next((x['observation_date'][:10] for x in target if x['record_number']=='91003005'), None))
    return target


def main():
    first, older = map(scan, sys.argv[1:3])
    idset=lambda rows: {x['record_number'] for x in rows}
    print('2018/2019 target IDs equal', idset(first)==idset(older), 'intersection', len(idset(first)&idset(older)))
    print('post-screen counts for 2019:')
    for p in sorted({x['record_number'][:5] for x in first}):
        rows = [x for x in first if x['record_number'].startswith(p)]
        print(p, 'distinct notes', len({x['note'] for x in rows}), 'distinct cues', len({x['signal']['position'].get('cue') for x in rows}), 'cut-duration sum (s)', round(sum(float(x['signal']['cut_size']) for x in rows), 4), 'nonempty position time', sum(x['signal']['position'].get('time') is not None for x in rows), 'tag #7 exact substring',sum('tag #7' in x['note'].lower() for x in rows), 'Dominica name',sum(any('dominica' in loc.lower() for loc in x['location']['name']) for x in rows))
    # Post-review audit: count catalog attributions and competing species,
    # not verified callers. The two conversions are the same archive.
    for version, target in [('2019', first), ('2018', older)]:
        a = [x for x in target if x['record_number'].startswith('91003')]
        b = [x for x in target if x['record_number'].startswith('91012')]
        print(version, '91003 tagged-lone-clicker notes', sum('lone clicker - tagged whale' in x['note'].lower() for x in a), '/', len(a), 'two other whales heard', sum('two other whales heard' in x['note'].lower() for x in a), 'tutorial among these', sum(x['record_number']=='91003005' and 'two other whales heard' in x['note'].lower() for x in a))
        print(version, '91012 melon-headed co-labels', sum(any(g.get('name', '').lower()=='peponocephala electra' for g in x['animal']['genus']) for x in b), '/', len(b), 'background/bckgnd notes', sum(bool(re.search(r'\b(?:background|bckgnd)\b', x['note'], re.I)) for x in b), 'explicit sp wh click-background pattern', sum(bool(re.search(r'\bsp\.?\s*wh\.?\s+clicks?\b[^.]{0,40}\b(?:background|bckgnd)\b', x['note'], re.I)) for x in b))


if __name__ == '__main__':
    main()
