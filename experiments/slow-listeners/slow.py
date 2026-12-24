"""Do hunting sperm whales react when another whale begins to make slow clicks?

    python3 slow.py clicks recordings.csv WORK        from the audio: clicks with directions, one file for each recording, about 6 MB of sound each, not kept
    python3 slow.py table WORK SEASON OUT             bouts, listeners and recordings of one season, written to OUT-bouts.csv, OUT-listeners.csv, OUT-recordings.csv
    python3 slow.py score OUT [OUT ...]               the rules of plan.md
    python3 slow.py plant OUT [OUT ...]               the same score after silencing a share of the listeners by hand

A bout is a row of five slow clicks or more from one direction. A listener is a whale with usual clicks at least 15 degrees away from every bout of the recording."""
import csv
import json
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
import lander

BIN = 5                       # s
AWAY = 15                     # degrees between a listener, or a second caller, and the caller
WINDOW = 60                   # s before and after the beginning of a bout
QUIET = 90                    # s between the beginnings of two bouts that count apart
MARGIN = 0.04                 # share of time clicking
W = {}                        # recording: whales with usual clicks, noise
turn = lambda x: (x + 180) % 360 - 180


# ------------------------------------------------------------------ from clicks to bouts and listeners
def events(t, s, low, a):
    """Clicks less than 0.7 s apart are one event: a click with its echoes, or a piece of a usual train"""
    c = np.flatnonzero(np.diff(t) > 0.7) + 1
    first, last = np.r_[0, c], np.r_[c, len(t)]
    top = np.array([i + s[i:j].argmax() for i, j in zip(first, last)])
    return t[first], t[last - 1], s[top], low[top], a[top]


def bouts(t, az, snr, low, jitter=None):
    """Rows: begin, end, clicks, usual gap, scatter of the gap, bearing, SNR, share of energy below 4 kHz"""
    out = []
    for g in np.arange(-180, 180, 4.0):
        m = abs(turn(az - g)) < 6
        if m.sum() < 5:
            continue
        b, e, s, l, a = events(t[m], snr[m], low[m], az[m])
        gap = np.r_[99, b[1:] - e[:-1]]
        ok = (e - b < 0.6) & (gap > 2.5) & (np.r_[gap[1:], 99] > 2.5) & (l > 0.55) & (abs(turn(a - g)) < 4)
        x = b[ok]
        if len(x) < 5:
            continue
        if jitter is not None:
            x = np.sort(x + jitter.uniform(-2, 2, len(x)))
        for i in np.split(np.arange(len(x)), np.flatnonzero(np.diff(x) > 20) + 1):
            if len(i) < 5:
                continue
            d = np.diff(x[i])
            u = np.log(d[(d > 3.5) & (d < 9)])
            if len(u) < 4 or len(u) < 0.5 * len(d):
                continue
            r = u - np.array([np.median(u[max(0, k - 2):k + 3]) for k in range(len(u))])
            scatter = np.sqrt(np.mean(np.minimum(abs(r), 0.4) ** 2))
            out.append((x[i[0]], x[i[-1]], len(i), np.exp(np.median(u)), scatter, turn(g + np.median(turn(a[ok][i] - g))), np.median(s[ok][i]), np.median(l[ok][i])))
    out.sort(key=lambda v: (v[4] > 0.12, -v[2]))
    keep = []
    for v in out:
        if not any(abs(turn(v[5] - y[5])) < 10 and v[0] < y[1] + 20 and y[0] < v[1] + 20 for y in keep):
            keep.append(v)
    return [v for v in keep if v[4] < 0.12 and 4.3 < v[3] < 8]


