"""T-834. Can a pulse pattern identify a later click across receivers?"""
import argparse
import csv
import json
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy import ndimage, signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bottom_pressure as bp
import close_lead as buoy
import sensor_shape as tags

MS = bp.MS  # 50 ticks/ms on bottom paths, raw measurements at 4x
DEV = {"2023-12-19--22-00-00.flac": 300, "2023-12-19--22-10-00.flac": 0,
       "2023-12-21--22-00-00.flac": 0}


@lru_cache
def band(rate):
    return signal.butter(4, (4000, 20000), "bandpass", fs=rate, output="sos")


def measure(raw, rate):
    """[peak level, 91 lag features] for the click and the -30 ms control."""
    ms = rate//1000
    if len(raw) != 56*ms or not np.isfinite(raw).all():
        raise ValueError("incomplete waveform")
    y = signal.sosfilt(band(rate), raw)
    out = []
    for end in (56*ms, 26*ms):
        x = y[end-24*ms:end]
        power = np.mean(x.reshape(240, -1)**2, axis=1)
        peak = np.max(np.convolve(power, np.ones(5)/5, "valid"))
        rms = np.sqrt(power)
        u = rms - rms.mean()
        ac = np.correlate(u, u, "full")[249:340]  # lags 10..100
        norm = np.linalg.norm(ac)
        if norm == 0:
            raise ValueError("flat waveform")
        out.append(np.r_[10*np.log10(peak), ac/norm])
    return np.stack(out), bool(np.max(np.abs(raw[-24*ms:])) >= .999)


def credit(a, b):
    # Swapped minus direct squared distance is twice this dot product.
    margin = np.dot(a[0]-a[1], b[0]-b[1])
    return float((np.sign(margin)+1)/2)


def unusual(x):
    old = x[:3]
    return int(np.linalg.norm(x[3]-old.mean(axis=0)) >
               max(np.linalg.norm(u-v) for u, v in combinations(old, 2)))


def assign(data):
    """Receiver x path x click x (signal, control) x feature."""
    x = data[:, :, :, 0, :]
    q = x[0, :, 3]
    db = np.median(x[1, :, :3, 0], axis=1)
    small_ref, small_q = abs(db[0]-db[1]) <= 3, abs(q[0, 0]-q[1, 0]) <= 3
    level = credit(q[:, 0], db)
    local = credit(q[:, 0], np.median(x[0, :, :3, 0], axis=1))

    def shape(i, w=0):
        template = data[i, :, :3, w, 1:].mean(axis=1)
        return credit(data[0, :, 3, w, 1:], template)

    other = {}
    if len(x) > 2:
        other = dict(third=shape(2), third_db=credit(q[:, 0], np.median(x[2, :, :3, 0], axis=1)))
    return dict(profile=shape(1), level=level,
                combined=shape(1) if small_ref or small_q else level,
                within=shape(0), local=local, same=credit(q[:, 1:], x[1, :, 3, 1:]),
                blank=shape(1, 1), ref3=int(small_ref), query3=int(small_q),
                flag=unusual(x[0, 0, :, 1:]), own=unusual(x[0, 1, :, 1:]),
                loud=unusual(x[0, 0, :, 0]), **other)


def separated(times, ms, width=24):
    return all(min(np.diff(sorted(v))) >= width*ms for v in times)


def tag_check(root):
    calls, audio = tags.may_inputs(root)
    for key, links in tags.links(calls, False):
        for p, q in tags.pairings(links, False):
            views = list(zip(p[:2], q[:2]))
            times = [[t for c in pair for t in c.marks[:4]] for pair in views]
            label = [c.key for pair in views for c in pair]
            if not separated(times, 60):
                print("tag overlap", label)
                continue
            z = [measure(audio[c.file][t-2640:t+720], 60000)
                 for pair in views for c in pair for t in c.marks[:4]]
            data = np.stack([v for v, _ in z]).reshape(2, 2, 4, 2, -1)
            print("tag", label, "clipped views", sum(clip for _, clip in z))
            for i in (1, 0):
                roles = [c.role for c in views[i]]
                win = credit(data[i, :, 3, 0, 0], roles)
                print("query", key[i], "louder focal", win, assign(data[[i, 1-i]]))


