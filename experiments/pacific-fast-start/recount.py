#!/usr/bin/env python3
"""A second reading of the listed calls and a second count, written from the words of plan.md
and sharing no code with scan.py, collect.py or score.py.

    python3 recount.py calls.csv,calls_weak.csv recount.csv [DIRECTORY WITH SAVED SOUND]

What is not saved is fetched from NOAA's public bucket, only the seconds around each call.
"""
import calendar, csv, functools, http.client, io, math, os, struct, sys, time, urllib.request
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import soundfile
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, lfilter

HOME = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
DELAY = np.arange(15, 600)            # bins of 2 ms: 30 to 1,198 ms
SLOPE = np.arange(-25, 26) / 10       # ms of delay per s


@functools.lru_cache(maxsize=32)
def fetch(url, start=0, stop=None):
    q = urllib.request.Request(url)
    if stop: q.add_header("Range", f"bytes={start}-{stop - 1}")
    for wait in (1, 5, 20, None):
        try:
            with urllib.request.urlopen(q, timeout=300) as r: return r.read()
        except (OSError, http.client.HTTPException):
            if wait is None: raise
            time.sleep(wait)


class Distant(io.RawIOBase):
    """A recording in the bucket, read in blocks of 512 kB as they are needed."""
    def __init__(self, url):
        self.url, self.here = url, 0
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=300) as r: self.size = int(r.headers["Content-Length"])
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.here
    def seek(self, to, whence=0): self.here = to + (0, self.here, self.size)[whence]; return self.here
    def readinto(self, into):
        block = self.here // 524288; part = fetch(self.url, block * 524288, min((block + 1) * 524288, self.size)) if self.here < self.size else b""
        part = part[self.here - block * 524288:][:len(into)]; into[:len(part)] = part; self.here += len(part); return len(part)


@functools.lru_cache(maxsize=512)
def address(recorder, file):
    """The archive names files with different endings, so ask it."""
    folder = f"pifsc/audio/pipan_10/{recorder.rsplit('_', 1)[0]}/pipan_{recorder}/audio/{file}"
    return HOME + fetch(f"{HOME}?prefix={folder}&max-keys=1").decode().split("<Key>")[1].split("</Key>")[0]


def raw_pieces(head):
    """(second in the file, clock) of every stretch the recorder wrote without a break."""
    p = head.find(b"riffharp"); body = head[p + 12:]
    n = int.from_bytes(body[36:38], "little"); out = []; at = 0.0
    for k in range(n):
        y, mo, d, h, mi, s, ms = struct.unpack_from("<6BH", body, 56 + 32 * k)
        size, rate = struct.unpack_from("<I", body, 56 + 32 * k + 12)[0], struct.unpack_from("<I", body, 56 + 32 * k + 20)[0]
        out.append((at, calendar.timegm((2000 + y, mo, d, h, mi, s)) + ms / 1000)); at += size / (2 * rate)
    return out


