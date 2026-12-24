"""Post hoc T-2231. Match retention inside recorder and host-kind cells."""
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).parent))
from id_plantedrisk import candidates, F, weights, write


def evaluate(data,split):
    groups = defaultdict(list)
    for r in data:
        groups[r['recorder'],r['kind']].append(r)
    for rule in ('all','gap','clicks','uniform'):
        for rows in groups.values():
            w = weights(rows,'train',rule)
            assert sum(w)==len(rows)*(1 if rule=='all' else F(4,5))
            for r,v in zip(rows,w):
                r['cell_'+rule] = v
        cells = [('pooled',data)]
        if split=='all':
            cells.extend(('-'.join(k),v) for k,v in sorted(groups.items()))
            cells.extend((k,[r for r in data if r['kind']==k]) for k in ('quiet','busy'))
        for label,rows in cells:
            out = dict(split=split,cell=label,rule=rule,n=len(rows),
                       dates=len({r['date'] for r in rows}),hosts=len({r['host'] for r in rows}),
                       sources=len({r['source'] for r in rows}),kept=sum(r['cell_'+rule] for r in rows))
            for key in ('bare','sound30','whale30','sound15','whale15'):
                out[key] = sum(r['cell_'+rule]*r[key] for r in rows)
            for k in ('sound','whale'):
                out[k+'_ok'] = out['kept']-out['bare']-out[k+'30']
            if split=='all' and rule!='uniform':
                print(label,rule,*[round(float(x),4) for x in list(out.values())[3:11]])
            yield out


if __name__=='__main__':
    data = list(candidates())
    print('cell rule n dates hosts sources kept bare sound30 whale30')
    results = list(evaluate(data,'all'))
    write('strata-decisions',data)
    for key in ('recorder','date'):
        fail = []
        for v in sorted(set(r[key] for r in data)):
            out = list(evaluate([r for r in data if r[key]!=v],'drop_'+key+'='+v))
            _,a,b,c = [r['sound30'] for r in out]
            if a>=min(b,c):
                fail.append(v)
            results.extend(out)
        print(key,'failed',fail)
    write('strata-summary',results)
