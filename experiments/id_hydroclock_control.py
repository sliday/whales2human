"""Use identical local peak searches for corresponding and displaced transients."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import runpy
import tempfile

import numpy as np
from scipy.stats import theilslopes

source = Path(__file__).with_name('id_hydroclock.py')
with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
    script = Path(tmp)/source.name
    script.write_bytes(source.read_bytes())
    g = runpy.run_path(str(script))

fs,width = g['fs'],g['width']


def scores(a,b,starts,offset,radius):
    x = g['unit'](g['tiles'](a,starts)-g['tiles'](a,starts).mean(1,keepdims=True))
    best,lag = [],[]
    for t in starts+offset:
        support = b[t-radius:t+width+radius]
        bank = np.lib.stride_tricks.sliding_window_view(support,width)
        y = g['unit'](bank-bank.mean(1,keepdims=True))
        r = abs(x@y.T)
        best.append(r.max(1))
        lag.append(r.argmax(1)-radius)
    return np.array(best).T,np.array(lag).T


for n,offset in g['offsets'].items():
    series = []
    for minute,paths in enumerate(g['files']):
        a,b = [g['base']['read'](paths[k])[1] for k in (n,n+1)]
        group = [r for r in g['peaks'] if r['device']==n and r['minute']==minute]
        times = np.array([r['query'] for r in group])
        residual = np.array([r['lag_residual'] for r in group])
        series.append((times/fs+60*minute,residual))
        for radius in (144,288):
            r,lags = scores(a,b,times-20*fs-96,offset,radius)
            di = r.diagonal()
            if radius==144:
                np.testing.assert_array_equal(lags.diagonal(),residual)
                np.testing.assert_allclose(di,abs(np.array([v['filtered_r'] for v in group])),atol=1e-10)
            other = r[~np.eye(len(group),dtype=bool)]
            best = r==r.max(1,keepdims=True)
            correct = sum(best.diagonal()/best.sum(1))
            print(n,minute,radius,len(group),'median_true median_wrong rank1 outside',
                  round(np.median(di),5),round(np.median(other),5),round(correct,5),
                  sum(abs(lags.diagonal())>144))
    (t1,r1),(t2,r2) = series
    slope = theilslopes(r1,t1).slope
    intercept = np.median(r1-slope*t1)
    errors = [np.median(abs(r2-pred)) for pred in
              (intercept+slope*t2,np.median(r1),g['calibration_data'][n][1])]
    print(n,'slopes per file, second MAE extrapolated median background',
          np.round([slope,theilslopes(r2,t2).slope,*errors],5))
