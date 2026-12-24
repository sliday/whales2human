"""Reconstruct focal decisions from scores and test strict subset minimality."""
import csv
from pathlib import Path

here = Path(__file__).resolve().parent

def read(name):
    with (here/f'id-pcmfour-{name}.csv').open() as f:
        return list(csv.DictReader(f))

def parse(s):
    return frozenset(s.split()) if s!='none' else frozenset()

records = read('decisions')
assert len(records)==32*144
for bg in ['0','22']:
    rows = [r for r in records if r['other']==bg and r['clip'] in ('213','219')]
    wins = {'213':set(), '219':set()}
    for r in rows:
        assert (r['first'],r['second'],r['actual'])==('5560','5561','5561')
        err = float(r['top'])>=.8 and float(r['p_prior'])<=.5
        assert r['gate']==('5560' if err else '')
        if err:
            wins[r['clip']].add(parse(r['subset']))
    wins['both'] = wins['213'] & wins['219']
    for case,sets in wins.items():
        minima = {s for s in sets if not any(t<s for t in sets)}
        assert minima=={parse(r['minimal']) for r in read('minima')
                        if r['other']==bg and r['case']==case}
        print(bg,case,len(sets),sorted(sorted(s) for s in minima))