def listeners(t, az, callers):
    """Click times of every direction with usual clicks, 13 degrees apart or more"""
    m = np.ones(len(t), bool)
    for b in callers:
        m &= abs(turn(az - b)) > AWAY
    t, az = t[m], az[m]
    g, out = np.arange(-180, 180, 1.0), []
    n = (abs(turn(az[:, None] - g)) < 6).sum(0) if len(t) else np.zeros(1)
    while n.max() >= 30:
        c = g[n.argmax()]
        x = np.sort(t[abs(turn(az - c)) < 6])
        d = np.diff(x)
        if ((d > 0.25) & (d < 1.6)).sum() >= 20:
            out.append((c, x))
        n[abs(turn(g - c)) < 13] = 0
    return out


def pace(x, seconds):
    """Middle of the steady intervals in every 10 s, in ms, 0 if fewer than three"""
    d = np.diff(x)
    ok = (d > 0.25) & (d < 1.6)
    k = ok[1:] & ok[:-1] & (abs(np.diff(d)) < 0.2 * d[1:])
    t, d = x[2:][k], d[1:][k]
    return [int(1000 * np.median(d[(t >= a) & (t < a + 10)])) if ((t >= a) & (t < a + 10)).sum() >= 3 else 0 for a in range(0, seconds, 10)]


def recording(a):
    path, cal, jitter = a
    z = np.load(path)
    d, seconds = z["d"], len(z["noise"])
    noise = float(np.median(z["noise"]))
    if len(d) < 5:
        return path.stem, seconds, [], [], 0, noise
    d, u = lander.directions(d, cal, 11.8)
    if len(d) < 5:
        return path.stem, seconds, [], [], 0, noise
    t, az = d[:, 0].astype(float), lander.azel(u, cal["up"])[0]
    b = bouts(t, az, d[:, 1], d[:, 9], jitter)
    heard = []
    if b:
        own = []
        for v in b:                                                           # usual clicks from the direction of the caller, a check of the method
            x = np.sort(t[abs(turn(az - v[5])) < 6])
            i = np.diff(x)
            near = (np.r_[9, i] < 1.6) | (np.r_[i, 9] < 1.6)
            i = np.minimum(np.r_[9, i], np.r_[i, 9])
            own.append((v[5], x[near & (i > 0.25)], "caller"))
        heard = [(c, x, "listener") for c, x in listeners(t, az, [v[5] for v in b])] + own
        n = lambda x: "".join(np.base_repr(min(k, 35), 36) for k in np.histogram(x, np.arange(0, seconds + BIN, BIN))[0])
        heard = [(who, c, n(x), " ".join(map(str, pace(x, seconds)))) for c, x, who in heard]
    return path.stem, seconds, b, heard, len(listeners(t, az, [])), noise


def table(work, season, out, jitter=False):
    cal = {k: np.array(v) for k, v in json.loads((HERE / "array.json").read_text())[season].items()}
    jobs = [(p, cal, np.random.default_rng(k) if jitter else None) for k, p in enumerate(sorted(Path(work).glob("clicks/*.npz")))]
    with Pool(4) as p:
        rows = p.map(recording, jobs, chunksize=20)
    if jitter:
        print(season, "bouts after moving every slow click by up to 2 s:", sum(len(r[2]) for r in rows))
        return
    with open(out + "-recordings.csv", "w") as f, open(out + "-bouts.csv", "w") as g, open(out + "-listeners.csv", "w") as h:
        f.write("recording,seconds,whales,noise\n")
        g.write("recording,begin,end,clicks,gap,scatter,bearing,snr,low\n")
        h.write("recording,who,bearing,clicks_in_5s,pace_in_10s_ms\n")
        for name, seconds, b, heard, whales, noise in rows:
            f.write(f"{name},{seconds},{whales},{noise:.1f}\n")
            for v in b:
                g.write(f"{name},{v[0]:.2f},{v[1]:.2f},{v[2]},{v[3]:.2f},{v[4]:.3f},{v[5]:.1f},{v[6]:.1f},{v[7]:.2f}\n")
            for who, c, n, q in heard:
                h.write(f"{name},{who},{c:.1f},{n},{q}\n")
    print(season, len(rows), "recordings,", sum(len(r[2]) for r in rows), "bouts in", sum(bool(r[2]) for r in rows))


