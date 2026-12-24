"""One different donor recording within 10 percent of the insertion count."""
from collections import defaultdict
from pathlib import Path
import math
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from id_donortransfer import cases,evaluate,date,recorder,save,METHODS,LEVELS


def predictions(data):
    for r,p,original,_,_ in evaluate(data):
        history=defaultdict(lambda:defaultdict(list))
        for host,k,pieces in data:
            if recorder(host)!=r['recorder'] or k[0]==r['donor']:
                continue
            if date(host) in (r['day'],date(r['donor'])) or date(k[0])==r['day']:
                continue
            if 9*r['laid']<=10*k[2]<=11*r['laid']:
                history[k][date(host)].append(pieces>1)
        if not history:
            continue
        donor=min(history,key=lambda k:(abs(math.log(k[2]/r['laid'])),k))
        rates=np.mean([np.mean(v,axis=0) for v in history[donor].values()],axis=0)
        info=dict(host=r['host'],day=r['day'],recorder=r['recorder'],donor=r['donor'],
                  train=r['train'],laid=r['laid'],options=len(history),matched=donor[0],
                  matched_train=donor[1],matched_count=donor[2],exact=int(r['laid']==donor[2]),
                  matched_days=len(history[donor]))
        values=np.vstack((original,rates))
        yield info,p,values,((values-(p>1))**2).mean(1)


def summarize(rows):
    for scope in ('all','recorder','exact','day','donor'):
        keys=sorted({r[scope] for r,_,_,_ in rows}) if scope!='all' else ['all']
        for target in keys:
            x=[(r,v) for r,_,_,v in rows if scope=='all' or
               (r[scope]==target)==(scope in ('recorder','exact'))]
            if not x:
                continue
            group=defaultdict(list)
            for r,v in x:
                group[r['day']].append(v)
            means=np.mean([np.mean(v,axis=0) for v in group.values()],axis=0)
            yield dict(scope=scope,value=target,hosts=len(x),days=len(group),
                       templates=len({(r['donor'],r['train'],r['laid']) for r,v in x}),
                       exact=sum(r['exact'] for r,v in x),
                       **dict(zip((*METHODS,'one_close'),means)))


if __name__=='__main__':
    rows=list(predictions(list(cases(Path(sys.argv[1])))))
    save('close-predictions',[dict(**r,level=db,pieces=p[i],
                              **dict(zip((*METHODS,'one_close'),v[:,i])))
                              for r,p,v,_ in rows for i,db in enumerate(LEVELS)])
    save('close-results',list(summarize(rows)))
