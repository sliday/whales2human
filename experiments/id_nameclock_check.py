"""Recount alternating and nested components independently of the array scan."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import id_nameclock as n

checked = 0
for info,times,blockers,shifts in n.cases:
    output = n.results[info['view'],info['component']]
    for j,(a,b) in enumerate([(0,0),*shifts.tolist()]):
        marks = [(t+a,'A') for t in times[0]]+[(t+b,'B') for t in times[1]]+[(t,'X') for t in blockers]
        seq = ''.join(v for _,v in sorted(marks))
        assert output[j,0]==int('ABAB' in seq or 'BABA' in seq)
        assert output[j,1]==int('ABBA' in seq or 'BAAB' in seq)
        checked += 1
print(checked,'placements verified')
