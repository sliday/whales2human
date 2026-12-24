"""T-1045. Rebuild both views' denominators from audio before opening their reports."""
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, lfilter
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from missed_inputs import DEC19, inputs, report

RATE = 50000
END = 600*RATE
SENSORS = ("A1", "A2", "A3", "C", "B1", "B2", "B3")
ORDERS = {"A": (0, 1, 2, 3, 4, 5, 6), "B": (6, 4, 5, 3, 0, 1, 2)}


def detect(path, start):
    """Direct-form filter, explicit RMS and a fresh lead-in for each 20 s block."""
    b, a = butter(4, [.04, .20], btype="bandpass")
    wide = [{} for _ in SENSORS]  # tick -> weak
    narrow = [[] for _ in SENSORS]
    with sf.SoundFile(path) as audio:
        assert (audio.samplerate, audio.channels, len(audio)) == (200000, 7, 4*END)
        for begin in range(start, END, 20*RATE):
            base = max(start, begin-65000)
            stop = begin+20*RATE
            audio.seek(4*base)
            raw = audio.read(4*(min(stop+2500, END)-base))
            for ch in range(7):
                y = lfilter(b, a, raw[:, ch])[::4]
                rms = np.sqrt(np.convolve(np.pad(y*y, 12, mode="symmetric"),
                                          np.full(25, .04), "valid"))
                peaks = np.flatnonzero(rms == maximum_filter1d(rms, 301))
                ticks = peaks+base
                peaks = peaks[(ticks >= max(begin, start+55000)) & (ticks < min(stop, END-5000))]
                # Only pre-peak samples, aligned down to the preceding tenth second.
                bins = (peaks-50013)//5000
                for k in np.unique(bins):
                    ref = np.median(rms[k*5000:k*5000+RATE])
                    if ref <= 0:
                        continue
                    ix = peaks[bins == k]
                    for j in ix[rms[ix] >= 2.3*ref]:
                        t = int(j+base)
                        narrow[ch].append(t)
                        if rms[j] >= 2.8*ref and rms[j] == rms[j-1250:j+1251].max():
                            wide[ch][t] = bool(rms[j] < 5*ref)
    return wide, narrow


def near(seq, t, d):
    return seq[bisect_left(seq, t-d):bisect_right(seq, t+d)]


def chains(times, counts):
    """Grow paths in reference time. Only unique longest matches survive."""
    ref, left, right = times
    taken_l, taken_r = set(), set()
    live = {}
    serial = 0
    for t in ref:
        live = {k: v for k, v in live.items() if v[-1][0] >= t-100000}
        options = [[t, u, v] for u, v in product(near(left, t, 11050), near(right, t, 10000))
                   if u not in taken_l and v not in taken_r and abs(u-v) <= 10350]
        if not options:
            counts["no triple"] += 1
            continue
        counts["candidates"] += len(options)
        matches = []
        for k, seq in live.items():
            prior, u, v = seq[-1]
            step = t-prior
            for q in options:
                if max(abs(q[1]-u-step), abs(q[2]-v-step)) <= 150:
                    matches.append((len(seq), k, q))
        best = max((n for n, _, _ in matches), default=0)
        top = [(k, q) for n, k, q in matches if n == best]
        surviving = top[0][0] if len(top) == 1 else None
        for _, k, _ in matches:
            if k != surviving:
                live.pop(k, None)
        if surviving is None:
            if top:
                counts["ties"] += 1
            for q in options:
                live[serial] = [q]
                serial += 1
            continue
        path = live[surviving]
        path.append(top[0][1])
        counts["extensions"] += 1
        if len(path) == 2:
            counts["confirmed paths"] += 1
        for _, u, v in path[-2:]:
            taken_l.add(u)
            taken_r.add(v)
        for k, seq in list(live.items()):
            s, u, v = seq[0]
            if len(seq) == 1 and (s == path[0][0] or u in taken_l or v in taken_r):
                del live[k]
        yield surviving, live


