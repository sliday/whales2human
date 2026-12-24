"""Independent static main-field check. Python 3, numpy, pandas, ppigrf==2.2.0. Pass the original CSV as argv[1]."""
import sys, hashlib
import pandas as pd
import numpy as np
import ppigrf
from datetime import datetime
assert hashlib.sha256(open(sys.argv[1], 'rb').read()).hexdigest() == "6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d"
a = pd.read_csv(sys.argv[1],parse_dates=['GMTtime'])
sel = (
    (a.GMTtime.dt.year == 2017) &
    (a.ind != "sw17_184a") &
    (a.ExposureType == 'BP') &
    (a.label == 'RC') &
    (a.pitch_first.abs() < np.pi/4) &
    (a.ClickN > 5) & (a.duration > 0) &
    (a.ClickN/a.duration <= 5) &
    a.state.isin([2,3,4]) & (a.ICI_med > 0) &
    (a.ICI_first > 0) &
    np.isfinite(a[['Lat_whale','Lon_whale','heading_whale','depth_first','ICI_med','ICI_first','pitch_first','vspeed_mean']]).all(axis=1)
)
a = a[sel].copy()
# The model is linear in its field coefficients, which in turn are interpolated in time.
# Interpolate components, not angles, between two dates within the same 2015–20 IGRF epoch.
t0, t1 = datetime(2017,1,1), datetime(2018,1,1)
frac = np.asarray((a.GMTtime - t0) / (t1 - t0))
def declination(height):
    east, north, _ = ppigrf.igrf(a.Lon_whale.to_numpy(),a.Lat_whale.to_numpy(),height,[t0,t1])
    interp = lambda comp: comp[0] + frac * (comp[1] - comp[0])
    return np.degrees(np.arctan2(interp(east),interp(north)))
a['D'] = declination(0.)
a['deep'] = declination(-a.depth_first.to_numpy()/1000.)
print(a.groupby('ind').D.agg(['size','min','mean','max','std']))
print(a.D.describe())
print('maximum change from including depth',abs(a.D-a.deep).max())
print('GMT dates',a.GMTtime.dt.date.nunique(),'deployments',a.ind.nunique())
print(a.Focal.value_counts())