def views(f, times, sensors, step):
    ms = f.samplerate//1000
    signals, clipped = [], 0
    for ch, marks in zip(sensors, times, strict=True):
        for t in marks:
            f.seek(int(t)*step-44*ms)
            v, clip = measure(f.read(56*ms)[:, ch], f.samplerate)
            signals.append(v)
            clipped += clip
    return np.stack(signals).reshape(len(sensors), 2, 4, 2, -1), clipped


def intervening(f, channels, boxes, t, gap, last, da):
    """Inspect the covered buoy alarm for an earlier unmarked arrival."""
    ms = buoy.MS
    if da is None:
        print("unavailable fourth delay")
        return
    start = t-2500*ms
    f.seek(start)
    raw = f.read(gap+2800*ms)[:, [1, 2, 3, 0]]
    z = signal.sosfilt(buoy.FILTER, raw.T)
    relaxed = []
    for ch in z:
        rms = np.sqrt(np.maximum(0, ndimage.uniform_filter1d(ch**2, 50)))
        maxima = np.flatnonzero(ndimage.maximum_filter1d(rms, 601) == rms)
        # Previous full second on the WAV clock, as for #87.
        hits = []
        for j in maxima:
            if t < start+j < t+gap+200*ms:
                end = (start+j-ms)//buoy.RATE*buoy.RATE-start
                bg = np.median(rms[end-buoy.RATE:end])
                if rms[j] >= 2.3*bg > 0:
                    hits.append(int(j+start))
        relaxed.append(hits)

    def cc(ch, u, v):
        a, b = u-start, v-start
        template = ch[a-60:a+60]
        block = ch[b-100:b+100]
        norm = np.sqrt(np.convolve(block**2, np.ones(120), "valid")*(template@template))
        return np.max(np.abs(np.correlate(block, template))/np.maximum(norm, 1e-24))

    for label, peaks in (("broad", channels), ("relaxed", relaxed)):
        for shift in (0, -40, -20, 20, 40):
            found, best = 0, None
            for s in peaks[0]:
                if not t+250*ms < s < t+gap-12*ms:
                    continue
                d = [last.x+shift*ms, last.y, da]
                windows = [buoy.window(c, s+v, 4*ms) for c, v in zip(peaks[1:], d)]
                for other in product(*windows):
                    before = (*last.times(), t+da)
                    now = (s, *other)
                    corr = [cc(ch, u, v) for ch, u, v in zip(z, before, now)]
                    err = [p-s-v for p, v in zip(other, d)]
                    print(label, "C shift", shift, "ticks", now, "errors", err,
                          "median cc", round(np.median(corr), 4), np.round(corr, 4))
                    found += 1
                    best = min(best or (float("inf"),), (max(map(abs, err)), *now))
            print(label, "C shift", shift, "candidates", found)
            if best and not shift:
                _, s, c, _, _ = best
                outside = min(max(lo-s, 0, s-hi) for lo, hi in boxes)
                closest = min(channels[1], key=lambda j: abs(j-c))
                print("least timing error", best, "gap", s-t, "outside box", outside,
                      "nearest broad C", closest, "residual", closest-s-last.x)


def marked_return(table, t, a, b):
    if t > 270*buoy.RATE-2500*buoy.MS:
        return "edge", 0
    m = sorted(v.t-u.t for u, v in zip(b, b[1:]))[1]
    for s, options in table.items():
        if t < s <= t+2*buoy.RATE:
            fits = [p for p in options if max(abs(p.x-b[-1].x), abs(p.y-b[-1].y)) <= buoy.TOL]
            if not fits:
                continue
            if (len(fits) != 1 or s-t <= 250*buoy.MS or
                    min(v-u for u, v in zip(a[-1].times(), fits[0].times())) <= 0):
                return "unverified", s-t
            return ("break" if 10*abs(s-t-m) > m else "regular"), s-t
    return "missing", 0


