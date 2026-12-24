"""Export only per-series numerical timing summaries, no samples or source image."""
import argparse, csv, sys
from decimal import Decimal as Dec
from pathlib import Path
import numpy as np
from scipy import signal
import core
from inputs import source, channels, panel
from register import envelope, activity, register

def main(cache):
    w = channels(source(cache, "7200900F.flac"))
    chart = panel(source(cache, "oceanusv2002wood.pdf"))
    fits = [register(activity(envelope(z)), chart) for z in w.values()]
    t = float(np.median([x["chart_zero_in_file_s"] for x in fits]))
    s = float(np.median([x["clock_ratio"] for x in fits]))
    windows = t + s * chart
    centers = windows.mean(1)
    down = [signal.resample_poly(w[k].astype(float) / 32768, 1, 2) for k in core.LABELS]
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(["setting", "series", "comparison_center_s"] +
                 [f"median_selected_arrival_{m}_s" for m in core.LABELS] +
                 [f"signed_delay_{core.LABELS[i]}{core.LABELS[j]}_ms" for i,j in core.PAIRS])
    for index, (band,db,shrink,guard) in enumerate(core.SETTINGS,1):
        filt=signal.butter(4,band,btype="bandpass",fs=core.FS,output="sos")
        ys=[signal.sosfilt(filt,z) for z in down]
        times=[core.peaks(z,windows,db,shrink,guard) for z in ys]
        for k in range(19):
            median=[format(np.median(q[k]),".6f") if len(q[k]) >= 3 else "" for q in times]
            lags=[]
            for i,j in core.PAIRS:
                f=core.median_lag(ys[i],ys[j],times[i][k],band)
                b=core.median_lag(ys[j],ys[i],times[j][k],band)
                lags.append("" if f is None or b is None else format((f-b)/2,".6f"))
            out.writerow([index,k+1,repr(float(centers[k]))]+median+lags)

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("cache",type=Path)
    main(p.parse_args().cache)
