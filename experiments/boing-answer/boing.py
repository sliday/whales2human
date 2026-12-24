"""Do minke whales off Kauai time a call by the moment a neighbour's call reaches them?

usage (Python 3.11+, numpy):
  python3 -I boing.py fetch  BOINGS_CSV              # download the open table through the OBIS API
  python3 -I boing.py counts BOINGS_CSV              # supply and chance level, never the real count
  python3 -I boing.py made-up BOINGS_CSV RUNS SEED   # rule on unlinked, planted and spoiled tracks
  python3 -I boing.py score  BOINGS_CSV              # the one score
"""
import csv, hashlib, json, sys, time, urllib.request
from datetime import datetime
import numpy as np

SHA = "4e6d2568f28cdaa7708cff6d7f1b6209ede6aa2671ae12adbecbc0d1a1bab9f9"
DATASET = "a980a1b5-c77e-43ee-8548-f9a5eb506e2a"
C = 1.5                    # km/s, speed of sound in sea water
W0, W1 = 4, 19             # the window after arrival, seconds
S0, S1, STEP = 60, 300, 5  # shifts of the arrival that give the chance level, seconds, both signs
EDGE = 320                 # the listener must be on record this long before and after the arrival
NEAR, FAR = (5, 15), (45, 90)   # km
LIMIT = .10
BOOT = 2000


def fetch(path):
    rows, after = {}, None
    while True:
        u = (f"https://api.obis.org/v3/occurrence?datasetid={DATASET}&size=10000"
             "&fields=id,catalogNumber,eventDate,decimalLatitude,decimalLongitude")
        if after:
            u += "&after=" + after
        for k in range(5):
            try:
                r = json.load(urllib.request.urlopen(u, timeout=120))["results"]
                break
            except OSError as e:
                print(e)
                time.sleep(5)
        if not r:
            break
        for x in r:
            rows[int(x["catalogNumber"].split("_")[1])] = (x["eventDate"], x["decimalLatitude"], x["decimalLongitude"])
        after = r[-1]["id"]
        print(len(rows), flush=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["oid", "time_utc", "lat", "lon"])
        for k in sorted(rows):
            w.writerow([k, *rows[k]])


def load(path):
    raw = open(path, "rb").read()
    if hashlib.sha256(raw).hexdigest() != SHA:
        sys.exit("input differs from the pinned table")
    r = list(csv.DictReader(raw.decode().splitlines()))
    t = np.array([datetime.fromisoformat(x["time_utc"] + "+00:00").timestamp() for x in r])
    x = (np.array([float(q["lon"]) for q in r]) + 159.95) * 102.75
    y = (np.array([float(q["lat"]) for q in r]) - 22.55) * 110.75
    d = np.diff(t)
    cut = np.flatnonzero((d < 0) | (d > 2400)) + 1    # rows are kept track by track
    return [(t[q], x[q], y[q]) for q in np.split(np.arange(len(t)), cut)]


def pairs(tr):
    """Ordered pairs (listener, neighbour) that overlap in time, with the neighbour's calls and distances."""
    st = np.array([q[0][0] for q in tr])
    en = np.array([q[0][-1] for q in tr])
    out = []
    for i, (ta, xa, ya) in enumerate(tr):
        for j in np.flatnonzero((st < en[i]) & (en > st[i])):
            if i == j:
                continue
            tb, xb, yb = tr[j]
            d = np.hypot(np.interp(tb, ta, xa) - xb, np.interp(tb, ta, ya) - yb)
            out.append((i, j, d))
    return out


