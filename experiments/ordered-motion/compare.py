from pathlib import Path
import numpy as np
def read(n):
 rows=[s.split() for s in Path(n).read_text().splitlines() if s.startswith('row ')]
 d={tuple(a[1:4]):np.array(a[4:],float) for a in rows}
 assert len(d)==len(rows)
 return d
import sys
a,b=map(read,sys.argv[1:3])
assert a.keys()==b.keys()
err = max(abs(v-b[k]).max() for k,v in a.items())
assert err<1e-10
print('verified',len(a),err)