def rhythm(path):
    tail = path[-4:]
    if len(tail) == 4:
        gaps = sorted(y[0]-x[0] for x, y in zip(tail, tail[1:]))
        lo, m, hi = gaps
        if lo >= 17500 and hi <= 75000 and 20*max(m-lo, hi-m) <= 3*m:
            return m


def separate(a, b):
    offsets = []
    for x, y in product(a, b):
        d, u, v = (i-j for i, j in zip(x, y))
        if not d*u*v or max(abs(u-d), abs(v-d)) < 600:
            return False
        offsets.append(d)
    offsets.sort()
    return min(offsets[j+2]-offsets[j] for j in range(14)) > 400


def rebuild(strong):
    times = [list(c) for c in strong]
    counts, used, decisions = Counter(), set(), []
    for k, paths in chains(times, counts):
        seq = paths[k]
        t = seq[-1][0]
        if t >= END-125000:
            counts["edge"] += 1
            continue
        m = rhythm(seq)
        if m is None:
            counts["short_or_irregular"] += 1
            continue
        b = seq[-4:]
        r = dict(t=t, m=m, hist=b, b=k)
        # Keep references to the growing chains but defer outcomes until the end.
        decisions.append((r, seq, len(seq), None))
        rivals = [(s[-1][0], i) for i, s in paths.items() if b[-2][0] < s[-1][0] < t
                  and rhythm(s) and separate(s[-4:], b)]
        if not rivals:
            counts["no_A"] += 1
            continue
        cue, j = max(rivals)
        a = paths[j][-4:]
        if t in used or cue in used:
            counts["reuse"] += 1
            continue
        if any(abs(u-v) < 1200 for col in zip(*(a+b)) for u, v in combinations(col, 2)):
            counts["overlap"] += 1
            continue
        used.update((t, cue))
        busy = bisect_left(times[0], t)-bisect_left(times[0], t-100000) >= 6
        weak = any(d[u] for d, u in zip(strong, b[-1]))
        uneven = any(20*abs(y[0]-x[0]-m) > m for x, y in zip(b, b[1:]))
        decisions[-1] = (r, seq, len(seq), paths[j])
        r.update(a=j, ahist=a, choices=len(rivals), busy=busy, weak=weak,
                 uneven=uneven, base=1+busy+weak+uneven)
    controls = {}
    for r, seq, n, other in decisions:
        t, m = r["t"], r["m"]
        r.update(status="missing", gap=0)
        if "a" in r:
            r["next_a"] = next((q for q in other if q[0] > t), None)
        if len(seq) > n:
            end = seq[n]
            gap = end[0]-t
            r.update(end=end, status="early" if gap <= 12500 else "ok", gap=gap)
            if "a" in r and any(u >= v for u, v in zip(r["ahist"][-1], end)):
                r["status"] = "order"
        if len(seq) > n+1:
            r["second"] = seq[n+1]
            total = seq[n+1][0]-t
            if (r["status"] == "ok" and total <= 100000 and
                    10*max(abs(gap-m), abs(total-gap-m)) <= m):
                controls.setdefault(t//1500000, (t, end, seq[n+1]))
    return counts, [d[0] for d in decisions], list(controls.values())


def alignment(trial, target, value, strong, narrow, radius, start):
    """Align all five undisputed pulses. Include absent and ambiguous witnesses."""
    history = [q[0] for q in trial["hist"]]+[trial["end"][0]]
    ref = history[3]
    if history[0]-radius-200 < start+55000 or history[-1]+radius+200 >= END-5000:
        assert value["n"] == -1
        return
    offsets = []
    for u in near(strong, ref, radius):
        candidates = [near(strong, t+u-ref, 200) for t in history]
        if all(len(a) == 1 for a in candidates):
            offsets.append([a[0] for a in candidates])
    assert len(offsets) == value["n"]
    if len(offsets) == 1:
        anchors, = offsets
        assert anchors == value["anchors"]
        center = target+anchors[3]-ref
        assert center == value["expected"]

        def accepted(ms):
            j = center+50*ms
            core = near(narrow, j, 200)
            if len(core) == 1 and all(not near(narrow, j+d, 200) for d in (-2000, -1000, 1000, 2000)):
                return core[0]

        assert accepted(0) == value["hit"]
        assert sorted(value["false"]) == [d for d in range(-150, 151, 10) if abs(d) >= 60 and accepted(d)]


def intervene(times, r, ch, tick, remove=False):
    """Trace the same path IDs with one peak removed or inserted."""
    changed = times.copy()
    if remove:
        assert tick in times[ch]
        changed[ch] = [v for v in times[ch] if v != tick]
    else:
        assert tick not in times[ch]
        changed[ch] = sorted([*times[ch], tick])
    history, first = False, {}
    for k, active in chains(changed, Counter()):
        t = active[k][-1][0]
        if t > r["t"]+100000:
            break
        if t == r["t"]:
            history = k == r["b"] and active[k][-4:] == r["hist"]
            if "a" in r:
                history &= active.get(r["a"], [])[-4:] == r["ahist"]
        if t > r["t"]:
            first.setdefault(k, active[k][-1])
    same_a = "a" not in r or first.get(r["a"]) == r["next_a"]
    return history, first.get(r["b"]), same_a


def compare(found, record, order, strong, narrow, start):
    counts, rows, controls = found
    assert counts == Counter(record["counts"]), (counts, record["counts"])
    assert record["primary"] == [len(strong[i]) for i in order]
    assert record["relaxed"] == [len(narrow[i]) for i in order]
    assert controls == [(r["t"], r["target"], r["second"]) for r in record["controls"]]
    hidden = {r["t"]: r for r in record["controls"]}
    checks = Counter(views=1, regular=len(rows), controls=len(controls))
    lists = [list(d) for d in strong]
    times = [lists[i] for i in order[:3]]
    for r, old in zip(rows, record["rows"], strict=True):
        for k, v in r.items():
            assert v == old[k], (r["t"], k, v, old[k])
        for key in ("a", "end", "second"):
            assert (key in r) == (key in old), (r["t"], key)
        checks["pairs"] += int("a" in r)
        checks["scored"] += int("a" in r and r["status"] == "ok")
        pause = r["status"] == "ok" and 5*r["gap"] >= 8*r["m"]
        assert pause == ("repair" in old)
        if pause:
            checks["pauses"] += 1
            if old["repair"] in ("restored", "track_change"):
                hit, = old["hits"]
                ch, = hit["missing"]
                tick = hit["tri"][ch]
                assert tick in narrow[order[ch]]
                same, end, same_a = intervene(times, r, ch, tick)
                assert (same, end, same_a) == (old["same_history"], old["new_b"], old["same_a"])
                assert (same and end == hit["tri"] and same_a) == (old["repair"] == "restored")
                checks["edits"] += 1
            target = old["hits"][0]["tri"][0] if old["hits"] else r["t"]+r["m"]
            w = old["witness"]
        elif r["t"] in hidden:
            same, end, _ = intervene(times, r, 1, r["end"][1], remove=True)
            assert (same and end == r["second"]) == hidden[r["t"]]["doubled"]
            target, w = r["end"][0], hidden[r["t"]]["witness"]
            r = dict(r, end=r["second"])
        else:
            continue
        for ch in order[3:]:
            alignment(r, target, w[SENSORS[ch]], lists[ch], narrow[ch],
                      75000 if ch == 3 else 175000, start)
    return checks


def main(root, only):
    if not __debug__:
        raise RuntimeError("Run without -O to enable all checks")
    totals = {side: Counter() for side in ORDERS}
    for name, digest in inputs(root, only).items():
        start = 300*RATE if name == DEC19 else 0
        strong, narrow = detect(root/name, start)
        for side, order in ORDERS.items():
            found = rebuild([strong[i] for i in order[:3]])
            old = report(root, name, digest, side)
            counts = compare(found, old, order, strong, narrow, start)
            totals[side].update(counts)
            print(name, side, dict(counts), flush=True)
    for side, counts in totals.items():
        print("total", side, dict(counts))


if __name__ == "__main__":
    main(Path(sys.argv[1]), sys.argv[2:])
