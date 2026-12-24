"""Post hoc. Count S19A starts on either tag near cases and comparison times.
Missing marks never certify silence. No changes to the predetermined sample.
"""
from collections import defaultdict, Counter
import json
from decimal import Decimal
from pathlib import Path
import sys
from statistics import mean
from two_listeners import load


def audit(csv, data):
    annotations = load(csv)
    by_tag = defaultdict(list)
    by_row = {}
    for mark in annotations:
        by_row[mark.line] = mark
        by_tag[mark.tag].append(mark)

    def near(pair,s):
        centers = [by_row[k] for k in pair]
        return any(-2 <= other.onset - (m.onset + Decimal(s)) < 4
                   for m in centers for other in by_tag[m.tag] if other.line not in pair)

    counts = Counter()
    groups = defaultdict(list)
    for e in data['events']:
        pair = e['rows']
        case = near(pair,0)
        counts['case_with_other_marks'] += int(case)
        use = [near(pair,s) for s in e['shifts']]
        counts['controls_with_marks'] += sum(use)
        y = [t['pitch'] for t in e['flags']]
        controls = [i for i,yes in zip(y[1:],use) if not yes]
        if not case and controls:
            groups[e['date']].append((y[0],mean(controls)))
    return dict(counts=counts, remaining={day:dict(n=len(rows),hits=sum(a for a,b in rows),
                gain=mean(a-b for a,b in rows)) for day,rows in groups.items()})


if __name__ == '__main__':
    out = audit(Path(sys.argv[1]), json.loads(Path(sys.argv[2]).read_text()))
    print(json.dumps(out,indent=2))
