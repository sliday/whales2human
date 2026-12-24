"""Open the frozen return ledger after locking link agreement."""
import csv
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from id_linkcycle import HERE, checked

folder = Path(sys.argv[1])


def read(p):
    with p.open() as f:
        return list(csv.DictReader(f))


def identity(r,m,n):
    return r['file384'],r['sample384'],r['file705'],r['sample705'],int(m),int(n)


blind = read(HERE/'id-linkcycle-blind.csv')
truth = read(checked(folder/'id-mutualerrors-scenarios.csv','dc676e77354bf1f5329fb67f8949abd9116334b83a301855b543de67d93655c4'))
lookup = {identity(t,t['forward']=='mask',t['reverse']=='mask'):t for t in truth}
for r in blind:
    val = lookup.pop(identity(r,r['mask384'],r['mask705']))
    r['forward'],r['reverse'] = val['forward'],val['reverse']
    if int(r['wave'])!=int(val['wave384'])*int(val['wave705']):
        raise ValueError('review')
if lookup:
    raise ValueError('lost scenarios')
calls = read(checked(folder/'id-mutualerrors-calls.csv','ab239bb21b7c8d51ad1703d8210d429e1c81e00e3c0bccc6d7d8d18134cfa55e'))
print('panel day masks wave stage pairs distinct_forward_links both_hit F_hit F_wrong F_out F_mask R_hit R_wrong R_out R_mask')
for panel in ('transfer','interior'):
    p = [r for r in blind if r['panel']==panel]
    days = sorted({r['day'] for r in calls if r['panel']==panel})
    for day in ['all',*days]:
        for masks in ['00','10','01','11']:
            for wave in (0,1):
                for agree in (0,1):
                    selected = [r for r in p if (day in ('all',r['day']) and r['mask384']+r['mask705']==masks and
                                int(r['wave'])>=wave and int(r['agree'])>=agree)]
                    print(panel,day,masks,wave,'inverse' if agree else 'exact',len(selected),
                          len({(r['file384'],r['block'],r['f384'],r['f705']) for r in selected}),
                          sum(r['forward']==r['reverse']=='hit' for r in selected),
                          *(sum(r[k]==v for r in selected) for k in ('forward','reverse') for v in ('hit','wrong','outside','mask')))
print('panel day direction wave issued unsupported refusal different backwave_dropped exact')
for panel in ('transfer','interior'):
    p = [r for r in calls if r['panel']==panel and r['mask']==r['backmask']=='0']
    for day in ['all',*sorted({r['day'] for r in p})]:
        for d in ('F','R'):
            for wave in (0,1):
                selected = [r for r in p if r['direction']==d and int(r['wave'])>=wave and day in ('all',r['day'])]
                print(panel,day,d,wave,len(selected),sum(r['status'] not in ('exact','refusal','different') for r in selected),
                      *(sum(r['status']==s for r in selected) for s in ('refusal','different')),
                      *(sum(r['status']=='exact' and (int(r['backwave'])>=wave)==flag for r in selected) for flag in (False,True)))
