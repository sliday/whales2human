"""T-1045. Reconstruct pauses and re-track after restoring one peak. See missed-click-plan.md."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
from itertools import combinations, pairwise, product
import json
from pathlib import Path
from statistics import median
import sys

import numpy as np
from scipy import signal
import soundfile as sf

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bottom_pressure as bp
from missed_inputs import DEC19, inputs
from missed_peaks import BAND, MS, RATE, extract, strong
from missed_geometry import check

SHIFT = (-40, -20, 20, 40)
DECOYS = [sign*d for d in range(60, 151, 10) for sign in (-1, 1)]
LABELS = ("A1", "A2", "A3", "C", "B1", "B2", "B3")
VIEWS = {"A": tuple(range(7)), "B": (6, 4, 5, 3, 0, 1, 2)}


class View:
    def __init__(self, source, order):
        self.seek = source.seek
        self.source = source
        self.order = order

    def read(self, frames):
        return self.source.read(frames)[:, self.order]


def window(times, center, radius):
    return times[bisect_left(times, center-radius):bisect_right(times, center+radius)]


def profile(f, tick):
    """Reimplement #834. A1 only. The last 24 ms are centered on the peak."""
    f.seek(4*tick-8800)
    z = signal.sosfilt(BAND, f.read(11200)[:, 0])[-4800:]
    power = (z*z).reshape(240, 20).mean(axis=1)
    level = 10*np.log10(np.convolve(power, np.ones(5)/5, "valid").max())
    u = np.sqrt(power)
    u -= u.mean()
    v = np.correlate(u, u, "full")[249:340]
    return v / np.linalg.norm(v), level


def unusual(x):
    return int(np.linalg.norm(x[3]-x[:3].mean(axis=0)) >
               max(np.linalg.norm(i-j) for i, j in combinations(x[:3], 2)))


def opportunities(channels, f, counts):
    """One pass through #70, with #834 pairs nested inside the all-B audit."""
    ref = [p.t for p in channels[0]]
    used, rows, paths = set(), [], {}
    features = {}
    for t, k, active in bp.tracks(channels, counts):
        paths[k] = active[k]  # retain final sequence only for follow-up
        if t >= 600*RATE-2500*MS:
            counts["edge"] += 1
            continue
        b = active[k][-4:]
        m = bp.period(b)
        if not m:
            counts["short_or_irregular"] += 1
            continue
        r = dict(t=t, m=m, b=k, hist=[p.times for p in b])
        rows.append(r)
        choices = [(v[-1].t, j) for j, v in active.items()
                   if b[-2].t < v[-1].t < t and bp.period(v) and bp.distinct(v[-4:], b)]
        if not choices:
            counts["no_A"] += 1
            continue
        s, j = max(choices)
        a = active[j][-4:]
        if used.intersection([s, t]):
            counts["reuse"] += 1
            continue
        if any(y-x < 24*MS for ch in zip(*(p.times for p in a+b))
               for x, y in pairwise(sorted(ch))):
            counts["overlap"] += 1
            continue
        used.update([s, t])
        busy = bisect_left(ref, t)-bisect_left(ref, t-2*RATE) >= 6
        uneven = any(abs(y.t-x.t-m)*20 > m for x, y in pairwise(b))
        for p in a+b:
            if p.t not in features:
                features[p.t] = profile(f, p.t)
        shape, level = (np.array(v) for v in zip(*(features[p.t] for p in a+b)))
        r.update(a=j, ahist=[p.times for p in a], flag=unusual(shape[:4]),
                 own=unusual(shape[4:]), loud=unusual(level[:4]),
                 busy=busy, uneven=uneven, weak=b[-1].weak, choices=len(choices),
                 base=1+busy+uneven+b[-1].weak)  # tenths
    for r in rows:
        t = r["t"]
        following = [p.times for p in paths[r["b"]] if p.t > t]
        r.update(status="missing", gap=0)
        if "a" in r:
            r["next_a"] = next((q.times for q in paths[r["a"]] if q.t > t), None)
        if following:
            end = following[0]
            gap = end[0]-t
            r.update(end=end, gap=gap, status="early" if gap <= 250*MS else "ok")
            if "a" in r and any(i >= j for i, j in zip(r["ahist"][-1], end)):
                r["status"] = "order"
            if len(following) >= 2:
                r["second"] = following[1]
    return rows


