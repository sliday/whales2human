"""Recount all file budgets and maximum matches with a sparse bipartite graph."""
from bisect import bisect_left,bisect_right
import csv
from pathlib import Path
import sys
import xlrd
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching

here = Path(__file__).parent.resolve()
sys.path.insert(0,str(here))
from id_gridconsensus_freeze import checked,manifest


def read(key):
    with (here/f'id-gridconsensus-{key}.csv').open() as f:
        return list(csv.DictReader(f))


root = Path(sys.argv[1])
files = read('files')
for r,s in zip(read('frozen'),files,strict=True):
    assert (r['file'],r['panel'])==(s['file'],s['panel'])
    name, = [k for k in manifest if k.endswith('.xls') and Path(k).stem==r['file']]
    page = xlrd.open_workbook(str(checked(root/name,manifest[name]))).sheet_by_index(0)
    fs = int(r['fs'])
    raw = set()
    for i in range(int(fs==60000),page.nrows):
        cells = [page.cell_value(i,j) for j in range(4 if fs==60000 else 0,page.ncols)]
        raw.add(tuple(round(c*fs) for c in cells if isinstance(c,(int,float))))
    marks = sorted(t for timing in raw for t in timing if int(r['lo'])<=t<int(r['hi']))
    assert len(marks)==int(s['marks']) and sum(map(len,raw))==int(s['total'])
    sides = [list(map(int,r[k].split())) for k in ('original','shifted')]
    other = set(sides[1])
    shared = [p for p in sides[0] if p in other]
    n = len(shared)
    assert n==int(r['quota'])
    for k,picks in zip(('original','shifted','agreement','height_original','height_shifted'),
                       [*sides,shared,sides[0][:n],sides[1][:n]],strict=True):
        assert len(picks)==int(s[k+'_n'])
        edges = [(i,j) for i,p in enumerate(picks)
                 for j in range(bisect_left(marks,p-fs//500),bisect_right(marks,p+fs//500))]
        if edges:
            graph = csr_matrix((np.ones(len(edges)),tuple(zip(*edges))),shape=(len(picks),len(marks)))
            count = np.sum(maximum_bipartite_matching(graph,perm_type='column')>=0)
        else:
            count = 0
        assert int(s[k+'_hit'])==count
for s in read('summary'):
    group = [r for r in files if r['panel']==s['panel'] and
             (s['subset']=='all' or s['subset']=='day_'+r['day'] or
              (s['subset'].startswith('drop_') and s['subset']!='drop_'+r['day']))]
    for key,field in [('picks','n'),('hits','hit')]:
        assert sum(int(r[s['method']+'_'+field]) for r in group)==int(s[key])
print('All file counts agree with bipartite maximum matching. All day budgets verified.')
