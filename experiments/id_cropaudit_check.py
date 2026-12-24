"""Cross-check feasible permutations via Ryser's formula and diagonal minors."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import id_cropaudit as audit


def permanent(matrix):
    n = len(matrix)
    total = 0
    for k in range(1<<n):
        prod = 1
        for row in matrix:
            prod *= sum(ok for col,ok in enumerate(row) if k>>col&1)
            if not prod:
                break
        total += (-1)**(n-k.bit_count())*prod
    return total


for r in audit.blocks:
    cases = audit.groups[r['view'],r['day'],r['names']]
    offsets,fns = zip(*map(audit.feasible,cases))
    assert len(set(offsets))==len(offsets)
    mat = [[f(v) for v in offsets] for f in fns]
    assert permanent(mat)==r['permutations']
    assert permanent([[v and i!=j for j,v in enumerate(row)] for i,row in enumerate(mat)])==r['derangements']
    mutable = []
    for i,c in enumerate(cases):
        minor = [row[:i]+row[i+1:] for row in mat[:i]+mat[i+1:]]
        if permanent(minor)<r['permutations']:
            mutable.append(c['component'])
    assert ' '.join(mutable)==r['can_move']
print('Verified all ten blocks, derangements and mutable components')
