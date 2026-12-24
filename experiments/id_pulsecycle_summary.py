"""Descriptive distributions after locking residuals."""
from pathlib import Path
import csv
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from id_pulsecycle import HERE, load


def key(r,m,n):
    return r['file384'],r['sample384'],r['file705'],r['sample705'],int(m),int(n)


def stats(label,rows):
    if not rows:
        return
    kept = [r for r in rows if int(r['accept'])]
    hits = sum(2-r['errors'] for r in rows)
    values = []
    for field in ('df','dr','total'):
        v = np.array([int(r[field]) for r in rows])
        for series in (v,abs(v)):
            values.append('/'.join(f'{q:g}' for q in np.quantile(series,[.25,.5,.75,.9])))
    print(label,len(rows),*(sum(int(r[k]) for r in rows) for k in ('edges','ties','close','cycle','accept')),
          hits-sum(2-r['errors'] for r in kept),sum(r['errors'] for r in kept),*values)


ledger = load(Path(sys.argv[1])/'id-mutualerrors-scenarios.csv','dc676e77354bf1f5329fb67f8949abd9116334b83a301855b543de67d93655c4')
by_key = {key(r,r['forward']=='mask',r['reverse']=='mask'):r for r in ledger}
with (HERE/'id-pulsecycle-residuals.csv').open() as f:
    data = list(csv.DictReader(f))
for row in data:
    outcome = by_key.pop(key(row,row['mask384'],row['mask705']))
    row['errors'] = sum(outcome[k]!='hit' for k in ('forward','reverse'))
if by_key:
    raise ValueError('missing pairs')
print('panel_masks_wave_day_errors pairs edge_searches tied_searches both_close closure joint lost_hits retained_errors df abs_df dr abs_dr sum abs_sum [q25/q50/q75/q90]')
for panel in ('transfer','interior'):
    for masks in ('00','10','01','11'):
        for wave in (0,1):
            rows = [r for r in data if r['panel']==panel and r['mask384']+r['mask705']==masks and int(r['wave'])>=wave]
            for day in ['all',*sorted({r['day'] for r in rows})]:
                for err in ('all',0,1,2):
                    stats(f'{panel}_{masks}_{wave}_{day}_{err}',[r for r in rows if day in ('all',r['day']) and err in ('all',r['errors'])])
