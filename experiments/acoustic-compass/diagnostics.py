"""Post-score diagnostics, including direct two-component refits for the future model."""
import json
from pathlib import Path
import sys
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from social import audit, at_least_five
from compass import angular_gap, sample

folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path('data')
d, _ = audit(folder)
nor, _ = sample(folder / 'Supplement_data.csv')


def by_day(data, target, features, label, with_id=True, carry=None):
    """Fit real and imaginary parts directly without any rotations."""
    tags = data[label].to_numpy()
    days = data.group.to_numpy()
    truth = np.column_stack([np.cos(target),np.sin(target)])
    outcomes = []
    for day in sorted(set(days)):
        test = days == day
        train = ~test
        if with_id:
            train &= ~data.IDN.isin(data.IDN[test]).to_numpy()
        if carry is not None:
            theta = carry[test]
        elif features is None:
            center = truth[train].mean(axis=0)
            theta = np.arctan2(center[1], center[0])
        else:
            ss = StandardScaler().fit(features[train])
            reg = Ridge(alpha=10,solver='svd').fit(ss.transform(features[train]),truth[train])
            cs = reg.predict(ss.transform(features[test]))
            theta = np.arctan2(cs[:,1],cs[:,0])
        gap = angular_gap(np.rad2deg(theta - target[test]))
        outcomes.append(np.mean([gap[tags[test]==tag].mean() for tag in set(tags[test])]))
    return float(np.mean(outcomes))


report = dict(dominica_no_features=by_day(d, d['now'].to_numpy(),None,'Tag'),
              dominica_count_only=by_day(d,d['now'].to_numpy(),
                                          np.log(d.nClicks.to_numpy()[:,None]),'Tag'),
              norway_no_features=by_day(nor,np.deg2rad((nor.heading_whale-nor.dec).to_numpy()),
                                        None,'ind',False))
a = at_least_five(d[d.future.notna()])
u, v = np.log(a.ICI1), np.log(a.typical)
now = a['now'].to_numpy()
base = np.column_stack([a.depth_m/100,a.vertical_ms,a.pitch_deg,a.roll_abs_deg,
                        np.log(a.nClicks),np.cos(now),np.sin(now)])
full = np.column_stack([base,u,v,u*u,v*v,u*v])
with Path(__file__).with_name('social.json').open() as f:
    reference = json.load(f)['future']
for name, x in [('hold_deg',None),('base_deg',base),('full_deg',full)]:
    result = by_day(a,a.future.to_numpy(),x,'Tag',carry=now if x is None else None)
    assert abs(result-reference[name]) < 1e-8
    report['future_'+name] = result
print(json.dumps(report,indent=2))