def clicks(x, fs):
    b, a = butter(4, [1800, 4800], "bandpass", fs=fs)
    y = lfilter(b, a, x.astype("f8")); e = np.convolve(y * y, np.ones(6) / 6, "same")
    at = np.arange(0, len(e), fs // 4); noise = np.interp(np.arange(len(e)), at, [np.median(e[max(0, i - fs):i + fs]) for i in at])
    top = np.flatnonzero((e == maximum_filter1d(e, 121)) & (e >= 10 * noise))
    return y, top / fs, 10 * np.log10(e[top] / noise[top])


def on_a_beat(T):
    """Largest share of clicks followed by another one a fixed time later, 1.2 to 12 s, to 2.5 ms."""
    best = 0.0
    for lag in np.arange(1.2, 12.0005, .001):
        goal = T[T <= T[-1] - lag] + lag; k = np.searchsorted(T, goal)
        if len(goal): best = max(best, (np.minimum(abs(T[np.minimum(k, len(T) - 1)] - goal), abs(T[np.maximum(k - 1, 0)] - goal)) <= .0025).mean())
    return best


def like_a_whale(x, y, c, fs):
    """Share of the sound inside the call that lies in its clicks; low sound over click sound, dB; clicks over
    the noise at 1.3 to 2.8 kHz and at 3 to 4.8 kHz, dB."""
    at = lambda u: int(np.clip(round(u * fs), 0, len(y))); wide = slice(at(c[0] - 1), at(c[-1] + 1)); inside = slice(at(c[0] - .03), at(c[-1] + .03))
    e = np.convolve(y * y, np.ones(6) / 6, "same"); over = np.maximum(e - 1.5 * np.median(e[wide]), 0); mine = np.zeros(len(e))
    for u in c: mine[at(u - .004):at(u + .016)] = 1
    b, a = butter(4, [300, 1500], "bandpass", fs=fs); held = []
    for p in (lfilter(b, a, x.astype("f8")) ** 2, y ** 2):
        steady = np.median(p[wide]) / .455; held.append(sum(max(0, p[at(u - .01):at(u + .02)].sum() - .03 * fs * steady) for u in c))
    above = []
    for band in ([1300, 2800], [3000, 4800]):
        b, a = butter(4, band, "bandpass", fs=fs); p = lfilter(b, a, x.astype("f8")) ** 2; alone = .02 * fs * np.median(p[wide]) / .455
        above.append(10 * math.log10(max(.001, np.mean([p[at(u - .004):at(u + .016)].sum() / alone for u in c]) - 1)))
    return (over * mine)[inside].sum() / over[inside].sum(), 10 * math.log10(held[0] / held[1] + .001), *above


def tones(x, start, fs):
    """Tones a minute, 200 to 1,500 Hz, from 60 s before the call starts to 60 s after."""
    part = np.asarray(x[max(0, int((start - 60) * fs)):int((start + 60) * fs)], float); hann = .5 - .5 * np.cos(2 * np.pi * np.arange(1024) / 1024)
    power = np.array([abs(np.fft.rfft(hann * (w - w.mean()))[21:154]) ** 2 for w in (part[i:i + 1024] for i in range(0, len(part) - 1023, 512))])
    power /= np.maximum(np.median(power, axis=0), 1e-30); found = length = 0; before = None
    for row in power:
        top = int(row.argmax()); stands_out = row[top] >= 10 ** 1.3 * np.median(row)
        length = 0 if not stands_out else length + 1 if before is not None and abs(top - before) <= 4 else 1
        found += length == 4; before = top if stands_out else None
    return 60 * found * fs / len(part)


def call_at(t, s, when):
    """The call of the plan that begins at this second, or None."""
    loud = s >= 16; T, S = t[loud], s[loud]; start = int(np.argmin(abs(T - when)))
    lo = start
    while lo > 0 and T[lo] - T[lo - 1] <= .55: lo -= 1
    hi = start
    while hi + 1 < len(T) and T[hi + 1] - T[hi] <= .55: hi += 1
    if hi - lo + 1 > 120 or hi - lo < 4: return None
    level = np.median(np.sort(S[lo:hi + 1])[-4:]); chosen = []
    for i in range(lo, hi + 1):
        if S[i] < level - 10: continue
        if chosen and T[i] - T[chosen[-1]] < .03:
            if S[i] > S[chosen[-1]]: chosen[-1] = i
            continue
        chosen.append(i)
    c, g = T[chosen], np.diff(T[chosen])
    if not 5 <= len(c) <= 20 or g.max() > .55 or not .05 <= np.median(g) <= .3 or np.median(S[chosen]) < 17 or np.std(S[chosen]) > 4.5: return None
    if sorted(abs(np.log(g[1:] / g[:-1])))[-2] >= .35: return None
    around = [(c[0] - .6 <= u < c[0] - .03 or c[-1] + .03 < u <= c[-1] + .6) and v >= level - 10 for u, v in zip(T, S)]
    return None if any(around) else (c, S[chosen])


def echo_table(level, own_t, own_s, t, s, back):
    """One row per click: level after every delay (before the click if back), less the level around it."""
    step = -1 if back else 1; out = np.full((len(own_t), len(DELAY)), np.nan); pad = 30; far = 600 + pad
    for q, (u, v) in enumerate(zip(own_t, own_s)):
        i = round(u / .002) + step * np.arange(far); row = np.full(far, np.nan); ok = (i >= 0) & (i < len(level)); row[ok] = np.minimum(level[i[ok]], 12)
        for w in t[(abs(t - u) >= .004) & (s >= v - 8)]:
            j = round((w - u) * step / .002)
            if -40 < j < far + 40:
                a, b = (j - 3, j + 15) if not back else (j - 16, j + 2); row[max(0, a):max(0, b + 1)] = np.nan
        here = np.isfinite(row); many = np.r_[0, np.cumsum(here)]; total = np.r_[0, np.cumsum(np.where(here, row, 0))]
        def part(a, b): return total[b] - total[a], many[b] - many[a]
        (mid, n), (left, nl), (right, nr) = part(DELAY - 1, DELAY + 2), part(np.maximum(5, DELAY - 16), DELAY - 4), part(DELAY + 14, DELAY + 26)
        good = (n >= 2) & (nl + nr >= 8); out[q, good] = mid[good] / n[good] - (left + right)[good] / (nl + nr)[good]
    return out


def scores(table, seconds, slopes, share):
    rms = np.sqrt(np.nanmean(table ** 2)); n, m = table.shape; out = np.full((len(slopes), m), np.nan)
    for a, v in enumerate(slopes):
        moved = np.full((n, m), np.nan)
        for q in range(n):
            k = int(np.rint(v * seconds[q] / 2))
            if k >= 0: moved[q, :m - k] = table[q, k:]
            else: moved[q, -k:] = table[q, :m + k]
        count = np.isfinite(moved).sum(0); good = (count >= 3) & (count >= share * n)
        out[a, good] = np.nansum(moved[:, good], 0) / np.sqrt(count[good]) / rms
    return out


def read(job):
    row, sound = job; name = f"{row['file']}_{float(row['at_s']):.2f}.flac"; at = float(row["at_s"]); out = dict(recorder=row["recorder"], file=row["file"], at_s=row["at_s"])
    url = address(row["recorder"], row["file"]); head = fetch(url, 0, 400000)
    if sound and os.path.exists(os.path.join(sound, name)):
        x, fs = soundfile.read(os.path.join(sound, name)); piece = at // 2250 * 2250; first = max(piece, at - 75)
    else:
        with soundfile.SoundFile(io.BufferedReader(Distant(url), 65536)) as f:
            fs = f.samplerate; piece = at // 2250 * 2250; first = max(piece, at - 75); f.seek(int(round(first * fs)))
            x = f.read(int(fs * (min(at + 90, piece + 2250) - first)), always_2d=True)[:, 0]
    y, t, s = clicks(x, fs); found = call_at(t, s, at - first)
    if found is None: return dict(out, found="no")
    c, cs = found; mid = c.mean(); keep = t < c[-1] + 75; t, s = t[keep], s[keep]
    begins, clocks = np.array(raw_pieces(head)).T
    def clock(u): k = np.searchsorted(begins, u + first + 1e-6) - 1; return clocks[k] + u + first - begins[k]
    n = len(y) // 20; power = (y[:n * 20] ** 2).reshape(n, 20).mean(1); mids = np.arange(max(1, n // 1000))
    typical = [np.median(power[k * 1000:(k + 1) * 1000 if k < mids[-1] else n]) for k in mids]
    level = 10 * np.log10(power / np.interp(np.arange(n), mids * 1000 + 500, typical) + 1e-3)
    near = np.array([v >= 14 and v >= s[abs(t - u) < .03].max() for u, v in zip(t, s)]); ft, fs_ = t[near], s[near]
    wall = clock(ft) - clock(mid); share, low, mid_, high = like_a_whale(x, y, c, fs); out.update(found="yes", clean=round(share, 3), low_db=round(low, 1), mid_db=round(mid_, 1), high_db=round(high, 1), song=round(tones(x, at - first, fs), 2), beat=round(on_a_beat(t[s >= 14]), 3), opening_ms=round(1e3 * (c[4] - c[0]), 1), utc=round(float(clock(c[0])), 3))
    for label, back in (("line", False), ("backwards", True)):
        own = scores(echo_table(level, c, cs, t, s, back), c - mid, [0.0], .4)[0]
        beside = np.fmax(own, np.fmax(np.r_[np.nan, own[:-1]], np.r_[own[1:], np.nan]))
        q = np.flatnonzero((wall >= 3) & (wall <= 60))
        if len(q) < 5: continue
        if not back: out["clicks"] = len(q); out["until_s"] = round(float(np.percentile(wall[q], 90)), 1)
        if len(q) > 250: q = q[np.linspace(0, len(q) - 1, 250).astype(int)]
        Z = scores(echo_table(level, ft[q], fs_[q], t, s, back), wall[q], SLOPE, .3); Z[:, ~(beside >= 3.5)] = np.nan
        if np.isfinite(Z).any():
            a, j = np.unravel_index(np.nanargmax(Z), Z.shape); out.update({label + "_z": round(Z[a, j], 2), label + "_v": SLOPE[a], label + "_delay_ms": DELAY[j] * 2})
    return out


def count(R):
    """Encounters, the first readable call of each kind in them, and how many of those callers went down."""
    group = {"saipan": "marianas", "tinian": "marianas", "pagan": "marianas", "laddsm": "ladd"}
    for r in R: r["place"] = r["recorder"].split("_")[0]; r["place"] = group.get(r["place"], r["place"])
    good = sorted((r for r in R if r["found"] == "yes" and r.get("line_z", 0) >= 6 > r.get("backwards_z", 0) and r["clicks"] >= 20 and r["until_s"] >= 20 and r["beat"] < .15 and r["clean"] >= .6 and r["low_db"] < 12 and r["high_db"] >= 4 and r["mid_db"] - r["high_db"] <= 7 and r["song"] < 4), key=lambda r: (r["place"], r["utc"]))
    tally = {"fast": [0, 0], "slower": [0, 0]}; number = 0; before = None
    for r in good:
        if before is None or before["place"] != r["place"] or r["utc"] - before["utc"] >= 6 * 3600: number += 1; had = set()
        before = r; kind = "fast" if r["opening_ms"] < 500 else "slower"; r["encounter"] = number
        if kind not in had: had.add(kind); r["votes"] = kind; tally[kind][0] += r["line_v"] >= .3; tally[kind][1] += 1
    return len(good), number, tally


if __name__ == "__main__":
    rows = [r for f in sys.argv[1].split(",") for r in csv.DictReader(open(f)) if int(r["near"]) >= 1]; sound = sys.argv[3] if len(sys.argv) > 3 else None
    with ProcessPoolExecutor(int(os.environ.get("PROCESSES", 2))) as pool: R = list(pool.map(read, [(r, sound) for r in rows]))
    good, number, tally = count(R)
    names = ["recorder", "file", "at_s", "found", "utc", "opening_ms", "clicks", "until_s", "line_z", "line_v", "line_delay_ms", "backwards_z", "beat", "clean", "low_db", "mid_db", "high_db", "song", "encounter", "votes"]
    with open(sys.argv[2], "w", newline="") as f:
        w = csv.DictWriter(f, names, extrasaction="ignore", lineterminator="\n"); w.writeheader(); w.writerows(R)
    print(f"{len(rows)} calls in company, {sum(r['found'] == 'yes' for r in R)} found again, {good} readable, {number} encounters")
    for kind, (k, n) in tally.items(): print(f"  {kind:6s} start: the caller goes down in {k} of {n}")
    (a, n), (c, m) = tally["fast"], tally["slower"]
    if n and m: print("  one-sided Fisher p %.3g" % (sum(math.comb(n, x) * math.comb(m, a + c - x) for x in range(a, min(n, a + c) + 1)) / math.comb(n + m, a + c)))