# ------------------------------------------------------------------ the score
def minute(name):
    d, t = re.search(r"(\d{8})T(\d{6})", name).groups()
    return int(np.datetime64(f"{d[:4]}-{d[4:6]}-{d[6:]}T{t[:2]}:{t[2:4]}").astype("datetime64[m]").astype(int))


def read(outs):
    R, B, L = {}, {}, {}
    W.clear()
    for o in outs:
        for r in csv.DictReader(open(o + "-recordings.csv")):
            R[r["recording"]] = int(r["seconds"])
            W[r["recording"]] = int(r["whales"]), float(r["noise"])
        for r in csv.DictReader(open(o + "-bouts.csv")):
            B.setdefault(r["recording"], []).append({k: float(v) for k, v in r.items() if k != "recording"})
        for r in csv.DictReader(open(o + "-listeners.csv")):
            L.setdefault(r["recording"], []).append((r["who"], float(r["bearing"]), np.array([int(c, 36) for c in r["clicks_in_5s"]]), np.array(r["pace_in_10s_ms"].split(), int)))
    return R, B, L


def beginnings(R, B, window):
    """Bouts that begin at least one window from both ends of the recording and 90 s after the bout before"""
    for name, b in B.items():
        last = -1e9
        for v in sorted(b, key=lambda v: v["begin"]):
            if v["begin"] - last > QUIET and window <= v["begin"] <= R[name] - window:
                yield name, v
            last = v["begin"]


def interval(week, x, y=None, reps=4000):
    """Sum of x over sum of y, whole weeks drawn"""
    u, i = np.unique(week, return_inverse=True)
    N, M = np.bincount(i, x), np.bincount(i, np.ones(len(x)) if y is None else y)
    k = np.random.default_rng(0).integers(0, len(u), (reps, len(u)))
    return N.sum() / M.sum(), np.percentile(N[k].sum(1) / M[k].sum(1), [2.5, 97.5]), len(u)


