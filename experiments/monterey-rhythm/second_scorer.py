"""Second scorer of plan.md, written from the plan's words alone, before its author read rhythm.py or finder.py.
second_scorer.py trains RAW_DIR OUT.npz dev|held       marks to trains
second_scorer.py noise  OUT.npz NOISE.json [--held]    sound levels, streamed from the public archive
second_scorer.py score  OUT.npz [NOISE.json] [--json FILE] [--held]
Needs numpy 2.3.5 and numba 0.68.1."""
import sys, os, json, glob, hashlib, datetime as dt, collections, urllib.request, urllib.error, time
import concurrent.futures as cf
import numpy as np
from numba import njit

@njit(cache=True)
def chains(t):            # t in whole units of 1/32,000 s
    n = len(t); lo = np.zeros(n + 1, np.int64); cnt = 0
    # links stored by last mark j, earlier mark i ascending
    first = np.zeros(n, np.int64)
    for j in range(n):
        lo[j] = cnt; k = 0 if j == 0 else first[j - 1]
        while t[j] - t[k] > 80000: k += 1
        first[j] = k
        while k < j and t[j] - t[k] >= 11200: cnt += 1; k += 1
    lo[n] = cnt
    I = np.zeros(cnt, np.int64); J = np.zeros(cnt, np.int64); S = np.full(cnt, 1000000); P = np.full(cnt, -1)
    for j in range(n):
        for m in range(lo[j], lo[j + 1]):
            i = first[j] + m - lo[j]; I[m] = i; J[m] = j; g = np.log(t[j] - t[i])
            for q in range(lo[i], lo[i + 1]):        # h ascending: strict > keeps the earlier h
                d = (g - np.log(t[i] - t[I[q]])) / 0.15
                if -1 < d < 1:
                    s = S[q] + 1000000 - int(np.round(d * d * 1000000))
                    if s > S[m]: S[m] = s; P[m] = q
    return I, J, S, P

def trains_of(t):
    if len(t) < 20: return []
    I, J, S, P = chains(t); k = np.flatnonzero(S >= 6000000)
    k = k[np.lexsort((I[k], J[k], -S[k]))]; used = np.zeros(len(t), bool); out = []
    for m in k:
        if used[J[m]]: continue
        c = [J[m]]; q = m
        while q >= 0 and not used[I[q]]: c.append(I[q]); q = P[q]
        if len(c) >= 12: c = np.array(c[::-1]); used[c] = True; out.append(c)
    return out

def one(p):
    seen = set(); head = None
    for l in open(p, encoding="utf-8", errors="replace"):
        f = l.rstrip("\r\n").split("\t")
        if head is None: head = f; v = f.index("View"); b = f.index("Begin Time (s)"); continue
        if len(f) > max(v, b) and f[v].startswith("Spectrogram"): seen.add(float(f[b]))
    t = np.array(sorted(seen)); u = np.rint(t * 32000).astype(np.int64); assert np.abs(t * 32000 - u).max(initial=0) < 1e-3, p; n = os.path.basename(p)
    t0 = dt.datetime.strptime(n[5:20], "%Y%m%dT%H%M%S").replace(tzinfo=dt.timezone.utc).timestamp(); out = []
    for c in trains_of(u):
        z = u[c]; x = z / 32000; G = np.diff(z); g = G / 32000; lg = np.log(g); wob = np.median(np.abs(np.diff(lg)))
        if len(c) < 20 or not wob < 0.05: continue
        if not (c[-1] - c[0] + 1 - len(c)) * 32000 < z[-1] - z[0]: continue
        mid = z[1:] + z[:-1]; w = 2 * u; r = np.searchsorted(w, mid)
        near = np.minimum(np.abs(w[np.minimum(r, len(w) - 1)] - mid), np.abs(w[np.maximum(r - 1, 0)] - mid))
        if not 5 * np.sum(20 * near < 3 * G) < 2 * len(G): continue
        a = np.arange(len(x)); res = x - np.polyval(np.polyfit(a, x - x[0], 1), a) - x[0]
        out.append((t0 + x[0], np.median(g), wob, res.std(), len(x)))
    return out

