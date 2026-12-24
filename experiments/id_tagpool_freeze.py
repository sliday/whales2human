"""Allocate additional slots per deployment, channel and omission."""
from collections import Counter
import csv
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).parent.resolve()
frozen = here/'id-tagpool-budget.csv'


def read(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def write(path,rows):
    with path.open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


def tag(path):
    return read(path,'2384192bb2efbc82c20ef522da1d5669fcc71d8626b5f0283de1160051278978')


def allocate(path):
    for channel in ('1','2'):
        grid = {}
        for r in tag(path):
            if r['channel']==channel:
                h = list(map(float,r['heights'].split()))
                assert len(h)==13 and min(h)>0
                grid[int(r['second'])] = (r['cluster'],int(r['gap']),h)
        assert len(grid)==139
        for omit in ['none',*sorted({c for c,k,h in grid.values()})]:
            keep = sorted(s for s,(c,k,h) in grid.items() if c!=omit)
            pools = {'absolute':[],'relative':[]}
            for s in keep:
                c,k,h = grid[s]
                for i in range(k,13):
                    pools['absolute'].append((-h[i],s,i))
                    pools['relative'].append((-h[i]/h[k-1],s,i))
            slots = {'uniform':Counter(keep)}
            for key,items in pools.items():
                selected = sorted(items)[:len(keep)]
                slots[key] = Counter(s for value,s,i in selected)
                assert len(selected)==len(keep)
                assert all(i<grid[s][1]+slots[key][s] for value,s,i in selected)
            for s in keep:
                yield dict(channel=channel,omit=omit,second=s,k=grid[s][1],
                           **{key:counts[s] for key,counts in slots.items()})


if __name__=='__main__':
    write(frozen,list(allocate(Path(sys.argv[1]))))