def correlation(z, a, b):
    """Absolute normalized correlation of a 1.2 ms template within ±0.4 ms."""
    x, y = z[a-120:a+120], z[b-200:b+200]
    scale = np.convolve(y*y, np.ones(240), "valid") * (x@x)
    return float(np.max(abs(np.correlate(y, x))/np.sqrt(np.maximum(1e-24, scale))))


def search(f, r, loose, original, hide=None):
    """Find plausible intervening triples using only A1, A2, A3."""
    t, m, gap = r["t"], r["m"], r["gap"]
    anchor = r["hist"][-1]
    lo = t+(13*m+19)//20
    hi = t+min(27*m//20, gap-(m+1)//2)
    early = sorted(loose[0])
    later = [sorted(c) for c in loose[1:3]]
    z = None
    hits = {d: [] for d in (0, *SHIFT)}
    for x in early[bisect_left(early, lo):bisect_right(early, hi)]:
        third = window(later[1], x+anchor[2]-t, 15)
        if not third:
            continue
        for d in hits:
            second = window(later[0], x+anchor[1]-t+d*MS, 15)
            for y, w in product(second, third):
                if z is None:
                    f.seek(4*(t-15000))
                    z = signal.sosfilt(BAND, f.read(4*(gap+30000))[:, :3].T)
                tri = (x, y, w)
                cc = [correlation(v, 4*(i-t+15000), 4*(j-t+15000))
                      for v, i, j in zip(z, anchor, tri)]
                if median(cc) < .70:
                    continue
                missing = [i for i, j in enumerate(tri)
                           if j not in original[i] or (i == 1 and j == hide)]
                hits[d].append(dict(tri=tri, cc=cc, missing=missing))
    return hits


def replay(r, changed):
    """Check the exact histories and first extensions after a one-peak edit."""
    seen = False
    after = {}
    for t, k, active in bp.tracks(changed, Counter()):
        if t == r["t"]:
            seen = (k == r["b"] and [q.times for q in active[k][-4:]] == r["hist"])
            if "a" in r:
                seq = active.get(r["a"], [])
                seen &= [q.times for q in seq[-4:]] == r["ahist"]
        if t > r["t"]+2*RATE:
            break
        if t > r["t"] and k in (r["b"], r.get("a")):
            after.setdefault(k, active[k][-1].times)
    return dict(same_history=seen, new_b=after.get(r["b"]),
                same_a="a" not in r or after.get(r["a"]) == r["next_a"])


def repair(r, f, channels, loose, original):
    hits = search(f, r, loose, original)
    r.update(hits=hits[0], displaced=[len(hits[d]) for d in SHIFT])
    if not hits[0]:
        return "none"
    if len(hits[0]) != 1:
        return "ambiguous"
    h = hits[0][0]
    tri = h["tri"]
    if len(h["missing"]) != 1:
        return "not_single"
    ch, = h["missing"]
    p = loose[ch][tri[ch]]
    neighbor = p.t+p.stronger
    nxt = r.get("next_a")
    r.update(ratio=p.ratio, shift=p.stronger, by_a=bool(nxt and nxt[ch] == neighbor),
             neighbor_ratio=loose[ch][neighbor].rms/p.rms if neighbor in loose[ch] else None)
    if p.ratio < 2.8 or not p.stronger:
        return "weak"
    if p.t <= r["t"]+250*MS or tri[0] <= r["t"]+250*MS:
        return "early"
    if "a" in r and any(i >= j for i, j in zip(r["ahist"][-1], tri)):
        return "order"
    changed = channels.copy()
    changed[ch] = sorted([*channels[ch], p], key=lambda q: q.t)
    r.update(replay(r, changed))
    if r["same_history"] and r["new_b"] == tri and r["same_a"]:
        return "restored"
    return "track_change"


def alignment(peaks, hist, span, start):
    """All five anchor pulses, never the test click. Require full search coverage."""
    if (hist[0]-(span+4)*MS < start*RATE+1100*MS or
            hist[-1]+(span+4)*MS >= 600*RATE-100*MS):
        return None
    matches = []
    for p in window(peaks, hist[3], span*MS):
        off = p-hist[3]
        near = [window(peaks, t+off, 4*MS) for t in hist]
        if all(len(v) == 1 for v in near):
            matches.append([v[0] for v in near])
    return matches


def probe(peaks, target):
    center = window(peaks, target, 4*MS)
    if len(center) == 1 and not any(window(peaks, target+d*MS, 4*MS) for d in SHIFT):
        return center[0]
    return None


def witness(f, r, target, other, start):
    """Only use held-out channels after fixing a target tick on A1."""
    hist = [q[0] for q in r["hist"]]+[r["end"][0]]
    checks = {}
    for i, (label, (primary, relaxed)) in enumerate(other.items(), 3):
        matches = alignment(primary, hist, 1500 if i == 3 else 3500, start)
        z = checks[label] = dict(n=-1 if matches is None else len(matches))
        if not matches or len(matches) != 1:
            continue
        anchors, = matches
        expected = target+anchors[3]-hist[3]
        hit = probe(relaxed, expected)
        z.update(anchors=anchors, expected=expected, hit=hit,
                 near=window(relaxed, expected, 4*MS),
                 veto=[d for d in SHIFT if window(relaxed, expected+d*MS, 4*MS)],
                 false=[d for d in DECOYS if probe(relaxed, expected+d*MS)])
        if hit:
            base = anchors[3]-5000
            f.seek(4*base)
            sig = signal.sosfilt(BAND, f.read(4*(hit-base+1000))[:, i])
            z["cc"] = correlation(sig, 20000, 4*(hit-base))
    return checks


def controls(rows, f, loose, primary, channels, other, start):
    """Hide one A2 mark from discovery, then erase it from relaxed candidates as well."""
    used, out = set(), []
    for r in rows:
        slot = r["t"]//(30*RATE)
        if (r["status"] != "ok" or "second" not in r or slot in used):
            continue
        target, end = r["end"], r["second"]
        total = end[0]-r["t"]
        if (total > 2*RATE or any(10*abs(x-r["m"]) > r["m"]
                                 for x in [r["gap"], total-r["gap"]])):
            continue
        used.add(slot)
        trial = dict(r, gap=total, end=end)
        h = search(f, trial, loose, primary, hide=target[1])[0]
        # Count any unique guess, even one that would fail the replay/strength gates.
        def guess(hits):
            if len(hits) == 1 and hits[0]["missing"] == [1]:
                return hits[0]["tri"]
            return None

        erased = guess([v for v in h if v["tri"][1] != target[1]])
        corrupted = channels.copy()
        corrupted[1] = [p for p in channels[1] if p.t != target[1]]
        test = replay(r, corrupted)
        doubled = test["same_history"] and test["new_b"] == end
        out.append(dict(t=r["t"], target=target, proposed=guess(h), erased=erased,
                        doubled=doubled, second=end,
                        witness=witness(f, trial, target[0], other, start)))
    return out


def score(path, start, channels, side="A"):
    order = VIEWS[side]
    peaks = [channels[i] for i in order]
    counts = Counter()
    primary = strong(peaks)
    orig = [{p.t for p in c} for c in primary[:3]]
    loose = [{p.t: p for p in c} for c in peaks[:3]]
    with sf.SoundFile(path) as source:
        f = View(source, order)
        rows = opportunities(primary[:3], f, counts)
        for r in rows:
            if r["status"] == "ok" and r["gap"]*5 >= r["m"]*8:
                r["repair"] = repair(r, f, primary[:3], loose, orig)
        # Selection and all replays are complete. Unblind the other four microphones.
        other = {LABELS[order[i]]: ([p.t for p in primary[i]], [p.t for p in peaks[i]])
                 for i in range(3, 7)}
        for r in rows:
            if "repair" in r:
                target = r["hits"][0]["tri"][0] if r["hits"] else r["t"]+r["m"]
                r["witness"] = witness(f, r, target, other, start)
        hidden = controls(rows, f, loose, orig, primary[:3], other, start)
    check(path.parent, rows, order, LABELS)
    return dict(file=path.name, start=start, side=side, primary=list(map(len, primary)),
                relaxed=list(map(len, peaks)), counts=counts, rows=rows, controls=hidden)


def save(path, sha, start, peaks, work):
    for side in VIEWS:
        result = score(path, start, peaks, side)
        result["sha256"] = sha
        report = work/(path.name+"."+side+".json")
        report.write_text(json.dumps(result, sort_keys=True)+"\n",
                          encoding="ascii", newline="\n")
        print(path.name, side, sha, len(result["rows"]), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="folder containing the original FLACs")
    parser.add_argument("--file", action="append", help="restrict run to a listed name")
    args = parser.parse_args()
    hashes = inputs(args.root, args.file)
    work = args.root/"checks"
    work.mkdir(exist_ok=True)
    for name, sha in hashes.items():
        path = args.root/name
        start = 300 if name == DEC19 else 0
        save(path, sha, start, extract(path, start), work)


if __name__ == "__main__":
    main()
