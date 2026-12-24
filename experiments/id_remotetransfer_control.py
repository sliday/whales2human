"""Reassign whole prototypes, preserving group and date structure."""
from contextlib import redirect_stdout
from itertools import permutations
from io import StringIO
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from id_remotetransfer import load,clips,vector,aggregate,score,classes,average,first,sysrec


def panel(name,records,n,old,held=False):
    tests = [(k,d,vector(v,n)) for (k,d,_,_),v in records.items() if len(v)>=n]
    values = []
    for order in permutations(classes):
        predictions = []
        for k,d,v in tests:
            refs = aggregate([r for r in old if not held or r[1]!=d])
            mapped = {a:refs[b] for a,b in zip(classes,order)}
            predictions.append((k,d,score(k,v,mapped)))
        means = aggregate(predictions)
        assert set(means)==set(classes)
        values.append(average(means.values()))
        print(name,'/'.join(order),*[round(v,6) for v in values[-1]])
    print('ranks',name,*[1+sum(s>m[0]+1e-12 for s in m[1:]) for m in zip(*values)])


root = Path(sys.argv[1])
with redirect_stdout(StringIO()):
    groups = load(root)
    external = clips(root,groups)
training = {k:v for k,v in groups.items() if k[1][:4] in ('2015','2016') and k[2]==sysrec}
old = [(k,d,vector(v,32)) for (k,d,_,_),v in training.items() if len(v)>=32]
panel('older',training,32,old,True)
for protocol in (sysrec,first):
    target = {k:v for k,v in groups.items() if k[1].startswith('2023-03') and k[2]==protocol}
    panel(protocol,target,32,old)
panel('matched', {k:groups[k] for k in external},4,old)
panel('Remote',external,4,old)
