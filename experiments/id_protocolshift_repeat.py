"""Count cross-name time keys, then avoid all repeated file use."""
from collections import defaultdict, Counter
from itertools import combinations
from pathlib import Path
from statistics import mean
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_protocolshift import prepare, read, pair, methods

counts,groups = prepare(read(Path(sys.argv[1])),with_names=True)
byday = defaultdict(list)
for (key,day,sheet),files in groups.items():
    for name,blocks in files:
        times = {v[0] for block in blocks for v in block}
        strings = set()
        for block in blocks:
            gaps = [round(1000*(b[0]-a[0])) for a,b in zip(block,block[1:])]
            strings.update(zip(gaps,gaps[1:],gaps[2:]))
        byday[day].append((name,times,strings))
drop = set()
exact = Counter()
repeat = 0
for files in byday.values():
    for (a,x,g),(b,y,h) in combinations(files,2):
        n = len(x & y)
        exact[n]+=1
        repeat+=bool(g & h)
        if n>=4 or g & h:
            drop.update([a,b])
print('exact marks to file-pair count',sorted(exact.items()),'shared strings',repeat,'dropped files',len(drop))


def local(a,b):
    def split(blocks,i,j):
        return blocks[i][::2],blocks[j][1::2]
    def match(i,j):
        return pair(split(a,i,j),split(b,i,j),'PA')
    return [(match(0,0)+match(1,1))/2,match(0,1)]


print('methods',*methods,'local8 distant8')
for key in sorted(counts):
    for once in (False,True):
        days = defaultdict(list)
        for (k,d,sheet),files in groups.items():
            if k!=key:
                continue
            usable = [blocks for n,blocks in sorted(files) if n not in drop]
            choices = zip(usable[::2],usable[1::2]) if once else combinations(usable,2)
            for a,b in choices:
                days[d].append([pair(a,b,m) for m in methods]+local(a,b))
        scores = [list(map(mean,zip(*values))) for values in days.values()]
        omit = [mean(r[0] for j,r in enumerate(scores) if j!=i) for i in range(len(scores))]
        print('-'.join(key),'once' if once else 'all',len(days),sum(map(len,days.values())),
              *[round(mean(v),6) for v in zip(*scores)],'PA omit',round(min(omit),6),round(max(omit),6))
