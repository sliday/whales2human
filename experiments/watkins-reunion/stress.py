"""Optional slow reanalysis of 35 alternative clocks, scored on the recording not the movement result."""
import argparse,json
from pathlib import Path
import numpy as np
from inputs import source,channels,panel
from register import activity,envelope,template,TRAIN
from core import measure

def fit_score(y,b,t,s):
    z,use=template(b,s,40,TRAIN);i=np.where(use)[0];j=i+round(40*t)
    if min(j)<0 or max(j)>=len(y):return None
    a=y[j]-np.mean(y[j])
    return float(a@z[i]/(np.linalg.norm(a)*np.linalg.norm(z[i])+1.e-15))

def go(cache,record):
    w=channels(source(cache,'7200900F.flac'));fig=panel(source(cache,'oceanusv2002wood.pdf'))
    env={k:activity(envelope(v)) for k,v in w.items()}
    best={k:v['train_NCC'] for k,v in record['pdf_chart_to_excerpt'].items()}
    c0,r0=record['combined_clock_offset_rate'];data=[]
    for dc in [-.5,-.2,-.1,0,.1,.2,.5]:
        for dr in [-.006,-.003,0,.003,.006]:
            c,r=c0+dc,r0+dr
            scores={k:fit_score(y,fig,c,r) for k,y in env.items()}
            deficit=None if None in scores.values() else max(best[k]-v for k,v in scores.items())
            fit=measure(w,c+r*fig)
            order=[]
            for z in fit:
                f=z['source_fingerprint_disparity_ms']
                x=[f[str(n)] for n in [2,4,6,8]]
                order.append(None if None in x else all(aa[0]>bb[0] for aa,bb in zip(x,x[1:])))
            data.append((dc,dr,deficit,order))
    result=[]
    for tol in [.005,.01,.03,.05,.10]:
        v=[x for x in data if x[2] is not None and x[2]<=tol]
        tests=[y for x in v for y in x[3]]
        result.append({'max_training_loss_all_mics':tol,'eligible_clocks':len(v),'falling':tests.count(True),
                       'unscorable':tests.count(None),'other_measured_order':tests.count(False)})
    v=[x for x in data if abs(x[0])<=.2];q=[y for x in v for y in x[3]]
    return {'with_calibration_tolerance':result,'wide_grid_25_clocks_3_settings_ignore_calibration':
            {'falling':q.count(True),'unscorable':q.count(None),'other_measured_order':q.count(False)},
            'note':'Engineering sensitivity levels, not confidence intervals or independent whales. Unknown is not a reversal.'}
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('cache',type=Path);a.add_argument('replay_output',type=Path)
    q=a.parse_args();print(json.dumps(go(q.cache,json.loads(q.replay_output.read_text())),indent=2))