def load(path, steady=False):
    T = np.load(path)["T"]; allT = len(T)
    if steady: T = T[T[:, 2] >= 0.01]
    day = T[:, 0] // 86400; mach = T[:, 3] < 0.005; bad = mach.copy()
    for m in np.flatnonzero(mach): bad |= (day == day[m]) & (np.abs(np.log(T[:, 1] / T[m, 1])) < 0.01)
    return T[~bad], allT, int(bad.sum())

def hours(T):
    d = collections.defaultdict(list)
    for r in T: d[int(r[0] // 3600)].append(np.log(r[1]))
    return {h: float(np.exp(np.median(v))) for h, v in sorted(d.items())}

def visits(H, held):
    v = []
    for h in H:
        if v and h // 24 - v[-1][-1] // 24 <= 2: v[-1].append(h)
        else: v.append([h])
    cut = int(dt.datetime(2019, 1, 1, tzinfo=dt.timezone.utc).timestamp() // 3600)
    return [x for x in v if not held or x[0] >= cut]

def sun(h, lat=36.7125, lon=-122.187):                # Meeus, low precision, true height of the centre
    n = (h + 0.5) / 24 + 2440587.5 - 2451545.0; T = n / 36525; r = np.pi / 180
    L = 280.46646 + 36000.76983 * T + .0003032 * T * T; M = (357.52911 + 35999.05029 * T - .0001537 * T * T) * r
    C = (1.914602 - .004817 * T) * np.sin(M) + (.019993 - .000101 * T) * np.sin(2 * M) + .000289 * np.sin(3 * M)
    om = (125.04 - 1934.136 * T) * r; lam = (L + C - .00569 - .00478 * np.sin(om)) * r
    eps = (23.439291 - .0130042 * T + .00256 * np.cos(om)) * r
    ra = np.arctan2(np.cos(eps) * np.sin(lam), np.cos(lam)); de = np.arcsin(np.sin(eps) * np.sin(lam))
    ha = (280.46061837 + 360.98564736629 * n + lon) * r - ra
    return float(np.arcsin(np.sin(lat * r) * np.sin(de) + np.cos(lat * r) * np.cos(de) * np.cos(ha)) / r)

def result(H, V, border=800000, noise=None):
    out = {}
    for v in V:
        N = [h for h in v if sun(h) < -12]; D = [h for h in v if sun(h) > 0]
        slow = {h: float(round(H[h] * 1e6) >= border) for h in v}; x = []; served = set()
        for n in N:
            d = [k for k in D if abs(k - n) <= 14 and (noise is None or (noise.get(n) is not None and noise.get(k) is not None and abs(noise[n] - noise[k]) <= 2))]
            if d: x.append(slow[n] - np.mean([slow[k] for k in d])); served |= set(d)
        if len(x) >= 2 and len(served) >= 2: out[dt.datetime.fromtimestamp(v[0] * 3600, dt.timezone.utc).strftime("%Y-%m-%d")] = float(np.mean(x))
    return out

def line(name, r):
    d = np.array(list(r.values())); n = len(d)
    if not n: print(name, "no usable visit"); return None
    s = np.random.default_rng(1222).choice([-1, 1], (20000, n)) @ d
    p = (1 + np.sum(np.abs(s) >= abs(d.sum()) - 1e-9)) / 20001
    b = np.random.default_rng(1222).choice(d, (20000, n)).mean(1); lo, hi = np.percentile(b, [2.5, 97.5])
    print(f"{name:28s} visits {n} mean {d.mean():+.6f} ({lo:+.4f} to {hi:+.4f}) p {p:.5f} lower {np.sum(d < -1e-12)} higher {np.sum(d > 1e-12)} median {np.median(d):+.4f}")
    return dict(n=n, mean=float(d.mean()), lo=float(lo), hi=float(hi), p=float(p))

def get(url, a, b):
    for k in range(6):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={a}-{b}"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code in (404, 416): return None
            err = e
        except Exception as e: err = e
        time.sleep(2 + 2 * k)
    raise SystemExit(f"download failed {url} {err}")

def level(h):
    d = dt.datetime.fromtimestamp(h * 3600, dt.timezone.utc); o = []
    u = f"https://pacific-sound-16khz.s3.amazonaws.com/{d:%Y/%m}/MARS-{d:%Y%m%d}T000000Z-16kHz.wav"
    hd = get(u, 0, 4095)
    if hd is None: return h, None
    f = hd.find(b"fmt "); ch = int.from_bytes(hd[f+10:f+12], "little"); sr = int.from_bytes(hd[f+12:f+16], "little"); by = int.from_bytes(hd[f+22:f+24], "little") // 8; s0 = hd.find(b"data") + 8
    assert ch == 1 and sr == 16000 and s0 > 8, (u, ch, sr)
    for m in (10, 30, 50):
        a = s0 + ((d.hour * 60 + m) * 60 * sr) * by; q = get(u, a, a + 10 * sr * by - 1)
        if q is None or len(q) < 10 * sr * by: continue
        w = np.frombuffer(q, np.uint8).reshape(-1, by)
        x = np.zeros((len(w), 4), np.uint8); x[:, 4 - by:] = w; x = x.view("<i4").ravel() / 2.0 ** 31
        fr = np.lib.stride_tricks.sliding_window_view(x, 512)[::512] * np.hanning(512)
        pw = (np.abs(np.fft.rfft(fr, axis=1)[:, 45:129]) ** 2).sum(1); q20 = np.percentile(pw, 20)
        if q20 > 0: o.append(10 * np.log10(q20))
    return h, float(np.median(o)) if o else None

if __name__ == "__main__":
    A = sys.argv; opt = lambda k, d=None: A[A.index(k) + 1] if k in A else d; held = "--held" in A
    if A[1] == "trains":
        want = [l.split() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tables.txt"))]
        want = {n: h for h, n in want if (n[5:13] > "20181210" if A[4] == "held" else n[5:13] <= "20181210")}
        have = {os.path.basename(p): p for p in glob.glob(A[2] + "/MARS*")}
        assert set(have) == set(want), (len(have), len(want))
        for n, p in have.items(): b = open(p, "rb").read(); assert hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest() == want[n], n
        with cf.ProcessPoolExecutor(3) as e: T = [r for x in e.map(one, [have[n] for n in sorted(have)], chunksize=8) for r in x]
        np.savez(A[3], T=np.array(T)); print("tables", len(have), "trains that count", len(T))
    elif A[1] == "noise":
        T, _, _ = load(A[2]); H = hours(T); V = visits(H, held); hh = sorted({h for v in V for h in v if sun(h) < -12 or sun(h) > 0})
        with cf.ThreadPoolExecutor(8) as e: r = dict(e.map(level, hh))
        json.dump(r, open(A[3], "w")); print("hours", len(hh), "with sound", sum(x is not None for x in r.values()))
    else:
        T, n, bad = load(A[2]); print("trains", n, "machines out", bad, "dates", len({x // 86400 for x in T[:, 0]}))
        H = hours(T); V = visits(H, held); print("hours", len(H), "visits", len(V)); R = {}
        main = result(H, V); R["main"] = line("share slow", main); R["visit"] = main
        if len(A) > 3 and A[3].endswith(".json"):
            N = {int(k): v for k, v in json.load(open(A[3])).items()}
            q = result(H, V, noise=N); R["noise"] = line("noise within 2 dB", q); R["noise_visit"] = q
        T1, _, b1 = load(A[2], True); H1 = hours(T1); R["steady"] = line("without 1% trains", result(H1, visits(H1, held)))
        R["b07"] = line("border 0.7", result(H, V, 700000)); R["b09"] = line("border 0.9", result(H, V, 900000))
        if opt("--json"): json.dump(R, open(opt("--json"), "w"), indent=1)
