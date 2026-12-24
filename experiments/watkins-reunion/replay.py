"""Replay exactly one 1972 encounter. Outputs observations in delay space, not body coordinates."""
import argparse,json
from pathlib import Path
import numpy as np
from inputs import source,channels,panel
from register import envelope,long_envelope,activity,register
from core import measure,synthetic_check
def replay(cache,long=False):
    f = source(cache,'7200900F.flac')
    pdf = source(cache,'oceanusv2002wood.pdf')
    w=channels(f);p=panel(pdf)
    clock={k:register(activity(envelope(x)),p) for k,x in w.items()}
    t=float(np.median([v['chart_zero_in_file_s'] for v in clock.values()]))
    s=float(np.median([v['clock_ratio'] for v in clock.values()]))
    output={'same_encounter_dates':1,'demultiplexed_sample_counts':{k:len(x) for k,x in w.items()},
      'pdf_chart_to_excerpt':clock,'combined_clock_offset_rate':[t,s],
      'toy_geometry':synthetic_check(),'no_overlap_comparison':measure(w,t+s*p)}
    if long: output['long_same_encounter_control']=register(activity(long_envelope(source(cache,'7200900P.flac'))),p)
    return output
if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('cache',type=Path)
    q.add_argument('--long-check',action='store_true')
    a=q.parse_args()
    print(json.dumps(replay(a.cache,a.long_check),indent=2,allow_nan=False))
