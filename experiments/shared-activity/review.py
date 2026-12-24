"""Audit cross-history contributions under the existing four-state fit."""
from contextlib import redirect_stdout
import os
from pathlib import Path
from runpy import run_path
import numpy as np

with open(os.devnull,'w') as f, redirect_stdout(f):
    env = run_path(str(Path(__file__).with_name('run.py')))
rows = env['main']
symbols = env['symbols']


def evaluate(x,sep,model):
    T,p = model
    separate = np.column_stack([env['predict'](sep[i],x[:,i:i+1]) for i in (0,1)])
    joint = env['predict'](model,x)
    stats = []
    for j in range(2,len(x)):
        actual = x[j]
        forecasts = [separate[j-2]]
        for lag in (0,1,2,j):
            # One independent filter for each target role.
            w = np.full((2,4),.25)
            for i,bits in enumerate(x[:j]):
                factor = np.where(bits,p,1-p)
                w *= factor.T if i<j-lag else factor.prod(1)
                w = (w/w.sum(1,keepdims=True))@T
            forecasts.append(np.diag(w@p))
        np.testing.assert_allclose(forecasts[-1],joint[j-2]@symbols,atol=1e-12)
        probs = np.array(forecasts)
        losses = -np.log(np.where(actual,probs,1-probs))
        full = -np.log(joint[j-2,actual@[2,1]])
        steps = np.r_[losses.sum(1),full]
        delta = -np.diff(steps)
        assert np.isclose(sum(delta),steps[0]-full)
        stats.append(np.r_[steps[0],full,delta,losses[1]-losses[-1]])
    return stats


daily = {}
for day in sorted({r[0] for r in rows}):
    train = [r for r in rows if env['split'](r[0],day)]
    sep = env['train'](train)[1]
    T = np.kron(sep[0][0],sep[1][0])
    p = np.array([[sep[0][1][a,0],sep[1][1][b,0]] for a,b in symbols])
    model = env['fit']([r[2] for r in train],(T,p))
    stats = [v for r in rows if r[0]==day for v in evaluate(r[2],sep,model)]
    daily[day] = np.mean(stats,0)
    print(day,len(stats),*daily[day])
for may in [False,True]:
    a = np.array([v for d,v in daily.items() if (d.year==2018)==may])
    print('average',may,*a.mean(0))
    print('wins',may,*(a[:,2:]>0).sum(0))
