#!/usr/bin/env python3
"""Count metadata leads only. No raw catalogue rows, coordinates or notes printed."""
import collections
import datetime as dt
import hashlib
import json
import lzma
import re
import sys
from pathlib import Path


NAME = re.compile(r'^Physeter (?:catodon|macrocephalus)$', re.I)
KEY = re.compile(r'tag|transponder|track|sonar', re.I)
START, END = dt.date(1991, 10, 16), dt.date(1991, 10, 30)
EXPECTED = 'd2399a2a9738d9a4161112aff15e9c2f1a25ed2ba4867e7c43919f41f73f5e1e'


def parse(path):
    s = lzma.decompress(path.read_bytes()).decode('utf-8')
    dec = json.JSONDecoder()
    i = 0
    while i < len(s):
        while i < len(s) and s[i].isspace():
            i += 1
        if i < len(s):
            row, i = dec.raw_decode(s, i)
            yield row


def sperm(row):
    return any(NAME.fullmatch(g.get('name', '')) for g in row['animal']['genus'])


def observed(row):
    try:
        return dt.date.fromisoformat(row['observation_date'][:10])
    except (TypeError, ValueError):
        return None


def main(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != EXPECTED:
        raise SystemExit('Catalogue checksum mismatch: ' + digest)
    rows = list(parse(path))
    labels = [r['record_number'] for r in rows]
    assert len(labels) == len(set(labels)), 'Duplicate record number: inspect separately'
    target = [r for r in rows if sperm(r)]
    window = [r for r in target if observed(r) is not None and START <= observed(r) <= END]
    unknown = [r for r in target if observed(r) is None]
    terms = [r for r in window if KEY.search(r['note'])]
    by_date = collections.Counter(observed(r).isoformat() for r in window)
    tape = collections.Counter(r['record_number'][:5] for r in window)
    notes_tape = collections.Counter(r['record_number'][:5] for r in terms)
    animal_vocal = sum(bool(r['animal']['vocal']) for r in window)
    tutorial = [r for r in rows if r['record_number'] == '91003005']
    print('sha256', digest)
    print('all records', len(rows), 'distinct record numbers', len(set(labels)))
    print('sperm rows', len(target), 'unknown/unparseable observation dates', len(unknown))
    print('1991-10-16..30 inclusive:', len(window), 'cuts;', len(tape), 'tape prefixes;', len(by_date), 'dates')
    print('by date', sorted(by_date.items()))
    print('tape-prefix counts', sorted(tape.items()))
    print('retrieval keyword matches', len(terms), 'in', len(notes_tape), 'tape prefixes')
    print('keyword tape-prefix counts', sorted(notes_tape.items()))
    print('nonempty vocal animal lists', animal_vocal)
    print('tutorial cut matches', len(tutorial))
    if tutorial:
        x = tutorial[0]
        print('tutorial recorded date', observed(x), 'sperm', sperm(x), 'in window', x in window, 'retrieval keyword present', bool(KEY.search(x['note'])))
    print('catalogue has no independent motion file or clock-alignment field')


if __name__ == '__main__':
    main(Path(sys.argv[1]))
