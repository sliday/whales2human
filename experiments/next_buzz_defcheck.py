"""Definition check for T-NEW next buzz: is CETI time_to_next_buzz_s start-to-start?

Usage: python3 -I experiments/next_buzz_defcheck.py DIR

Prints only outcome-definition statistics. No cue is related to any outcome.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

d = Path(sys.argv[1])
e = pd.read_csv(d / "buzz_events.csv").sort_values(["individual_id", "dive_id", "buzz_order_in_dive"])
g = e.groupby(["individual_id", "dive_id"])
nxt_start = g["buzz_start_s"].shift(-1)
nxt_order = g["buzz_order_in_dive"].shift(-1)
ok = (nxt_order == e["buzz_order_in_dive"] + 1)
s2s = (nxt_start - e["buzz_start_s"])[ok]
e2s = (nxt_start - e["buzz_end_s"])[ok]
dur = e["buzz_duration_s"][ok]
print(f"DSWP consecutive pairs {ok.sum()}")
print(f"  end-to-start wait < own duration: {(e2s < dur).mean():.3f}; min end-to-start {e2s.min():.2f} s")
print(f"  buzz_end - buzz_start vs buzz_duration_s max abs diff "
      f"{np.abs(e['buzz_end_s'] - e['buzz_start_s'] - e['buzz_duration_s']).max():.4f} s")
c = pd.read_csv(d / "buzz_features.csv")
t = c["time_to_next_buzz_s"]
m = t.notna()
print(f"CETI rows {len(c)}, with time_to_next {m.sum()}")
print(f"  time_to_next < own duration: {(t[m] < c['buzz_duration_s'][m]).mean():.3f}; "
      f"min (time_to_next - duration) {(t[m] - c['buzz_duration_s'][m]).min():.2f} s")
print(f"  lowest 5 values: DSWP start-to-start {np.round(np.sort(s2s)[:5], 2)}, "
      f"DSWP end-to-start {np.round(np.sort(e2s)[:5], 2)}, CETI time_to_next {np.round(np.sort(t[m])[:5], 2)}")
