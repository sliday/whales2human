#!/usr/bin/env python3
"""Does the count hang on where the bins of 2 ms begin? The plan does not say where, and T-2054 turned on
such a choice. Reads every call that passes the checks again, with bins that begin 0 to 1.9 ms later, and
counts anew each time. Prints counts, so it is run after the count.

    python3 grid.py calls.csv,calls_weak.csv DIRECTORY_WITH_SAVED_SOUND [STEP IN SAMPLES OF 0.1 MS]
"""
import csv, os, sys, warnings
import numpy as np, soundfile as sf
from multiprocessing import Pool
import recount, scan as m, score as count


def again(job):
    """The row of the call as read with each start of the bins."""
    warnings.filterwarnings("ignore"); r, sound, starts = job; at = float(r["at_s"]); x = sf.read(os.path.join(sound, f"{r['file']}_{at:.2f}.flac"), dtype="float32")[0]; begins = at - min(m.REACH, at % (m.BLOCK / m.FS))
    tab = m.timetable(recount.fetch(recount.address(r["recorder"], r["file"]), 0, 400000))[0]
    def clock(u): k = np.searchsorted(tab[:, 0], np.asarray(u) + begins, side="right") - 1; return tab[k, 1] + u + begins - tab[k, 0]
    y = m.sosfilt(m.BAND, x).astype("f4"); t, s = m.clicks(y); C = [c for c in m.codas(t, s) if abs(c[0][0] + begins - at) < .005]; out = []
    near = np.array([s[i] >= m.FOLLOW_DB and s[i] >= s[np.searchsorted(t, t[i] - .03):np.searchsorted(t, t[i] + .03)].max() for i in range(len(t))])
    if len(C) != 1: return [None] * len(starts)
    T, S = C[0]
    for k in starts:
        d = k / m.FS; L = m.levels(y[k:]); e, n = (m.line(L, t - d, s, t[near] - d, s[near], clock(t[near]), T - d, S, float(clock(T.mean())), sign).get("after", {}) for sign in (1, -1)); span = e.get("span", ["", ""])
        out.append(dict(r, after_n=e.get("n", 0), after_from_s=span[0], after_to_s=span[1], after_delay_ms=e.get("d", ""), after_v=e.get("v", ""), after_z=e.get("z", ""), after_null_z=n.get("z", "")))
    return out


def main(tables, sound, step=2):
    rows = [r for f in tables.split(",") for r in csv.DictReader(open(f)) if int(r["near"]) >= count.BOUT and count.whale(r)]; have = [r for r in rows if os.path.exists(os.path.join(sound, f"{r['file']}_{float(r['at_s']):.2f}.flac"))]
    starts = list(range(0, 20, int(step)))
    with Pool(int(os.environ.get("PROCESSES", 4))) as p: A = p.map(again, [(r, sound, starts) for r in have], 4)
    lost = sum(a[0] is None for a in A); print(f"{len(rows)} calls in company pass the checks, {len(have)} with saved sound, {lost} not found again\nbins begin  encounters  fast starts  slower starts  verdict")
    for i, k in enumerate(starts):
        S = [a[i] for a in A if a[i] and count.readable(a[i])]; E = count.encounters(S); a, n, c, q = count.table(count.firsts(E)); v, p = count.verdict(a, n, c, q)
        print(f"  {k / 10:.1f} ms    {len(E):3d}         {a:2d} of {n:2d}     {c:2d} of {q:2d}       {v}, p {p:.2g}")


if __name__ == "__main__":
    main(*sys.argv[1:])