def buoy_check(root, details):
    hashes = tags.manifest("close-lead.sha256")
    for f in (buoy.WAV, *buoy.TASKS):
        buoy.verify(root/f, hashes)
    ms = buoy.MS
    with sf.SoundFile(root/buoy.WAV) as f:
        if (f.samplerate, f.channels, len(f)) != (100000, 4, 27090629):
            raise ValueError(buoy.WAV)
        channels = []
        for ch in (1, 2, 3, 0):
            f.seek(0)
            # Only use broadband detections. Drop the last fractional second.
            channels.append(buoy.detect(f.read(270*buoy.RATE, dtype="float32")[:, ch])[1])
        marked = []
        for task in buoy.TASKS:
            with (root/task).open(encoding="utf-8-sig") as src:
                boxes = [(round(float(r["onset"])*buoy.RATE), round(float(r["offset"])*buoy.RATE))
                         for r in csv.DictReader(src) if r["species"] == "sperm whale"]
            if task == buoy.TASKS[0]:
                main_boxes = boxes
            ref = channels[0]
            hits = [ref[bisect_left(ref, l-2*ms):bisect_right(ref, h+2*ms)] for l, h in boxes]
            marked.append({t for v in hits for t in v})
            print(task, "boxes, multiple, distinct peaks", len(boxes),
                  sum(len(v) > 1 for v in hits), len(marked[-1]))
        bounds = [v*ms for v in buoy.LIMITS[0]]
        count, used, history = Counter(), set(), set()
        table = buoy.triples([sorted(marked[0]), *channels[1:3]], bounds)
        paths = buoy.histories(table, 4, count)
        print("buoy peaks BCDA", list(map(len, channels)), "four-click histories", len(paths))
        for t, b in paths.items():
            choices = [a for s, a in paths.items() if b[-2].t < s < t and buoy.distinct(a, b)]
            if not choices:
                count["no partner"] += 1
                continue
            a = choices[-1]
            times = list(zip(*(p.times() for p in a+b)))
            if used.intersection([t, a[-1].t]):
                count["reused"] += 1
                continue
            if not separated(times, ms):
                count["overlap"] += 1
                continue
            used.update([t, a[-1].t])
            check = all(v in marked[1] for v in times[0])
            da, db = [buoy.fourth(s, channels[3], bounds[3]) for s in (a, b)]
            fourth = None not in (da, db) and abs(da-db) >= 12*ms
            data, clip = views(f, times, (1, 2, 3), 1)
            r = assign(data)
            count.update(pairs=1, also_task2=int(check), fourth=int(fourth),
                         profile=r["profile"], level=r["level"], combined=r["combined"])
            fresh = history.isdisjoint(times[0])
            if fresh:
                history.update(times[0])
                count.update(fresh=1, fresh_profile=r["profile"], fresh_level=r["level"])
            outcome, gap = marked_return(table, t, a, b)
            count[("flag " if r["flag"] else "no flag ")+outcome] += 1
            if r["flag"] and outcome in ("break", "regular"):
                intervening(f, channels, main_boxes, t, gap, b[-1], db)
            if details:
                r.update(ticks=times, task2=check, fourth_offsets=[da, db], clipped=clip,
                         fresh=fresh, outcome=outcome, gap=gap)
                print("buoy", json.dumps(r, separators=(",", ":")))
        print("buoy check", dict(count))


def strict_delays(a, b):
    offsets = sorted(p.t-q.t for p in a for q in b)
    return (all(v-u > 16*MS for u, v in zip(offsets, offsets[2:]))
            and all(max(abs(p.x-q.x), abs(p.y-q.y)) <= MS
                    for s in (a, b) for p, q in zip(s, s[1:])))


def issue(channels, f, count):
    """Like #70, retaining the histories and removing repeated queries before follow-up."""
    ref = [p.t for p in channels[0]]
    rows, pending, used, history = [], {}, set(), set()
    for t, k, active in bp.tracks(channels, count):
        b = active[k][-4:]
        if k in pending:
            r = pending.pop(k)
            gap = t-r["t"]
            after = all(i < j for i, j in zip(r["a"], b[-1].times))
            r.update(gap=gap, status="early" if gap <= 250*MS else "ok" if after else "order",
                     follow=b[-1].times)
        if t >= 600*bp.RATE-2500*MS:
            count["edge"] += 1
            continue
        m = bp.period(b)
        if m is None:
            count["irregular/short"] += 1
            continue
        choices = [(s[-1].t, j) for j, s in active.items() if b[-2].t < s[-1].t < t
                   and bp.period(s) and bp.distinct(s[-4:], b)]
        if not choices:
            count["no separate A"] += 1
            continue
        s, j = max(choices)
        a = active[j][-4:]
        times = list(zip(*(p.times for p in a+b)))
        if used.intersection((s, t)):
            count["reused"] += 1
            continue
        if not separated(times, MS):
            count["overlap"] += 1
            continue
        used.update((s, t))
        if f is None:  # displaced detector, count only
            continue
        fresh = history.isdisjoint(times[0])
        if fresh:
            history.update(times[0])
        busy = bisect_left(ref, t)-bisect_left(ref, t-2*bp.RATE) >= 6
        uneven = any(abs(v.t-u.t-m)*20 > m for u, v in zip(b, b[1:]))
        base = .1*(1+busy+uneven+b[-1].weak)
        data, clip = views(f, times, (0, 1, 2), 4)
        r = dict(t=t, ids=(j, k), ticks=times, a=a[-1].times, m=m, base=base,
                 busy=busy, uneven=uneven, weak=b[-1].weak, clipped=clip,
                 one=len(choices) == 1, fresh=fresh, strict=strict_delays(a, b),
                 ordered=all(i < j for i, j in zip(a[-1].times, b[-1].times)),
                 isolated=separated(times, MS, 54),
                 repeat=[unusual(z[0, :, 0, 1:]) for z in data[1:]],
                 past=max(times[1][i] for i in (0, 1, 2, 4, 5, 6))+24*MS <= s,
                 **assign(data),
                 status="missing", gap=0, hidden=False)
        rows.append(r)
        pending[k] = r
    count["pairs"] = len(used)//2
    count.update(r["status"] for r in rows)
    return rows


