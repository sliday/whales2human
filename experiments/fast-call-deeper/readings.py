"""var.py S04_DIR: the frozen score under each reading the plan text allowed. Toggles:
 step  c: ceil+1 bins (frozen program) / f: floor+1 (literal text)
 mark  r: other clicks blanked at their marked time / m: at the moved position
 edge  a: 60<q<800, +60, argmax 24, HI exclusive / b: 60<=q<=800, +61, +25, HI inclusive
 tie   s: 1e-6 smoothness / n: none"""
import sys, itertools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, soundfile as sf
import echo_depth as E, score as S
from scipy.signal import butter, sosfiltfilt
from concurrent.futures import ProcessPoolExecutor
D = sys.argv[1]
def rows(x, fs, codas, marks, mark, edge):
    DT, BINS = E.DT, E.BINS
    e = np.abs(sosfiltfilt(butter(4, [5000, 14000], "bandpass", fs=fs, output="sos"), x)); b = int(round(DT * fs)); n = len(e) // b
    e = np.log10(np.sqrt((e[: n * b].reshape(n, b) ** 2).mean(1)) + 1e-7)
    x1 = 1 if edge == 'b' else 0
    def mv(t):
        k = int(t / DT); a = max(0, k - 24); return a + int(e[a:k + 24 + x1].argmax())
    others = [mv(u) if mark == 'm' else int(u / DT) for u in marks]
    out = []
    for clicks in codas:
        view = []
        for t in clicks:
            k = mv(t); w = np.full(BINS, np.nan); m = min(BINS, n - k); w[:m] = e[k:k + m]
            for u in others:
                q = u - k
                if (60 <= q <= BINS) if x1 else (60 < q < BINS):
                    w[q - 14:q + 60 + x1] = np.nan
            view.append(w)
        view = np.array(view); s = np.full(BINS, np.nan); ok = ~np.isnan(view).all(0); s[ok] = np.nanmedian(view[:, ok], 0)
        s = np.nan_to_num(np.clip(s - np.nanmedian(s[400:]), -1, 2)); c = np.zeros(BINS)
        for k in range(20, BINS - 3): c[k] = s[k:k + 3].mean() - np.median(s[k - 20:k - 5])
        out.append(c)
    return np.array(out)
def mkpath(step, tie):
    def path(rows, t):
        e = rows[:, E.LO:E.HI]; n, size = e.shape; s, back = e[0].copy(), np.zeros((n, size), int)
        for i in range(1, n):
            v = 5. * max(t[i] - t[i - 1], .5) / 1540 / E.DT
            w = min((int(np.ceil(v)) if step == 'c' else int(np.floor(v))) + 1, size - 1)
            pad = np.full(size + 2 * w, -9e9); pad[w:w + size] = s
            v = np.lib.stride_tricks.sliding_window_view(pad, 2 * w + 1)
            j = (v - np.abs(np.arange(-w, w + 1)) * (1e-6 if tie == 's' else 0)).argmax(1)
            back[i] = np.clip(np.arange(size) - w + j, 0, size - 1); s = e[i] + v[np.arange(size), j]
        k = [int(s.argmax())]
        for i in range(n - 1, 0, -1): k.append(int(back[i][k[-1]]))
        return s.max() / n, (np.array(k[::-1]) + E.LO) * E.DT * 1000
    return path
import glob; from pathlib import Path
def run(v):
    step, mark, edge, tie = v
    E.path = mkpath(step, tie); E.HI = 781 if edge == 'b' else 780
    names = [Path(p).stem for p in glob.glob(D + "/*.xls")]
    names = sorted((n for n in names if n not in S.DEV), key=lambda n: (n[:6], int(n.split("_")[-1])))
    units, a16, calls = [], [], []
    for name in names:
        every = list(S.sheet(f"{D}/{name}.xls")); x, fs = sf.read(f"{D}/{name}.flac")
        own = sorted((q[2] for q in every if len(q[2]) >= 3 and q[2][-1] < len(x) / fs - .4 and q[0] == 1), key=lambda c: c[0])
        if not own: continue
        t = np.array([c[0] for c in own]); e = rows(x, fs, own, [z for q in every for z in q[2]], mark, edge); here = []
        for i, c in enumerate(own):
            if len(c) < 5: continue
            st, d, r, b, s, n = E.read(t, e, i); here.append(("fast" if c[4] - c[0] < .5 else "slower", st, d, r, b))
            if name == 'sw140a_Coda_16' and d is not None: a16.append(f"{d:.0f}{'+' if st=='deeper' else '-'}")
        k = [h for h in here if h[1] in ("deeper", "not deeper")]
        if name not in S.UNSURE: calls += [{"start": h[0], "deeper": h[1] == "deeper"} for h in k]
        if k: units.append({"clip": name, "tag": name[:6], "number": int(name.split("_")[-1]), "start": k[0][0], "deeper": k[0][1] == "deeper", "from": k[0][2], "to": k[-1][2], "before": k[0][4]})
    m = S.trips([u for u in units if u["clip"] not in S.UNSURE])
    return ' '.join(v) + ' | ' + S.table(m) + ' | calls ' + S.table(calls) + ' | a16 ' + ' '.join(a16)
if __name__ == '__main__':
    vs = list(itertools.product('cf', 'rm', 'ab', 'sn'))
    with ProcessPoolExecutor(8) as p:
        for r in p.map(run, vs): print(r, flush=True)
