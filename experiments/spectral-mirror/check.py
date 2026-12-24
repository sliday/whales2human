"""python3 -I check.py DATA   A second measurement that shares no code with measure.py or score.py: other window, bands, noise
estimate and pulse-interval estimate. Also a plain loop for the share k. Needs numpy, scipy, soundfile, xlrd."""
import sys
from pathlib import Path
import numpy as np, soundfile, xlrd
from scipy.signal import firwin, fftconvolve
rng = np.random.default_rng(5); cases = []
for book in sorted((Path(sys.argv[1]) / "Remote").glob("*.xls")):
    x, fs = soundfile.read(book.with_suffix(".WAV")); x = x if x.ndim == 1 else x.mean(1)
    y = fftconvolve(x, firwin(801, [1200, 22000], fs=fs, pass_zero=False), "same"); sheet = xlrd.open_workbook(book).sheet_by_index(0); calls = {}
    for r in range(sheet.nrows):
        t = [c for c in sheet.row_values(r) if isinstance(c, float) and c > 0]
        if len(t) >= 4 and all(b > a for a, b in zip(t, t[1:])): calls[tuple(round(c, 2) for c in t)] = t
    edges = 1500 * 2 ** np.arange(0, 3.01, .25); freq = np.fft.rfftfreq(4096, 1 / fs); out = []
    for t in sorted(calls.values()):
        specs, back, env = [], [], []
        for c in t:
            i = int(c * fs); a = i - int(.002 * fs)
            if a < int(.06 * fs) or i + int(.02 * fs) > len(y): continue
            k = a + int(np.argmax(y[a:i + int(.004 * fs)] ** 2)); win = np.blackman(int(.004 * fs)); cut = lambda s: np.abs(np.fft.rfft(y[s:s + len(win)] * win, 4096)) ** 2
            band = lambda p: np.array([p[(freq >= l) & (freq < h)].mean() for l, h in zip(edges, edges[1:])])
            specs.append(band(cut(k - len(win) // 2))); back.append(band(np.mean([cut(k - int(m * .01 * fs)) for m in (2, 3, 4)], 0)))
            e = np.convolve(np.abs(y[k:k + int(.0075 * fs)]), np.ones(9) / 9, "same"); env.append(e / e.max())
        if len(specs) < 4: continue
        p = np.median(specs, 0); n = np.median(back, 0); snr = 10 * np.log10(p.sum() / n.sum()); d = 10 * np.log10(np.maximum(p - n, .1 * p))
        lag = np.arange(int(.0018 * fs), int(.005 * fs)); ac = lambda E: np.array([np.corrcoef(E[:-l], E[l:])[0, 1] for l in lag]); one = [lag[np.argmax(ac(e))] / fs * 1e3 for e in env]; ipi = lag[np.argmax(ac(np.mean(env, 0)))] / fs * 1e3
        out.append((t[0], t[-1], ipi, np.mean(np.abs(np.array(one) - ipi) < .06) >= .6 and snr >= 10, d - d.mean()))
    out = [o for o in out if o[3]]
    for i, p in enumerate(out):
        q = next((o for o in out[i + 1:] if abs(o[2] - p[2]) < .1), None)
        if q is None or abs(q[2] - p[2]) > .05: continue
        mid = [a for a in out if a[0] >= p[1] and a[1] <= q[0] and a[0] - p[1] <= 15 and q[0] - a[1] <= 15 and min(abs(a[2] - p[2]), abs(a[2] - q[2])) >= .1]
        for a in mid: g = a[4] - (p[4] + q[4]) / 2; cases.append((book.stem.rstrip("abc"), (q[4] - p[4]) @ g / len(mid), g @ g / len(mid)))
name = np.array([c[0] for c in cases]); n, d = np.array([c[1:] for c in cases]).T; g = sorted(set(name)); k = lambda i: n[i].sum() / d[i].sum()
b = [k(np.concatenate([np.flatnonzero(name == u) for u in rng.choice(g, len(g))])) for _ in range(4999)]
print(f"second measurement: {len(cases)} sequences, {len(g)} recordings, shift {n.sum() / d.sum():+.3f} [{np.percentile(b, 2.5):+.3f}, {np.percentile(b, 97.5):+.3f}]")