def check_hidden(channels, rows, f, primary):
    """Screen for earlier compatible weaker peaks. Never reassign outcomes."""
    ref, x, y = [[p.t for p in c] for c in channels]
    original = [{p.t for p in c} for c in primary]
    relaxed = [{p.t: p for p in c} for c in channels]
    for r in rows:
        if r["status"] != "ok":
            continue
        t, u, v = (a[-1] for a in r["ticks"])
        start = bisect_right(ref, t+250*MS)
        stop = bisect_left(ref, t+r["gap"]-12*MS)
        r["hidden"] = any(buoy.window(x, s+u-t, 3*MS) and buoy.window(y, s+v-t, 3*MS)
                          for s in ref[start:stop])
        gap, m = r["gap"], r["m"]
        r["alternative"] = gap
        if 5*gap < 8*m:
            continue
        # Repeat the timing and waveform challenge of #70 on these selected pairs.
        options = defaultdict(list)
        for s in ref[start:stop]:
            if 13*m <= 20*(s-t) <= 27*m and 2*(t+gap-s) >= m:
                for shift in (0, -40, -20, 20, 40):
                    peaks = buoy.window(x, s+u-t+shift*MS, 3*MS)
                    for i, j in product(peaks, buoy.window(y, s+v-t, 3*MS)):
                        options[shift].append((s, i, j))
        anchor = SimpleNamespace(b=bp.Triple(t, u-t, v-t, (), r["weak"]), gap=gap)
        r["alternative"] = bp.waveform_check(f, anchor, options, original, relaxed)


def scores(rows):
    names = ("profile", "level", "combined", "within", "same", "blank", "third", "local", "third_db")
    accuracy = np.array([[r[k] for k in names] for r in rows])
    print("pairs", len(rows), "wins", dict(zip(names, accuracy.sum(axis=0).tolist())),
          "profile alone/level alone", int(sum(accuracy[:, 0] > accuracy[:, 1])),
          int(sum(accuracy[:, 0] < accuracy[:, 1])),
          "combined alone/level alone", int(sum(accuracy[:, 2] > accuracy[:, 1])),
          int(sum(accuracy[:, 2] < accuracy[:, 1])))
    return accuracy.mean(axis=0)


def forecast(rows):
    p = np.array([r["base"] for r in rows])
    alarms = np.array([[0, r["flag"], r["own"], r["loud"]] for r in rows])
    y = np.array([10*abs(r["gap"]-r["m"]) > r["m"] for r in rows], int)
    losses = (p[:, None]+.1*alarms-y[:, None])**2
    print("returns", len(rows), "breaks", y.sum(), "flags", alarms[:, 1].sum(),
          "flagged breaks", y@alarms[:, 1], "Brier base A B dB", losses.mean(axis=0).round(7))
    return losses.mean(axis=0)


def groups(rows, key="day"):
    result = defaultdict(list)
    for r in rows:
        result[r[key]].append(r)
    return result


