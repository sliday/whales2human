"""Cross-check locked trajectories against independently enumerated bounds."""
from pathlib import Path
from hashlib import sha256
import csv
import sys
here=Path(__file__).resolve().parent
path=Path(sys.argv[1])
if sha256(path.read_bytes()).hexdigest()!='7dfccedd74ff9ef9ec819f117a43cfe9ec8a7ae3a25423e290b9369e5166b078':
    raise ValueError(path)
def key(r):
    return r['screen'],r['date'],r['label']
with path.open() as f:
    cells={key(r):r for r in csv.DictReader(f)}
count=0
with (here/'id-markfuture-grid.csv').open() as f:
    for r in csv.DictReader(f):
        if r['screen']=='singleton':
            continue
        v=cells[key(r)]
        assert all(r[a]==v[b] for a,b in [('prior_days','dates'),('prior_blocks','history_blocks'),
                                          ('queries','queries'),('two','ordinary'),('robust','current')])
        costs=[list(map(int,p.split('/'))) for p in v['new_frontier'].split()]
        assert int(r['min_dates'])==min(c[0] for c in costs)
        assert int(r['min_blocks'])==min(c[1] for c in costs)
        count+=1
assert count==90
print('Verified',count,'historical states against the earlier enumeration.')
