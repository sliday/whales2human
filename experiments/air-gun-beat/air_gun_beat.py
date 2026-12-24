"""Does an air-gun shot move a hunting sperm whale's next click? See plan.md.

  python3 -I air_gun_beat.py --self-test                       finds made-up shots and clicks, no download
  python3 -I air_gun_beat.py --scan development|test OUT       stream the recordings, keep shots and clicks (hours)
  python3 -I air_gun_beat.py --score OUT                       the verdict, from what --scan kept

Needs numpy, scipy and soundfile. A scan can be stopped and started again.
"""

import argparse
import concurrent.futures
import csv
import datetime
import gzip
import io
import json
import math
import pathlib
import re
import sys
import time
import urllib.parse
import urllib.request
import zlib

import numpy as np
from scipy import fft, signal

BUCKET = "noaa-passive-bioacoustic"
STATIONS = {"development": ("stn14", "stn16"), "test": ("stn13", "stn15", "stn17", "stn19")}
SEASONS = (("2015-08-14", "2015-11-07"), ("2016-05-19", "2016-11-14"), ("2017-05-17", "2017-07-20"))

PERIOD = (6.0, 16.0)  # s between shots
CLEAR, EACH, NO_SHOTS = 0.65, 0.40, 0.60  # how alike the cycles must be: the middle one, each one; and at most if there are no shots
RISE = 3.0  # dB within 0.3 s: a shot starts sharply, swell does not
LEAK = 0.5  # dB: above this the shot itself is heard in the click band
CLICK = (0.35, 2.2)  # s between clicks of a hunting whale
MIN_CLICKS, MAX_PEAKS = 25, 400
EDGE = (1.0, 0.5)  # s left out at the beginning and the end of a recording
WORTH = 1.5  # a chain must be worth this many times the best one in scrambled peaks
DEEP = 8.0  # dB by which clicks must be stronger in the click band than between 25 and 45 kHz
RATES = np.array([1, 0.71, 0.77, 0.83, 0.87, 1.15, 1.21, 1.29, 1.37])[:, None]  # the true shot interval and eight wrong ones
BINS = 8  # parts of the shot cycle
REACTIONS = ((0, 0), (0.020, 0), (0, 0.10))  # none, and the smallest of interest: s by which clicks come later, share of shots with a pause
Z = 2.24  # one-sided 1.25%, for two questions together 2.5%
MIN_FILES, MIN_DAYS, MIN_DEAF = 500, 40, 300  # MIN_DAYS also holds for the station days in every group that is compared
DEAF, PER_STAGE = 5000, 3  # deaf whales wanted, and at most to a stage; every train is used once
OTHERS = 20  # whales of other days that get the same shots, and moments at which a reaction is planted
SEED = 20261223
OPENED = pathlib.Path(__file__).resolve().parent / "opened-before.txt.gz"  # test recordings opened before the rule was final


# ---------------------------------------------------------------- one recording


