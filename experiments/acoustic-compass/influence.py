"""Post-score check. Remove the largest date before both fitting and scoring."""
import sys
from pathlib import Path
import numpy as np
from social import audit, run
from compass import sample, scores

folder = Path(sys.argv[1])
s, _ = audit(folder)
n, _ = sample(folder / 'Supplement_data.csv')
print('Dominica max coda duration', s.Duration.max())
print('Social follow-up before five-per-tag screen', s.future.notna().sum())
for name, data in [('Norway', n), ('Dominica', s)]:
    largest = data.group.value_counts().idxmax()
    kept = data.loc[data.group != largest]
    if name == 'Dominica':
        gain = run(kept, 'sensitivity')['gain_deg']
    else:
        d = kept
        _, g = np.unique(d.group, return_inverse=True)
        theta = np.deg2rad((d.heading_whale - d.dec).to_numpy())
        z = d.depth_first / 1000
        base = np.column_stack([z,z*z,d.pitch_first,d.vspeed_mean,
                                d.state==2,d.state==4,np.log(d.duration)])
        a,b = np.log(d.ICI_first),np.log(d.ICI_med)
        both = np.column_stack([base,a,b,a*a,b*b,a*b])
        def error(x):
            return scores(x,theta,g,d.ind.to_numpy(),np.ones((1,g.max()+1))).mean()
        gain = error(base) - error(both)
    print(name, 'omitted', largest, 'retained', len(kept), 'gain in degrees', gain)