def one(ta, tb, d, lo, hi, w0=W0, w1=W1, unheard=False):
    """Observed and expected calls of the listener per arrival, and the day of each arrival."""
    m = (d >= lo) & (d < hi)
    arr = tb[m] + d[m] / C
    k = (arr - EDGE >= ta[0]) & (arr + EDGE <= ta[-1])
    arr = arr[k]
    if not len(arr):
        return None
    F = lambda z: np.searchsorted(ta, z, side="left")
    if unheard:                      # neither whale has heard the other: call times less than d/C apart
        L = np.minimum(2 * d[m][k] / C, 40)
        a, b = -L, np.zeros(len(L))
    else:
        a, b = w0, w1
    o = F(arr + b) - F(arr + a)
    e = np.zeros(len(arr))
    s = np.arange(S0, S1 + 1, STEP)
    if not unheard and w1 - w0 == 15:       # the sum over shifts telescopes
        for sign in (1, -1):
            ks = s if sign == 1 else -s[::-1]
            for u in range(3):
                e += F(arr + ks[-1] - 5 * u + w1) - F(arr + ks[0] + 5 * u + w0)
    else:
        for q in np.r_[-s, s]:
            e += F(arr + q + b) - F(arr + q + a)
    return o, e / (2 * len(s)), (arr // 86400).astype(int), arr


def tally(tr, pr, rng_km, **kw):
    """Sum observed and expected by day; also by pair and by pace of the listener."""
    O, E, D, P, fast = [], [], [], [], []
    for i, j, d in pr:
        if d.min() >= rng_km[1] or d.max() < rng_km[0]:
            continue
        r = one(tr[i][0], tr[j][0], d, *rng_km, **kw)
        if r is None:
            continue
        ta = tr[i][0]
        n = np.searchsorted(ta, r[3] + EDGE) - np.searchsorted(ta, r[3] - EDGE)
        O.append(r[0]); E.append(r[1]); D.append(r[2]); fast.append(n >= 8)
        P.append(np.full(len(r[0]), min(i, j) * 10000 + max(i, j)))
    return [np.concatenate(q) for q in (O, E, D, P, fast)]


def byday(o, e, d, days):
    k = np.searchsorted(days, d)
    return np.bincount(k, o, len(days)), np.bincount(k, e, len(days))


def ratio(o, e, W):
    b = (W @ o) / (W @ e)
    return o.sum() / e.sum(), *np.percentile(b, [2.5, 97.5])


def verdict(near, far, unh, rng):
    """near, far, unh: (observed, expected, day) per arrival. Returns the word and the numbers behind it."""
    days = np.unique(np.r_[near[2], far[2], unh[2]])
    no, ne = byday(*near[:3], days)
    fo, fe = byday(*far[:3], days)
    uo, ue = byday(*unh[:3], days)
    W = rng.multinomial(len(days), np.full(len(days), 1 / len(days)), BOOT).astype(float)
    r = ratio(no, ne, W)
    top = np.argmax(np.abs(no - ne))           # the day that moves the result most
    keep = np.arange(len(days)) != top
    r1 = ratio(no[keep], ne[keep], W[:, keep])
    f = ratio(fo, fe, W)
    q = np.percentile((W @ no) / (W @ ne) / ((W @ fo) / (W @ fe)), [2.5, 97.5])
    u = ratio(uo, ue, W)
    word = "undecided"
    if r[0] >= 1 + LIMIT and r[1] > 1 and r1[1] > 1 and q[0] > 1 and r[0] > u[0]:
        word = "answer"
    elif r[0] <= 1 - LIMIT and r[2] < 1 and r1[2] < 1 and q[1] < 1 and r[0] < u[0]:
        word = "hold"
    elif r[1] > 1 - LIMIT and r[2] < 1 + LIMIT:
        word = "no reaction of a tenth"
    return word, r, r1, f, q, u, int(days[top])


def rule(tr, pr, rng):
    return verdict(tally(tr, pr, NEAR), tally(tr, pr, FAR), tally(tr, pr, NEAR, unheard=True), rng)


# ---------- made-up tracks: every real track moved in time by its own random amount, which cuts any link ----------

def moved(tr, rng):
    return [(t + rng.integers(-900, 901), x, y) for t, x, y in tr]


def index_near(pr):
    near = {}
    for i, j, d in pr:
        if d.min() < NEAR[1]:
            near.setdefault(i, []).append((j, d))
    return near


def plant(tr, pr, rng, kind, size):
    """answer: extra calls 4 to 19 s after a heard call; hold: calls due then are given 15 s later."""
    near, new = index_near(pr), list(tr)
    for i, lst in near.items():
        ta, x, y = tr[i]
        arr = np.concatenate([(tr[j][0] + d / C)[d < NEAR[1]] for j, d in lst])
        arr = np.sort(arr[(arr > ta[0]) & (arr < ta[-1])])
        if not len(arr):
            continue
        if kind == "answer":        # as many extra calls as `size` times the calls due anyway
            rate = np.array([np.searchsorted(ta, a + EDGE) - np.searchsorted(ta, a - EDGE) for a in arr]) / (2 * EDGE)
            hit = rng.random(len(arr)) < np.minimum(size * rate * (W1 - W0), 1)
            add = arr[hit] + rng.uniform(W0, W1, hit.sum())
            t2 = np.r_[ta, add]
            k = np.argsort(t2, kind="stable")
            new[i] = (t2[k], np.r_[x, np.interp(add, ta, x)][k], np.r_[y, np.interp(add, ta, y)][k])
        else:
            k = np.searchsorted(arr, ta) - 1
            lag = np.where(k >= 0, ta - arr[np.maximum(k, 0)], 1e9)
            go = (lag >= W0) & (lag < W1) & (rng.random(len(ta)) < size)
            go[-1] = go[0] = False
            t2 = ta + 15 * go
            k = np.argsort(t2, kind="stable")
            new[i] = (t2[k], x[k], y[k])
    return new


def noisy_minutes(tr, rng):
    """Spells of 3 to 20 minutes, a third of all time, in which half of everybody's calls are missed."""
    t0 = min(t[0] for t, _, _ in tr) - 1000
    t1 = max(t[-1] for t, _, _ in tr) + 1000
    n = int((t1 - t0) / (11.5 * 60) / 2)
    gaps = rng.uniform(6, 40, n) * 60
    lens = rng.uniform(3, 20, n) * 60
    a = t0 + np.cumsum(gaps + np.r_[0, lens[:-1]])
    out = []
    for t, x, y in tr:
        k = np.searchsorted(a, t, side="right") - 1
        inside = (k >= 0) & (t < a[np.maximum(k, 0)] + lens[np.maximum(k, 0)])
        keep = ~(inside & (rng.random(len(t)) < .5))
        keep[0] = keep[-1] = True
        out.append((t[keep], x[keep], y[keep]))
    return out


PH = np.array([(a, b) for a in np.linspace(-10, 10, 4) for b in np.linspace(-29, 29, 12)])  # 48 made-up recorders


def masked(tr, pr, rng):
    """A call is lost with a chance equal to the share of recorders where another whale's call lands within 3 s of it
    and comes from nearer by, far harsher than the real finder, which needs 8 recorders of 47."""
    lost = [np.zeros((len(t), len(PH)), bool) for t, _, _ in tr]
    for i, j, d in pr:
        ta, xa, ya = tr[i]
        tb, xb, yb = tr[j]
        for off in (0, 1):
            k = np.searchsorted(tb, ta) - off
            ok = (k >= 0) & (k < len(tb))
            k = np.clip(k, 0, len(tb) - 1)
            ok &= np.abs(ta - tb[k]) < 60
            q = np.flatnonzero(ok)
            if not len(q):
                continue
            da = np.hypot(xa[q, None] - PH[:, 0], ya[q, None] - PH[:, 1])
            db = np.hypot(xb[k[q], None] - PH[:, 0], yb[k[q], None] - PH[:, 1])
            lost[i][q] |= (np.abs(ta[q, None] + da / C - tb[k[q], None] - db / C) < 3) & (db < da)
    out = []
    for (t, x, y), l in zip(tr, lost):
        keep = rng.random(len(t)) >= l.mean(1)
        keep[0] = keep[-1] = True
        out.append((t[keep], x[keep], y[keep]))
    return out


def split(tr, rng, n=20):
    """n whales with 100 calls or more appear as two tracks: each call goes to either at random, the second lies 6 km off."""
    big = [i for i, q in enumerate(tr) if len(q[0]) >= 100]
    new = list(tr)
    for i in rng.choice(big, n, replace=False):
        t, x, y = tr[i]
        m = rng.random(len(t)) < .5
        w = rng.uniform(0, 2 * np.pi)
        new[i] = (t[m], x[m], y[m])
        new.append((t[~m], x[~m] + 6 * np.cos(w), y[~m] + 6 * np.sin(w)))
    return new


def made_up(path, runs, seed):
    tr0 = load(path)
    rng = np.random.default_rng(seed)
    kinds = [("no link", 1), ("shared noisy minutes", 1), ("calls masked at the recorders", 1),
             ("20 whales split in two tracks", 1),
             ("answer +15%", .4), ("answer +20%", .4), ("hold -15%", .4), ("hold -20%", .4)]
    for name, share in kinds:
        n, words, est, un = max(1, int(runs * share)), {}, [], []
        for _ in range(n):
            tr = moved(tr0, rng)
            if name.startswith("answer") or name.startswith("hold"):
                tr = plant(tr, pairs(tr), rng, name.split()[0], int(name[-3:-1]) / 100)
            elif name.startswith("shared"):
                tr = noisy_minutes(tr, rng)
            elif name.startswith("20"):
                tr = split(tr, rng)
            elif name.startswith("calls"):
                tr = masked(tr, pairs(tr), rng)
            v = rule(tr, pairs(tr), rng)
            words[v[0]] = words.get(v[0], 0) + 1
            est.append(v[1])
            un.append(v[5][0])
        est = np.array(est)
        print(f"{name}: {n} runs, {words}; near ratio mean {est[:, 0].mean():.3f}, sd {est[:, 0].std():.3f}, "
              f"mean interval {est[:, 1].mean():.3f} to {est[:, 2].mean():.3f}, 1 outside it {np.mean((est[:, 1] > 1) | (est[:, 2] < 1)):.3f}; "
              f"not-yet-heard ratio {np.mean(un):.3f}", flush=True)


def counts(path):
    tr = load(path)
    pr = pairs(tr)
    print("calls", sum(len(t) for t, _, _ in tr), "tracks", len(tr), "shortest", min(len(t) for t, _, _ in tr))
    for km in ((3, 5), NEAR, (15, 30), (30, 45), FAR):
        o, e, d, p, f = tally(tr, pr, km)
        w = np.bincount(np.unique(d, return_inverse=True)[1], e)
        print(f"{km[0]}-{km[1]} km: calls heard {len(e)}, pairs {len(np.unique(p))}, days {len(w)}, calls due by chance {e.sum():.0f}, "
              f"of them fast listeners {e[f].sum():.0f} ({f.sum()} calls heard), fullest day {w.max() / w.sum():.2f}, "
              f"days that count {w.sum() ** 2 / (w ** 2).sum():.0f}")


def score(path):
    tr = load(path)
    pr = pairs(tr)
    rng = np.random.default_rng(2612)
    near, far = tally(tr, pr, NEAR), tally(tr, pr, FAR)
    unh = tally(tr, pr, NEAR, unheard=True)
    v = verdict(near, far, unh, rng)
    s = lambda r: f"{r[0]:.3f} ({r[1]:.3f} to {r[2]:.3f})"
    day = lambda k: datetime.fromtimestamp(k * 86400 + 43200).date()
    print("VERDICT:", v[0])
    print(f"near 5-15 km, 4-19 s after arrival: observed {near[0].sum()}, due {near[1].sum():.1f}, ratio {s(v[1])}")
    print(f"without the day that moves it most ({day(v[6])}): {s(v[2])}")
    print(f"far 45-90 km: observed {far[0].sum()}, due {far[1].sum():.1f}, ratio {s(v[3])}; near over far {v[4][0]:.3f} to {v[4][1]:.3f}")
    print(f"near, neither has heard the other: observed {unh[0].sum()}, due {unh[1].sum():.1f}, ratio {s(v[5])}")

    def line(name, t, m=None):
        o, e, d = (t[k] if m is None else t[k][m] for k in range(3))
        days = np.unique(d)
        a, b = byday(o, e, d, days)
        W = rng.multinomial(len(days), np.full(len(days), 1 / len(days)), BOOT).astype(float)
        print(f"  {name}: heard {len(o)}, days {len(days)}, observed {o.sum()}, due {e.sum():.1f}, ratio {s(ratio(a, b, W))}")

    print("planned rows that do not decide:")
    line("fast listeners (8 or more calls within 320 s either side)", near, near[4])
    line("slow listeners", near, ~near[4])
    line("0-4 s after arrival (masking possible)", tally(tr, pr, NEAR, w0=0, w1=4))
    line("19-34 s after arrival", tally(tr, pr, NEAR, w0=19, w1=34))
    line("3-5 km (one whale split in two possible)", tally(tr, pr, (3, 5)))
    line("15-30 km", tally(tr, pr, (15, 30)))
    line("30-45 km", tally(tr, pr, (30, 45)))
    season = np.array([datetime.fromtimestamp(k * 86400 + 43200).year + (datetime.fromtimestamp(k * 86400 + 43200).month > 7) for k in near[2]])
    for y in np.unique(season):
        line(f"season ending {y}", near, season == y)
    p, i = np.unique(near[3], return_inverse=True)
    top = np.argmax(np.abs(np.bincount(i, near[0] - near[1])))
    line("without the pair that moves it most", near, near[3] != p[top])


if __name__ == "__main__":
    a = sys.argv
    if len(a) < 3:
        sys.exit(__doc__)
    if a[1] == "fetch":
        fetch(a[2])
    elif a[1] == "counts":
        counts(a[2])
    elif a[1] == "made-up":
        made_up(a[2], int(a[3]), int(a[4]))
    elif a[1] == "score":
        score(a[2])