def bands(x, rate):
    """Level over time in the shot band (every 20 ms), the click band and the dolphin band (every 0.25 ms), without the edges."""
    n = len(x)
    spec = fft.rfft(np.asarray(x, np.float32) - np.float32(np.mean(x)))
    out = []
    for lo, hi, step in ((40.0, 160.0, 0.02), (4000.0, 16000.0, 0.00025), (25000.0, 45000.0, 0.00025)):
        if hi > rate / 2:
            out.append(None)
            continue
        a, b = int(lo * n / rate), int(hi * n / rate)
        size = int(2 ** np.ceil(np.log2(max((b - a) * 2, n / rate / step))))
        part = np.zeros(size, np.complex64)
        part[: b - a] = spec[a:b] * signal.windows.tukey(b - a, 0.1).astype(np.float32)
        env = np.abs(fft.ifft(part)) * (size / n * 2)
        tick = n / rate / size
        k = max(1, round(step / tick))
        m = size // k * k
        t, level = (np.arange(m // k) * k + (k - 1) / 2) * tick, np.sqrt(np.mean(env[:m].reshape(-1, k) ** 2, axis=1))
        w = slice(*np.searchsorted(t, (EDGE[0], n / rate - EDGE[1])))
        out.append((t[w], level[w]))
    return out


def shots(t, env):
    """Regular pulses: their times up to one offset, their interval, how alike the cycles are (middle, least), their rise."""
    none = np.array([]), 0.0, 0.0, 0.0, 0.0
    step = t[1] - t[0]
    y = np.convolve(np.pad(np.log(env + 1e-12), 2, "edge"), np.ones(5) / 5, "valid")
    y = np.clip(y - np.median(y), -1, 3)
    y -= y.mean()
    n = len(y)
    f = np.fft.rfft(y, 2 * n)
    ac = np.fft.irfft(f * np.conj(f))[:n] / np.arange(n, 0, -1)
    ac /= ac[0]
    lo, hi = int(PERIOD[0] / step), int(PERIOD[1] / step)
    k = lo + int(np.argmax(ac[lo:hi]))
    half = round(k / 2)
    if half >= lo:  # a pulse train also repeats at twice its interval
        w = slice(max(lo, half - 15), half + 16)
        if ac[w].max() > 0.8 * ac[k]:
            k = w.start + int(np.argmax(ac[w]))
    if not lo < k < hi - 1 or n // k < 4:
        return none

    def fold(p):
        return np.mean([np.interp(np.arange(k) + c * p, np.arange(n), y) for c in range(int((n - k) // p) + 1)], axis=0)

    p = max(np.arange(k - 6, k + 6.01, 0.25), key=lambda p: np.sum(fold(p) ** 2))
    shape = fold(p)
    ring = np.r_[shape, shape[:15]]
    rise = float(np.max(ring[15:] - ring[:-15])) * 8.686
    start = int(np.argmax(np.diff(np.r_[shape, shape[0]])))
    shape = np.roll(shape, -start)
    times, alike = [], []
    for c in range(int(n / p) + 1):
        at = [round(start + c * p + g) for g in range(-20, 21)]
        at = [a for a in at if 0 <= a and a + k // 2 <= n]
        if at:
            r = [np.corrcoef(shape[: n - a], y[a : a + k])[0, 1] for a in at]
            best = int(np.argmax(r))
            whole = at[best] + k <= n
            if whole:
                alike.append(r[best])
            if whole or r[best] >= EACH:  # the last cycle may be cut off by the end, if half of it is there and alike
                times.append(t[0] + at[best] * step)
    if len(alike) < 3:
        return none
    return np.array(times), p * step, float(np.median(alike)), float(min(alike)), rise


def cycle(s, times, period):
    """Place in the shot cycle, counted in shots. Follows the true shots, and keeps the pace before the first and after the last."""
    u = np.interp(s, times, np.arange(len(times)))
    return u + np.minimum(s - times[0], 0) / period + np.maximum(s - times[-1], 0) / period


def leak(t, env, times, period):
    """How far the click band rises or falls with the shots, in dB. The middle value over the cycles, so that clicks do not count."""
    k = round(0.05 / (t[1] - t[0]))
    m = len(env) // k * k
    e = 20 * np.log10(np.median(env[:m].reshape(-1, k), axis=1) + 1e-12)
    u = cycle(t[:m:k] + 0.025, times, period)
    grid = np.arange(0, 1, 0.05 / period)
    rows = []
    for c in range(int(np.ceil(u[0])), int(np.floor(u[-1]))):
        w = (u >= c) & (u <= c + 1)
        rows.append(np.interp(grid, u[w] - c, e[w]))
    if len(rows) < 3:
        return 0.0
    f = np.median(rows, axis=0)
    f = np.convolve(np.r_[f[-2:], f, f[:2]], np.ones(5) / 5, "valid")
    return float(np.abs(f - np.median(f)).max())


def height(t, env):
    """Level over the background in dB, smoothed over 1 ms. The background is the middle level of blocks of 2 s."""
    step = t[1] - t[0]
    k = max(1, round(0.001 / step))
    e = np.sqrt(np.maximum(signal.convolve(np.asarray(env, float) ** 2, np.ones(k) / k, "same"), 0))
    b = round(2.0 / step)
    mid = np.array([np.median(e[i : i + b]) for i in range(0, len(e) - b // 2, b)])
    floor = np.interp(np.arange(len(e)), (np.arange(len(mid)) + 0.5) * b, mid)
    return 20 * np.log10(e / floor + 1e-9), floor


def clicks(t, env):
    """Peaks in the click band: time, and height over the background in dB."""
    q, _ = height(t, env)
    i, _ = signal.find_peaks(q, height=7.0, distance=round(0.03 / (t[1] - t[0])))
    if len(i) > MAX_PEAKS:
        i = np.sort(i[np.argsort(q[i])[-MAX_PEAKS:]])
    return t[i], q[i]


def train(t, q):
    """The best chain of clicks and its worth. Pace may drift, one click may be missed, pauses up to 10 s are allowed.

    Only the best way into each pair of clicks is kept, so this is a search and not a proof that no better chain exists.
    """
    n = len(t)
    if not n:
        return np.array([], int), 0.0
    gain = np.minimum(q, 30.0) / 15
    prev = [np.array([], int)] * n  # clicks i that may come just before j
    pace = [np.array([])] * n  # log of the interval, halved if one click was missed
    total = [np.array([])] * n  # best chain that ends with i, j
    back = [np.array([], int)] * n  # its entry in i's list, -1 if a stretch starts at i
    fresh, fresh_from = np.zeros(n), np.full(n, -1)  # best chain in which j starts a stretch, and the click before the pause
    top, top_at = np.zeros(n), np.full(n, -1)  # best chain that ends at j, and its entry
    lo, hi, far = np.searchsorted(t, t - CLICK[1]), np.searchsorted(t, t - CLICK[0], "right"), np.searchsorted(t, t - 10.0)
    for j in range(n):
        fresh[j] = gain[j]
        if lo[j] > far[j]:
            m = far[j] + int(np.argmax(top[far[j] : lo[j]]))
            if top[m] > 4:
                fresh[j] += top[m] - 4
                fresh_from[j] = m
        i = np.arange(lo[j], hi[j])
        d, s, h = np.log(t[j] - t[i]), fresh[i] - 1.0, np.full(len(i), -1)
        p = d.copy()
        for k, c in enumerate(i):
            if len(total[c]):
                for miss in (0, 1):
                    v = total[c] - np.minimum(((d[k] - miss * np.log(2) - pace[c]) / 0.10) ** 2 / 2, 4) - 1.5 * miss
                    w = int(np.argmax(v))
                    if v[w] > s[k]:
                        s[k], h[k], p[k] = v[w], w, d[k] - miss * np.log(2)
        s = s + gain[j] - np.minimum(((q[j] - q[i]) / 5) ** 2 / 2, 3)
        prev[j], pace[j], total[j], back[j], top[j] = i, p, s, h, fresh[j]
        if len(s) and s.max() > top[j]:
            top[j], top_at[j] = s.max(), int(np.argmax(s))
    j = int(np.argmax(top))
    e, out = top_at[j], [j]
    while True:
        if e >= 0:
            j, e = prev[j][e], back[j][e]
        elif fresh_from[j] >= 0:
            j = fresh_from[j]
            e = top_at[j]
        else:
            return np.array(out[::-1], int), float(top.max())
        out.append(j)


# ---------------------------------------------------------------- one train against the shots


def beat(tc):
    """Each interval against the middle of the three before and three after, in shares, with its start. And where pauses begin."""
    log = np.log(np.diff(tc))
    n = len(log)
    if n < 7:
        return np.array([]), np.array([]), np.array([])
    at = np.arange(n)[:, None] + np.array([-3, -2, -1, 1, 2, 3])
    there = (at >= 0) & (at < n)
    near, m, row = np.sort(np.where(there, log[np.clip(at, 0, n - 1)], np.inf), axis=1), there.sum(axis=1), np.arange(n)
    y = log - (near[row, (m - 1) // 2] + near[row, m // 2]) / 2
    keep = np.abs(y) < 0.45  # a missed click doubles an interval and is left out
    return tc[:-1][keep], y[keep], tc[:-1][y > np.log(2.5)]


def uneven(u, y):
    """Spread of the intervals between eight parts of the shot cycle, over what chance gives (1.0). One value for each row of places."""
    k = len(u)
    b = ((u % 1.0 * BINS).astype(int) % BINS + BINS * np.arange(k)[:, None]).ravel()
    n = np.bincount(b, minlength=k * BINS).reshape(k, BINS)
    s = np.bincount(b, np.tile(y, k), minlength=k * BINS).reshape(k, BINS)
    held, used = np.sum(s**2 / np.maximum(n, 1), axis=1), np.sum(n > 0, axis=1)
    return (held - y.sum() ** 2 / len(y)) / (used - 1) / ((np.sum(y**2) - held) / (len(y) - used))


def together(u):
    """Do pauses begin at one moment of the shot cycle? Sum over pairs of the cosine of their distance. One value for each row."""
    return (np.abs(np.exp(2j * np.pi * u).sum(axis=1)) ** 2 - u.shape[1]) / 2


def react(tc, times, period):
    """Delay score, pause sum and number of pairs of pauses. All with the true shot interval minus the mean with wrong ones."""
    t0, y, gaps = beat(np.asarray(tc, float))
    if len(y) < MIN_CLICKS - 4:
        return None
    d, p = uneven(cycle(t0, times, period) / RATES, y), together(cycle(gaps, times, period) / RATES)
    pairs = len(gaps) * (len(gaps) - 1) // 2
    return d[0] - d[1:].mean(), p[0] - p[1:].mean() if pairs else 0.0, pairs


def good_train(tc):
    """Long enough, and neither a machine nor a jumble."""
    if len(tc) < MIN_CLICKS:
        return False
    d = np.abs(np.diff(np.log(np.diff(tc))))
    return bool(tc[-1] - tc[0] > 20 and 0.004 < np.median(d) < 0.15)


def find_whale(t, q, seed):
    """The best chain, if it is a good train and worth 1.5 times the best one found after all peaks were moved by up to 0.5 s, five times."""
    k, worth = train(t, q)
    if not good_train(t[k]):
        return None
    rng = np.random.default_rng([SEED, seed])
    for _ in range(5):
        u = t + rng.uniform(-0.5, 0.5, len(t))
        o = np.argsort(u)
        if WORTH * train(u[o], q[o])[1] >= worth:
            return None
    return t[k], q[k]


def plant(tc, delay, pause, times, period, rng):
    """Click times of a whale that reacts. Shots reach it from a random moment on. The next click and all later ones come later."""
    tc = np.array(tc, float)
    for a in np.arange(-2, 14) * period + times[0] + rng.uniform(0, period):
        k = np.searchsorted(tc, a)
        if 0 < k < len(tc):
            tc[k:] += delay + (rng.uniform(1.5, 5) if rng.random() < pause else 0.0)
    return tc


def lay(env, t, tc, q):
    """A train laid into the click-band level of another recording, at a fixed strength."""
    _, floor = height(t, env)
    step = t[1] - t[0]
    out = np.asarray(env, float) ** 2
    k = max(1, round(0.001 / step))
    power = np.median(floor) ** 2 * (10 ** (np.asarray(q) / 10) - 1)  # above the background, the same all along
    for c, a in zip(tc, power):
        i = round((c - t[0]) / step - k / 2)
        if 0 <= i and i + k <= len(out):
            out[i : i + k] += a
    return np.sqrt(out)


def measure(x, rate, scale=1.0, seed=0):
    """Everything kept from one recording."""
    low, mid, high = bands(x, rate)
    times, period, clear, least, rise = shots(*low)
    tp, qp = clicks(*mid)
    whale = find_whale(tp, qp, seed)
    rec = {"clear": round(clear, 3), "least": round(least, 3), "rise": round(rise, 2), "period": round(float(period), 4)}
    rec["shots"] = [round(float(v), 3) for v in times]
    rec["peaks"] = len(tp)
    rec["leak"] = round(leak(*mid, times, period), 3) if len(times) >= 4 else 0.0
    rec["loud"], rec["quiet"] = (round(float(20 * np.log10(np.percentile(low[1], p) * scale + 1e-12)), 1) for p in (98, 10))
    if whale:
        tc, q = whale
        rec["tc"], rec["q"] = [round(float(v), 4) for v in tc], [round(float(v), 1) for v in q]
        if high is not None:  # how much stronger the clicks are in the click band than between 25 and 45 kHz
            above = []
            for t, env in (mid, high):
                h, floor = height(t, env)
                w = round(0.004 / (t[1] - t[0]))
                top = [h[max(0, i - w) : i + w + 1].max() for i in np.searchsorted(t, tc)]
                above.append(20 * np.log10(floor[np.searchsorted(t, tc)]) + 10 * np.log10(np.maximum(10 ** (np.array(top) / 10) - 1, 1e-3)))
            rec["deep"] = round(float(np.median(above[0] - above[1])), 1)
    return rec, mid


def has_shots(r):
    return r["clear"] >= CLEAR and r["least"] >= EACH and r["rise"] >= RISE and len(r["shots"]) >= 4


def is_whale(r):
    return "tc" in r and r.get("deep", 99) >= DEEP


# ---------------------------------------------------------------- the recordings


def listing(prefix, folders=False):
    out, token = [], None
    while True:
        q = {"prefix": prefix, "maxResults": 1000, "fields": "nextPageToken,prefixes,items(name,size)"}
        if folders:
            q["delimiter"] = "/"
        if token:
            q["pageToken"] = token
        with urllib.request.urlopen(f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?{urllib.parse.urlencode(q)}", timeout=60) as r:
            d = json.load(r)
        out += d.get("prefixes", []) if folders else [i["name"] for i in d.get("items", [])]
        token = d.get("nextPageToken")
        if not token:
            return out


def fetch(name):
    for wait in (2, 10, 30, 90, None):
        try:
            with urllib.request.urlopen(f"https://storage.googleapis.com/{BUCKET}/{urllib.parse.quote(name)}", timeout=90) as r:
                return r.read()
        except OSError:
            if wait is None:
                raise
            time.sleep(wait)


def whale_days(station):
    """Days on which the authors of the archive found sperm whales at this station."""
    out = set()
    for folder in [f for f in listing("jasco/products/detections/jasco-esrf/", True) if re.fullmatch(station + "[ab]?", f.split("/")[-2])]:
        for name in listing(folder):
            if name.endswith("SpermWhale_Presence.csv"):
                for row in csv.reader(io.StringIO(fetch(name).decode("utf-8-sig"))):
                    if len(row) > 1 and row[1].strip() == "1":
                        day = row[0].strip()
                        for form in ("%y,%b,%d", "%Y-%m-%d", "%d-%b-%y", "%d-%b-%Y"):
                            try:
                                out.add(datetime.datetime.strptime(day, form).date().isoformat())
                                break
                            except ValueError:
                                pass
    return out


def choose(part):
    """All 250 kHz recordings in the survey seasons, on days with sperm whales. The first of every hour is marked for the second count."""
    out = []
    for station in STATIONS[part]:
        days = whale_days(station)
        for folder in listing(f"jasco/audio/jasco-esrf/{station}/", True):
            if ".9.250000." not in folder:
                continue
            hours, names = set(), []
            for name in sorted(listing(folder + "audio/")):
                m = re.search(r"\.(\d{4})(\d\d)(\d\d)T(\d\d)\d{4}Z\.flac$", name)
                if m:
                    day = "-".join(m.groups()[:3])
                    if day in days and any(a <= day <= b for a, b in SEASONS):
                        names.append((day, name, day + m[4] not in hours))
                        hours.add(day + m[4])
            info = [n for n in listing(folder + "docs/") if n.endswith("deploymentInfo.csv")]
            unit = re.search(r"amar\d+\.9\.250000[^/]*", folder)[0].upper()
            row = next(r for r in csv.reader(io.StringIO(fetch(info[0]).decode("utf-8-sig"))) if len(r) > 23 and r[1].upper() == unit)
            volts, sensitivity = float(row[21]), float(row[22])  # per bit, and dB re 1 V per micropascal
            scale = 32768 * volts / 10 ** (sensitivity / 20)  # full scale of the file in micropascal
            out += [(station, day, name, scale, first) for day, name, first in names]
    return out


def work(job):
    station, day, name, scale, first, keep = job
    import soundfile

    x, rate = soundfile.read(io.BytesIO(fetch(name)), dtype="float32")
    if len(x) < 60 * rate:
        return None
    file = name.split("/")[-1]
    rec, mid = measure(x, rate, scale, zlib.crc32(file.encode()))
    rec.update(station=station, day=day, file=file, first=first)
    if keep and has_shots(rec) and "tc" not in rec:  # real shots without a whale: a stage for deaf whales
        np.savez_compressed(keep / (rec["file"][:-5] + ".npz"), env=(mid[1] / np.median(mid[1])).astype(np.float16), t=(mid[0][0], mid[0][1] - mid[0][0]))
    return rec


def opened():
    """Test recordings that were opened before the rule was final. They do not count."""
    return set(gzip.decompress(OPENED.read_bytes()).decode().split())


def scan(part, out, workers):
    out = pathlib.Path(out)
    (out / "stages").mkdir(parents=True, exist_ok=True)
    plan = out / f"files-{part}.json"
    if not plan.exists():
        plan.write_text(json.dumps(choose(part)))
    early = opened()
    jobs = [j for j in json.loads(plan.read_text()) if j[2].split("/")[-1] not in early]
    table = out / f"{part}.jsonl"
    done = {json.loads(x)["file"] for x in table.read_text().splitlines()} if table.exists() else set()
    todo = [j for j in jobs if j[2].split("/")[-1] not in done]
    np.random.default_rng(SEED).shuffle(todo)
    print(f"{part}: {len(jobs)} recordings chosen, {len(done)} done", flush=True)
    with concurrent.futures.ProcessPoolExecutor(workers) as pool, table.open("a") as f:
        for n, r in enumerate(pool.map(work, [(*j, out / "stages") for j in todo], chunksize=4), 1):
            if r:
                f.write(json.dumps(r) + "\n")
                f.flush()
            if n % 500 == 0:
                print(f"{n} of {len(todo)} {time.strftime('%H:%M')}", flush=True)


# ---------------------------------------------------------------- the verdict


def mean(a):
    """Mean of the scores. Items are (value, weight, station days that take part in it)."""
    return math.fsum(v for v, _, _ in a) / max(math.fsum(w for _, w, _ in a), 1e-9)


def contrast(*groups):
    """Sum of factor times mean over groups of (factor, items), and its error: each station day is left out in turn (jackknife).

    A day is left out wherever it takes part, as the day of the shots or of the whale, in every group at once."""
    number = {d: k for k, d in enumerate(sorted({d for _, items in groups for _, _, days in items for d in days}))}
    value, left = 0.0, np.zeros(len(number))
    for factor, items in groups:
        total, gone = np.zeros(2), np.zeros((len(number), 2))
        for v, w, days in items:
            total += v, w
            for d in set(days):
                gone[number[d]] += v, w
        rest = total - gone
        value += factor * mean(items)
        left += factor * rest[:, 0] / np.maximum(rest[:, 1], 1e-9)
    return value, float(np.sqrt((len(left) - 1) / max(len(left), 1) * np.sum((left - left.mean()) ** 2)))


def support(items):
    """Station days with something to count, for shots and whales apart, the smaller number."""
    return min((len({d[k] for _, w, d in items if w}) for k in range(len(items[0][2]))), default=0) if items else 0


def deaf(job):
    """One whale that heard no shots, laid into real shot sound: as it was, and with each planted reaction."""
    stage, r, d, seed = job
    z = np.load(stage)
    env = z["env"].astype(float)
    t = z["t"][0] + np.arange(len(env)) * z["t"][1]
    times, period = np.array(r["shots"]), r["period"]
    out = []
    for reaction in REACTIONS:
        rng = np.random.default_rng([SEED, seed])
        tc = plant(d["tc"], *reaction, times, period, rng) if any(reaction) else d["tc"]
        whale = find_whale(*clicks(t, lay(env, t, tc, d["q"])), seed)
        out.append(react(whale[0], times, period) if whale else None)
    return (r["station"] + r["day"], d["station"] + d["day"]), out


def others(heard, day, rng):
    """The shots of each recording on 20 whales of other dates that heard another interval.

    Which recordings have 20 such whales, and the scores with the station days of shots and whale."""
    pace, date = np.log([r["period"] for r, _ in heard]), np.array([r["day"] for r, _ in heard])
    own, got = [], []
    for i, (r, _) in enumerate(heard):
        k = np.flatnonzero((np.abs(pace - pace[i]) > 0.12) & (date != date[i]))
        if len(k) >= OTHERS:
            own.append(i)
            times = np.array(r["shots"])
            got += [(react(heard[j][0]["tc"], times, r["period"]), (day[i], day[j])) for j in rng.choice(k, OTHERS, replace=False)]
    return own, got


def more(heard, day, reaction, rng):
    """The same whales under their own shots, with a planted reaction on top of whatever is there, at 20 random moments of the cycle."""
    got = []
    for (r, _), d in zip(heard, day):
        times = np.array(r["shots"])
        for _ in range(OTHERS):
            tc = plant(r["tc"], *reaction, times, r["period"], rng)
            got.append((react(tc[tc < 63.8], times, r["period"]), (d,)))  # 63.8 s is the end of the recording
    return got


def compare(rows, stages, donors, workers=5, say=print):
    """Whales that heard the shots against deaf whales, and against other whales with the same shots. Rows are scan records."""
    rng = np.random.default_rng(SEED)
    use = [r for r in rows if has_shots(r) and is_whale(r) and r["leak"] <= LEAK]
    heard = [(r, react(r["tc"], np.array(r["shots"]), r["period"])) for r in use]
    heard = [(r, s) for r, s in heard if s]
    day = [r["station"] + r["day"] for r, _ in heard]
    say(f"recordings with shots and a whale: {len(heard)} on {len(set(day))} station days")
    own, same = others(heard, day, rng)
    top = [more(heard, day, reaction, rng) for reaction in REACTIONS[1:]]
    n = min(DEAF, PER_STAGE * len(stages), len(donors))
    stage, pick = rng.permutation(len(stages)), rng.permutation(len(donors))[:n]
    jobs = [(*stages[stage[i % len(stages)]], donors[k], i) for i, k in enumerate(pick)]
    if workers > 1:
        with concurrent.futures.ProcessPoolExecutor(workers) as pool:
            fake = list(pool.map(deaf, jobs, chunksize=8))
    else:
        fake = [deaf(j) for j in jobs]
    out = {"files": len(heard), "days": len(set(day))}
    for name, col in (("delay", 0), ("pause", 1)):
        weigh = lambda items, col=col: [((s[1], s[2]) if col else (s[0], 1)) + (d,) for s, d in items if s]
        true = weigh([(s, (d,)) for (_, s), d in zip(heard, day)])
        groups = {"heard": true, "heard, with others": [true[i] for i in own], "others": weigh(same), "planted on top": weigh(top[col])}
        groups |= {"deaf": weigh([(s[0], d) for d, s in fake]), "planted in deaf": weigh([(s[1 + col], d) for d, s in fake])}
        got = {"mean": {k: mean(v) for k, v in groups.items()}, "n": {k: len(v) for k, v in groups.items()}, "days": {k: support(v) for k, v in groups.items()}}
        mine, other = groups["heard, with others"], groups["others"]
        got["contrast"] = {
            "heard over deaf": contrast((1, true), (-1, groups["deaf"])),
            "heard over others": contrast((1, mine), (-1, other)),
            "what the planted reaction adds, over heard over deaf": contrast((1, groups["planted on top"]), (-2, true), (1, groups["deaf"])),
            "planted in deaf over heard": contrast((1, groups["planted in deaf"]), (-1, true)),
        }
        got["stations"] = {}
        for st in sorted({r["station"] for r, _ in heard}):
            v = [t for t in true if t[2][0].startswith(st)]
            if len(v) >= 100:  # a station with nothing to count does not count as positive
                got["stations"][st] = mean(v) - got["mean"]["deaf"] if any(w for _, w, _ in v) else float("nan")
        above, above_others, below, below_deaf = (v > Z * e for v, e in got["contrast"].values())
        ready = min(len(groups["deaf"]), len(groups["planted in deaf"]), len(own)) >= MIN_DEAF and min(got["days"].values()) >= MIN_DAYS
        yes = ready and above and above_others and sum(v > 0 for v in got["stations"].values()) > len(got["stations"]) / 2
        no = ready and below and below_deaf
        got["says"] = "yes, but smaller than the planted reaction" if yes and no else "yes" if yes else "no" if no else "undecided"
        out[name] = got
        say(f"{name}: {got['says']}")
        for k in groups:
            say(f"  {k}: {got['mean'][k]:+.4f} ({got['n'][k]} scores, {got['days'][k]} station days)")
        for k, (v, e) in got["contrast"].items():
            say(f"  {k}: {v:+.4f} ± {e:.4f}, {v / max(e, 1e-9):+.2f} errors")
        say(f"  heard over deaf by station: {', '.join(f'{k} {v:+.3f}' for k, v in got['stations'].items())}")
    says = [out["delay"]["says"], out["pause"]["says"]]
    enough = out["files"] >= MIN_FILES and out["days"] >= MIN_DAYS
    out["verdict"] = "too few recordings" if not enough else "yes" if any(v.startswith("yes") for v in says) else "no" if says == ["no", "no"] else "undecided"
    say("verdict: " + out["verdict"])
    return out


def score(out, part="test", workers=5):
    out = pathlib.Path(out)
    early = opened()
    rows = [r for x in (out / f"{part}.jsonl").read_text().splitlines() if (r := json.loads(x))["file"] not in early]
    shot = [r for r in rows if has_shots(r)]
    calm = [r for r in rows if r["clear"] < NO_SHOTS and is_whale(r)]
    print(
        f"{len(rows)} recordings, {len(shot)} with shots, {len(calm)} with a whale and no shots, {sum(r['leak'] > LEAK for r in shot)} with shots in the click band"
    )
    stages = [(out / "stages" / (r["file"][:-5] + ".npz"), r) for r in shot if "tc" not in r and r["leak"] <= LEAK]
    assert all(s[0].exists() for s in stages), "a stage from the scan is missing"
    got = compare(rows, stages, calm, workers)
    use = [
        (r, s[0], (r["station"] + r["day"],)) for r in shot if is_whale(r) and r["leak"] <= LEAK and (s := react(r["tc"], np.array(r["shots"]), r["period"]))
    ]
    print("delay score of the whales that heard shots, by thirds. Decides nothing")
    for name, of in (("dB of the shots over the quiet between them", lambda r: r["loud"] - r["quiet"]), ("s between shots", lambda r: r["period"])):
        order = sorted(use, key=lambda u: of(u[0]))
        for k in range(3 if len(use) > 30 else 0):
            third = order[k * len(order) // 3 : (k + 1) * len(order) // 3]
            value, error = contrast((1, [(s, 1, d) for _, s, d in third]))
            print(f"  {of(third[0][0]):.1f} to {of(third[-1][0]):.1f} {name}: {value:+.4f} ± {error:.4f}, {len(third)} recordings")
    (out / f"verdict-{part}.json").write_text(json.dumps(got, indent=1, default=float))
    return got


# ---------------------------------------------------------------- made-up sound


def made_whale(rng, arrive, delay=0.0, pause=0.0, wobble=0.035, drift=0.012, dur=64.0, rests=0.02):
    """Click times. After a shot arrives at the whale, its next click comes `delay` s later than it would have."""
    b, t, d, out, k = rng.uniform(0.5, 1.2), rng.uniform(0, 1), 0.0, [], 0
    while t < dur:
        out.append(t)
        d = 0.97 * d + rng.normal(0, drift)
        n = t + b * np.exp(d + rng.normal(0, wobble)) + (rng.uniform(1.5, 6) if rng.random() < rests else 0.0)
        while k < len(arrive) and arrive[k] < n:
            if arrive[k] >= t:
                n += delay + (rng.uniform(1.5, 5) if rng.random() < pause else 0.0)
            k += 1
        t = n
    return np.array(out)


def made_sound(rng, whales, guns, snr=26.0, shot_db=14.0, rate=50000, dur=64.32):
    """Sea noise that falls with frequency, clicks with pulses and a surface echo, shots with a long tail."""
    n = int(dur * rate)
    hz = np.fft.rfftfreq(n, 1 / rate)
    spec = (rng.normal(size=len(hz)) + 1j * rng.normal(size=len(hz))) / np.maximum(hz, 20) ** 0.8
    x = np.fft.irfft(spec, n)
    level = np.std(np.fft.irfft((np.abs(hz - 10000) < 6000) * spec, n))
    low = np.std(np.fft.irfft(((hz > 40) & (hz < 160)) * spec, n))
    s = np.arange(int(0.0012 * rate)) / rate
    pulse = np.sin(2 * np.pi * 9000 * s) * np.exp(-s / 0.0003)
    for tc, db in whales:
        gap, echo = rng.uniform(0.005, 0.008), rng.uniform(0.02, 1.5)
        for c in tc:
            a = level * 10 ** ((snr + db + rng.normal(0, 3)) / 20)
            for lag, g in ((0, 1.0), (gap, 0.5), (2 * gap, 0.2), (echo, 0.25), (echo + gap, 0.12)):
                i = int((c + lag) * rate)
                if i + len(pulse) < n:
                    x[i : i + len(pulse)] += a * g * pulse
    for s0 in guns:
        i = int(s0 * rate)
        if 0 <= i < n - rate // 10:
            m = min(int(4 * rate), n - i)
            burst = np.fft.irfft(np.fft.rfft(rng.normal(size=m)) * (np.fft.rfftfreq(m, 1 / rate) < 250), m)
            x[i : i + m] += low * 10 ** (shot_db / 20) * burst / burst.std() * np.exp(-np.arange(m) / rate / 0.8)
    return x


def made_shots(rng):
    period = rng.uniform(8, 13)
    guns = rng.uniform(0, period) + np.cumsum(np.r_[0, rng.normal(period, 0.06, 9)])
    return guns[guns < 64], period


def self_test():
    rng = np.random.default_rng(SEED)
    # the chain on made-up sound: shots, whale, and no shots where there are none
    for k in range(6):
        guns, period = made_shots(rng)
        tc = made_whale(rng, guns)
        with_shots, _ = measure(made_sound(rng, [(tc, 0.0)], guns), 50000)
        without, _ = measure(made_sound(rng, [(tc, 0.0)], []), 50000)
        assert "tc" not in measure(made_sound(rng, [], guns), 50000)[0]
        assert has_shots(with_shots) and abs(with_shots["period"] / period - 1) < 0.02, with_shots["clear"]
        assert not has_shots(without) and without["clear"] < NO_SHOTS, without["clear"]
        for r in (with_shots, without):
            found = np.mean([np.min(np.abs(np.array(r["tc"]) - c)) < 0.004 for c in tc if EDGE[0] < c < 63])
            assert is_whale(r) and found > 0.8 and r["leak"] < LEAK, (found, r["leak"])
    env = np.abs(rng.normal(size=262144)) + 0.5
    t = (np.arange(262144) + 0.5) * 64.32 / 262144
    # the click band may neither rise nor fall with the shots
    guns, period = made_shots(rng)
    after = np.any((t[:, None] >= guns) & (t[:, None] < guns + 1.5), axis=1)
    assert leak(t, env, guns, period) < LEAK < min(leak(t, env * np.where(after, 10 ** (g / 20), 1), guns, period) for g in (-2, 2))
    # a train of the right clicks survives being laid into other sound, and a missed click is not a pause
    tc = made_whale(rng, [])
    found = find_whale(*clicks(t, lay(env, t, tc, np.full(len(tc), 20.0))), 0)[0]
    assert np.mean([np.min(np.abs(found - c)) < 0.003 for c in tc]) > 0.9
    # peaks at random are no whale, nor is a machine
    jumbles = [find_whale(np.sort(rng.uniform(0, 64, n)), rng.uniform(8, 20, n), k) for k, n in enumerate((60, 120, 200, 300, 400, 500) * 5)]
    assert not any(jumbles), sum(j is not None for j in jumbles)
    assert find_whale(np.arange(0, 64, 1.016), np.full(63, 20.0), 0) is None
    steady = np.arange(0, 60, 0.8) + rng.normal(0, 0.01, 75)
    assert len(beat(np.delete(steady, [20, 40]))[2]) == 0 and len(beat(np.delete(steady, [20, 21, 22]))[2]) == 1
    print("the chain finds shots and clicks, and no shots where there are none")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--self-test", action="store_true")
    a.add_argument("--scan", nargs=2, metavar=("PART", "OUT"))
    a.add_argument("--score", nargs="+", metavar="OUT")
    a.add_argument("--workers", type=int, default=5)
    o = a.parse_args()
    if o.self_test:
        self_test()
    elif o.scan:
        scan(*o.scan, o.workers)
    elif o.score:
        score(*o.score[:2], workers=o.workers)
    else:
        sys.exit(a.format_help())
