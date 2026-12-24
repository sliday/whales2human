"""python3 -I check_hawaii.py AUDIO   The Hawaii score measured again without code from hawaii.py, measure.py or score.py."""
import csv, sys
from pathlib import Path
import numpy as np, soundfile
from scipy.signal import firwin, fftconvolve
X = Path(__file__).resolve().parent.parent; rows = lambda n: list(csv.DictReader(open(X / n)))
files = {}; [files.setdefault(r["encounter"], []).append((float(r["start"]), r["file"])) for r in rows("hawaii-codas-minutes.csv")]
ends = {r["encounter"]: [int(p) for p in r["pair"].split()] for r in rows("hawaii-codas-encounters.csv")}
calls = {}
for r in rows("near-join-calls.csv"):
    zero = min(files[r["encounter"]])[0]; t = [zero + float(r["start"])]
    for g in r["gaps_ms"].split(): t.append(t[-1] + float(g) / 1000)
    calls.setdefault(r["encounter"], []).append((t, float(r["delay_ms"])))
edges = 1500 * 2 ** np.arange(0, 3.01, .25); sound = {}
def load(name, pair):
    if name not in sound:
        x, fs = soundfile.read(Path(sys.argv[1]) / (name + ".wav")); h = firwin(801, [1200, 22000], fs=fs, pass_zero=False); sound[name] = fs, [fftconvolve(x[:, p], h, "same") for p in pair]
    return sound[name]
def spectrum(day, t):
    S, B = [], []
    for c in t:
        begin, name = max(q for q in files[day] if q[0] <= c)
        if c - begin > 59.9: continue
        fs, ears = load(name, ends[day]); i = int((c - begin) * fs); f = np.fft.rfftfreq(4096, 1 / fs); w = np.blackman(int(.004 * fs))
        if i < .06 * fs or i > len(ears[0]) - .02 * fs: continue
        s, b = [], []
        for y in ears:
            k = i - int(.004 * fs); k += int(np.argmax(y[k:i + int(.004 * fs)] ** 2)); cut = lambda a: np.abs(np.fft.rfft(y[a:a + len(w)] * w, 4096)) ** 2
            s.append(cut(k - len(w) // 2)); b.append(np.mean([cut(k - int(m * .01 * fs)) for m in (2, 3, 4)], 0))
        band = lambda p: np.array([np.mean(p, 0)[(f >= l) & (f < h)].mean() for l, h in zip(edges, edges[1:])]); S.append(band(s)); B.append(band(b))
    if len(S) < 2: return None
    p, n = np.median(S, 0), np.median(B, 0)
    if 10 * np.log10(p.sum() / n.sum()) < 6: return None
    d = 10 * np.log10(np.maximum(p - n, .1 * p)); return d - d.mean()
seq = []
for day, v in calls.items():
    v.sort(key=lambda c: c[0][0])
    for i, (t1, d1) in enumerate(v):
        nxt = [c for c in v[i + 1:] if abs(c[1] - d1) < 1][:1]
        if not nxt or abs(nxt[0][1] - d1) > .3: continue
        t2, d2 = nxt[0]; mid = [t for t, d in v if t[0] >= t1[-1] and t[-1] <= t2[0] and t[0] - t1[-1] <= 15 and t2[0] - t[-1] <= 15 and min(abs(d - d1), abs(d - d2)) >= 1]
        if not mid: continue
        p, q = spectrum(day, t1), spectrum(day, t2)
        if p is None or q is None: continue
        s = [a for a in (spectrum(day, t) for t in mid) if a is not None]
        if s: seq.append((sum((q - p) @ (a - (p + q) / 2) for a in s) / len(s), sum((a - (p + q) / 2) @ (a - (p + q) / 2) for a in s) / len(s), len(s)))
n, d, m = np.array(seq).T; rng = np.random.default_rng(1); z = (rng.choice([-1, 1], (9999, len(n))) @ n) / d.sum()
print(f"Hawaii again: {int(m.sum())} sequences, {len(n)} pairs, share {n.sum() / d.sum():+.3f}, spread {z.std():.3f}, p {(1 + (z >= n.sum() / d.sum()).sum()) / 10000:.3f}")
