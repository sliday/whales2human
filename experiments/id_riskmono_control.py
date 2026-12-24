"""Remove entire components with reuse and separately remove reference discrepancies."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys


here = Path(__file__).resolve().parent
path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest()=='5d5260d9849c10fb7fd247e520aace1c392cdefeb2f82a7e7b26da4d55105d69'
with path.open() as f:
    anchors = list(csv.DictReader(f))
freq = Counter(r['window'] for r in anchors)
drop = {r['component'] for r in anchors if freq[r['window']]>1}
with (here/'id-riskmono-decisions.csv').open() as f:
    data = list(csv.DictReader(f))


def report(desc,rows):
    print(desc,len(rows),'dates',len({r['day'] for r in rows}))
    print('reference train singles doubles 3+ issued correct single_calls matched_spectrum matched_level')
    for kind in ('rows','names'):
        groups = Counter(int(r[kind]) for r in rows)
        for panel in ('S04','Remote'):
            chosen = [r for r in rows if int(r[panel+'_issue'])]
            correct = sum(float(r[kind+'_spectrum']) for r in chosen)
            calls = sum(r[kind]=='1' for r in chosen)
            matched = []
            for key in ('spectrum','level'):
                values = sorted(rows,key=lambda r:-float(r[key]))
                assert float(values[len(chosen)-1][key])>float(values[len(chosen)][key])
                matched.append(sum(float(r[kind+'_'+key]) for r in values[:len(chosen)]))
            print(kind,panel,groups[1],groups[2],groups[3],len(chosen),correct,calls,*matched)


print('dropped for anchor reuse',*[r['component'] for r in data if r['component'] in drop])
report('no reuse',[r for r in data if r['component'] not in drop])
report('same references',[r for r in data if r['rows']==r['names']])