def uncertainty(label, delta):
    # Dates are the resampling unit. Sparse samples give coarse sensitivity limits.
    rng = np.random.default_rng(834)
    boot = rng.choice(delta, size=(10000, len(delta))).mean(axis=1)
    omit = (delta.sum()-delta)/(len(delta)-1) if len(delta) > 1 else []
    print(label, "gain", round(delta.mean(), 7),
          "bootstrap", np.quantile(boot, [.025, .975]).round(7),
          "omit date", np.round(omit, 7))


def rotations(rows, observed):
    rng = np.random.default_rng(834)
    null = np.zeros(9999)
    days = groups(rows)
    for day in days.values():
        for g in groups(day, "file").values():
            a = np.array([r["flag"] for r in g])
            delta = [.2*(int(10*abs(r["gap"]-r["m"]) > r["m"])-r["base"])-.01 for r in g]
            shifts = rng.integers(len(g), size=(len(null), 1))
            shifted = a[(np.arange(len(g))-shifts) % len(g)]
            null += (shifted*delta).sum(axis=1)/len(day)/len(days)
    print("rotation upper tail", (1+sum(null >= observed-1e-12))/10000)


def report(rows):
    if not rows:
        print("no pairs")
        return
    a, b, bounds = [], [], []
    for d, day in groups(rows).items():
        ids = {(r["file"], i) for r in day for i in r["ids"]}
        print(d, "paths", len(ids), "unverified flagged",
              sum(r["flag"] for r in day if r["status"] != "ok"))
        a.append(scores(day))
        print("A1 flags repeated on 0,1,2 other receivers",
              np.bincount([sum(r["repeat"]) for r in day if r["flag"]], minlength=3))
        verified = [r for r in day if r["status"] == "ok"]
        actual = np.zeros(2)
        if verified:
            b.append(forecast(verified))
            actual += (b[-1][0]-b[-1][1])*len(verified)
        for r in day:
            if r["status"] != "ok" and r["flag"]:
                actual += .2*(np.array([0, 1])-r["base"])-.01
        bounds.append(actual/len(day))
    a = np.array(a)
    print("equal dates profile level combined within same blank third local third_db", a.mean(axis=0).round(6))
    uncertainty("profile", a[:, 0]-a[:, 1])
    uncertainty("combined", a[:, 2]-a[:, 1])
    uncertainty("within A1", a[:, 3]-a[:, 7])
    uncertainty("from A3", a[:, 6]-a[:, 8])
    for key in ("past", "ref3", "query3", "either3", "both3", "fresh", "strict", "isolated", "one", "clean"):
        g = [r for r in rows if r[key]]
        if g:
            print(key, "dates", len(groups(g)), end=" ")
            scores(g)
    if not b:
        print("no returns")
        return
    b = np.array(b)
    print("equal dates Brier", b.mean(axis=0).round(7))
    print("all issued saving bounds", np.mean(bounds, axis=0).round(7))
    delta = b[:, 0]-b[:, 1]
    uncertainty("Brier", delta)
    verified = [r for r in rows if r["status"] == "ok"]
    rotations(verified, delta.mean())
    alt = [dict(r, gap=r["alternative"]) for r in verified]
    print("waveform sensitivity, changed", sum(r["gap"] != r["alternative"] for r in verified))
    adjusted = []
    for d, g in groups(alt).items():
        print(d, end=" ")
        adjusted.append(forecast(g))
    print("waveform equal dates", np.mean(adjusted, axis=0).round(7))
    for key in ("steady", "ordered", "no_hidden", "not_double", "one", "strict", "fresh"):
        g = [r for r in verified if r[key]]
        if g:
            print(key, "dates", len(groups(g)), end=" ")
            forecast(g)


def overlap(root, rows, details):
    """Can two bottom histories also be located in the human-marked interval?"""
    # #87 clock. From 22:10 file start to WAV sample 0, in 100 kHz ticks.
    offset = (1310-887)*buoy.RATE+buoy.START
    with (root/buoy.TASKS[0]).open(encoding="utf-8-sig") as src:
        stamps = sorted(round((float(r["onset"])+float(r["offset"]))*buoy.RATE/2)
                        for r in csv.DictReader(src) if r["species"] == "sperm whale")

    def locate(v):
        found = []
        for a in buoy.window(stamps, v[-1], 5*buoy.RATE):
            hits = [buoy.window(stamps, p+a-v[-1], 4*buoy.MS) for p in v]
            if all(len(h) == 1 for h in hits):
                found.append([h[0] for h in hits])
        return found

    counts = Counter()
    for r in rows:
        if r["file"] != "2023-12-19--22-10-00.flac":
            continue
        counts["file"] += 1
        v = [2*t-offset for t in r["ticks"][0]]
        if min(v) < 5*buoy.RATE:
            continue
        counts["covered"] += 1
        a, b = locate(v[:4]), locate(v[4:])
        if len(a) == len(b) == 1 and set(a[0]).isdisjoint(b[0]):
            counts["matched"] += 1
        if details:
            print("overlap", r["t"], "A/B possible alignments", len(a), len(b))
    print("bottom to species marks", dict(counts))