def exposures(R, B, L, who="listener", window=WINDOW, chance=None, plant=0.0, rng=None):
    out = []
    for name, v in beginnings(R, B, window):
        at = v["begin"] if chance is None else chance.uniform(window, R[name] - window)
        i, k = int(round(at / BIN)), window // BIN
        for w, c, n, q in L.get(name, []):
            if w != who or (who == "caller" and abs(turn(c - v["bearing"])) > 0.1):
                continue
            on = (n >= 2).astype(float)
            a, b = on[i - k:i], on[i:i + k]
            if plant and rng.random() < plant:
                b = 0 * b
            j = int(round(at / 10))
            p, s = q[max(0, j - window // 10):j], q[j:j + window // 10]
            p, s = p[p > 0], s[s > 0]
            change = np.log(np.median(s) / np.median(p)) if min(len(p), len(s)) >= 2 else np.nan
            out.append((minute(name) // 10080, a.mean(), b.mean(), np.clip(change, -0.3, 0.3), v["snr"]))
    return np.array(out)


def answers(R, B):
    """For every bout: does another whale slow-click in the same recording, and in those that begin 15 to 45 minutes before or after"""
    names = sorted(R)
    t = np.array([minute(n) for n in names])
    out = []
    for name, b in B.items():
        near = [names[j] for j in np.flatnonzero((abs(t - minute(name)) >= 15) & (abs(t - minute(name)) <= 45))]
        for v in b:
            other = lambda n: any(abs(turn(w["bearing"] - v["bearing"])) > AWAY for w in B.get(n, []))
            out.append((minute(name) // 10080, other(name), sum(map(other, near)), len(near)))
    return np.array(out, float)


def later(R, B):
    """Whales with usual clicks some hours later, beyond the number now, in the last 6 and 24 hours, the noise and the time of day. Hours without a recording had too few clicks to be read and count as 0."""
    out = []
    for season in sorted({n.split(".")[0] for n in R}):
        names = [n for n in R if n.startswith(season)]
        h = np.array([minute(n) // 60 for n in names])
        H = np.arange(h.min(), h.max() + 1)
        n = np.bincount(h - H[0], minlength=len(H))
        mean = lambda v: np.bincount(h - H[0], v, len(H)) / np.maximum(n, 1)
        N, Z = mean([W[x][0] for x in names]), mean([W[x][1] for x in names])
        S = np.bincount(h - H[0], [x in B for x in names], len(H)) > 0
        k = np.flatnonzero(n)
        k = k[(k > 24) & (k < len(H) - 26)]
        day = (H[k] % 24) * np.pi / 12
        X = np.c_[N[k], N[k] == 0, [N[i - 6:i].mean() for i in k], [N[i - 24:i].mean() for i in k], Z[k], np.sin(day), np.cos(day), S[k]]
        Y = np.array([[N[i + a:i + b].mean() for a, b in ((1, 3), (3, 8), (8, 25))] for i in k])
        out.append((H[k] // 168, X - X.mean(0), Y - Y.mean(0), Y))
    week, X, Y, raw = (np.concatenate([o[i] for o in out]) for i in range(4))
    f = lambda i: np.linalg.lstsq(X[i], Y[i], rcond=None)[0][-1]
    u, rng = np.unique(week), np.random.default_rng(0)
    idx = [np.flatnonzero(week == v) for v in u]
    bs = np.percentile([f(np.concatenate([idx[i] for i in rng.integers(0, len(u), len(u))])) for _ in range(1000)], [2.5, 97.5], 0)
    for j, name in enumerate(("1 to 2", "3 to 7", "8 to 24")):
        show(f"hunting whales {name} hours after a bout", f(np.arange(len(X)))[j], bs[:, j], f"{raw[:, j].mean():.2f} whales on average")


def show(name, s, c, more):
    print(f"  {name:46s} {s:+.3f}  95% [{c[0]:+.3f}, {c[1]:+.3f}]  {more}")


def score(outs):
    R, B, L = read(outs)
    print(f"{len(R)} recordings, {sum(map(len, B.values()))} bouts in {len(B)} recordings on {len({n.split('.')[1][:8] for n in B})} days")
    x = exposures(R, B, L)
    s, c, w = interval(x[:, 0], x[:, 2] - x[:, 1])
    show("1. listeners, clicking after minus before", s, c, f"{len(x)} listeners at {len(list(beginnings(R, B, WINDOW)))} beginnings, {w} weeks. Before: {x[:, 1].mean():.3f} of the time")
    rng = np.random.default_rng(1)
    null = np.array([np.subtract(*exposures(R, B, L, chance=rng)[:, [2, 1]].mean(0)) for _ in range(200)])
    print(f"     random moments of the same recordings       {null.mean():+.3f}, 95% of them between {np.percentile(null, 2.5):+.3f} and {np.percentile(null, 97.5):+.3f}")
    inside = c[0] > -MARGIN and c[1] < MARGIN
    print("    ->", "THEY GO ON HUNTING, no change of more than 0.04" if inside else "A REACTION" if (c[0] > 0 or c[1] < 0) and not np.percentile(null, 2.5) <= s <= np.percentile(null, 97.5) else "open")
    a = answers(R, B)
    f = lambda k: a[k, 1].sum() / len(a[k]) - a[k, 2].sum() / a[k, 3].sum()
    u = np.unique(a[:, 0])
    idx = [np.flatnonzero(a[:, 0] == v) for v in u]
    rng = np.random.default_rng(0)
    bs = np.percentile([f(np.concatenate([idx[i] for i in rng.integers(0, len(u), len(u))])) for _ in range(4000)], [2.5, 97.5])
    same, near = a[:, 1].mean(), a[:, 2].sum() / a[:, 3].sum()
    show("2. another slow clicker, same minus next recording", f(np.arange(len(a))), bs, f"{same:.3f} against {near:.3f}, {len(a)} bouts, {len(u)} weeks")
    print("    ->", "ANSWERED" if bs[0] > 0 else "NOT ANSWERED, at most half as often again" if bs[1] < near / 2 else "open")
    print("Without a vote")
    show("the caller's own usual clicks, after minus before", *(lambda y: interval(y[:, 0], y[:, 2] - y[:, 1])[:2])(exposures(R, B, L, "caller")), "a whale that does change")
    y = exposures(R, B, L, window=30)
    show("30 s before and after", *interval(y[:, 0], y[:, 2] - y[:, 1])[:2], f"{len(y)} listeners")
    y = exposures(R, B, L, window=120)
    show("120 s before and after", *interval(y[:, 0], y[:, 2] - y[:, 1])[:2], f"{len(y)} listeners")
    k = x[:, 1] >= 0.25
    show("listeners that clicked a quarter of the time", *interval(x[k, 0], x[k, 2] - x[k, 1])[:2], f"{k.sum()}. Random moments {np.mean([(lambda z: (z[z[:, 1] >= 0.25, 2] - z[z[:, 1] >= 0.25, 1]).mean())(exposures(R, B, L, chance=rng)) for _ in range(50)]):+.3f}")
    k = x[:, 4] > np.median(x[:, 4])
    show("the louder half of the callers", *interval(x[k, 0], x[k, 2] - x[k, 1])[:2], f"{k.sum()} listeners")
    k = np.isfinite(x[:, 3])
    show("pace of the listeners, change of its logarithm", *interval(x[k, 0], x[k, 3])[:2], f"{k.sum()} listeners")


    later(R, B)


def plant(outs):
    R, B, L = read(outs)
    for share in (0.05, 0.1, 0.15, 0.2, 0.3):
        r = []
        for seed in range(100):
            x = exposures(R, B, L, plant=share, rng=np.random.default_rng(seed))
            s, c, _ = interval(x[:, 0], x[:, 2] - x[:, 1], reps=400)
            r.append((s, c[1] < 0, c[0] > -MARGIN and c[1] < MARGIN))
        r = np.array(r)
        print(f"  {share:.0%} of the listeners fall silent for a minute: {r[:, 0].mean():+.3f}, interval below 0 in {r[:, 1].mean():.0%}, called 'go on hunting' in {r[:, 2].mean():.0%}")


# ------------------------------------------------------------------ from the audio
FOLDER = dict(AMAR511="aeon1/aeon_aeon1_amar511", AMAR700="aeon1-nec/aeon_aeon1-nec_amar700", AMAR370="aeon1-nec/aeon_aeon1-nec_amar370")


def clicks(a):
    recording, target = a
    amar = recording.split(".")[0]
    name = f"aeon/audio/{FOLDER[amar]}.1-2-3-4.16000/audio/{recording}.{'wav' if amar == 'AMAR511' else 'flac'}"
    if not target.exists():
        x = lander.load(name)
        silent, nf = lander.quiet(x, lander.SOS)
        d = np.zeros((0, 10))
        if not silent:
            d, nf = lander.detect(x)
            d = lander.usable(d)
        np.savez(target, d=d.astype("f4"), noise=(10 * np.log10(nf + 1e-20)).astype("f4"))


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "clicks":
        (Path(a[1]) / "clicks").mkdir(parents=True, exist_ok=True)
        with Pool(4) as p:
            p.map(clicks, [(r["recording"], Path(a[1]) / "clicks" / (r["recording"] + ".npz")) for r in csv.DictReader(open(a[0]))], chunksize=4)
    elif what in ("table", "false"):
        table(a[0], a[1], a[2] if what == "table" else None, what == "false")
    else:
        {"score": score, "plant": plant}[what](a)