def remote_check(channels, rows, start):
    """Withheld B1-B3. No use in the forecasts or main assignments."""
    peaks = [[p.t for p in ch] for ch in channels]
    count = Counter()

    def locate(times, v, move):
        matches = []
        for s in buoy.window(times, v[-1]+move, 3500*MS):
            hits = [buoy.window(times, s+t-v[-1], 4*MS) for t in v]
            if all(len(h) == 1 for h in hits):
                matches.append([h[0] for h in hits])
        return matches[0] if len(matches) == 1 else None

    # Both controls must fit inside the detector's [start + 1.1 s, 599.9 s) coverage.
    guard = (10000+3500+4)*MS
    for r in rows:
        v = r["ticks"][0]
        if min(v)-guard < start*bp.RATE+1100*MS or max(v)+guard >= 600*bp.RATE-100*MS:
            count["edge"] += 1
            continue
        count["tested"] += 1
        r["remote"] = []
        for move in (-10, 0, 10):
            pairs = []
            for ch in peaks:
                a, b = (locate(ch, seq, move*bp.RATE) for seq in (v[:4], v[4:]))
                if a and b and set(a).isdisjoint(b):
                    pairs.append(np.array(a+b))
            delays = (i-j for i, j in combinations(pairs, 2))
            ok = any(max(abs(d)) <= 240*MS and abs(d[3]-d[7]) >= 12*MS for d in delays)
            r["remote"].append((len(pairs), ok))
            count[move, "any sensor"] += int(bool(pairs))
            count[move, "separated"] += int(ok)
    print("B1-B3", list(map(len, channels)), dict(count))


def run(root, mode, details):
    if mode in ("tags", "dev"):
        tag_check(root)
    if mode in ("buoy", "dev"):
        buoy_check(root, details)
    if mode in ("tags", "buoy"):
        return
    manifest = tags.manifest("bottom-pressure.sha256" if mode == "dev" else "path-profile.sha256")
    rows = []
    for name in DEV if mode == "dev" else manifest:
        path, digest, start = root/name, manifest[name], DEV.get(name, 0)
        channels = bp.peaks(path, digest, start)
        count = Counter()
        with sf.SoundFile(path) as f:
            trials = issue(channels, f, count)
        shifted = []
        for move in (-bp.RATE, bp.RATE):
            decoy = Counter()
            other = [bp.Peak(p.t+move, p.rms, p.ratio) for p in channels[1]
                     if start*bp.RATE <= p.t+move < 600*bp.RATE]
            issue([channels[0], other, channels[2]], None, decoy)
            shifted.append(decoy["pairs"])
        print(name, "A2 -1s/+1s", shifted, "peaks", list(map(len, channels)),
              "issued", len(trials), dict(count), flush=True)
        if count["ok"]:
            with sf.SoundFile(path) as f:
                check_hidden(bp.peaks(path, digest, start, audit=True), trials, f, channels)
        if trials:
            remote_check(bp.peaks(path, digest, start, first=4), trials, start)
        for r in trials:
            r.update(day=name[:10], file=name, either3=r["ref3"] or r["query3"],
                     both3=r["ref3"] and r["query3"], clean=not r["clipped"], steady=not r["uneven"], no_hidden=not r["hidden"],
                     not_double=5*abs(r["gap"]-2*r["m"]) > r["m"])
            if details:
                print("trial", json.dumps(r, separators=(",", ":")))
        rows.extend(trials)
    if mode == "dev":
        overlap(root, rows, details)
    report(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("root", type=Path)
    ap.add_argument("mode", choices=["tags", "buoy", "dev", "reserve"])
    ap.add_argument("--details", action="store_true")
    args = ap.parse_args()
    run(args.root, args.mode, args.details)
