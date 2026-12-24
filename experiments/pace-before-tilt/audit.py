"""Audit T-509 at the original decision times, then before detectable tilt."""
import csv
import hashlib
import sys
from collections import Counter
from dataclasses import dataclass, replace
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "shallow-search"))
import score as old

NS = old.NS
TICK = NS // 10
SEAM = {"078c": 163456, "091a": 64324}
PAIRS = old.DEV + [old.APRIL]
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


@dataclass(frozen=True)
class Clock:
    tag: str
    origin: int
    step: int

    @property
    def seam(self):
        return SEAM.get(self.tag, 0) * TICK

    def sensor(self, native):
        return self.origin + native + self.step * (native >= self.seam)

    def clicks(self, native):
        return self.origin + native if self.tag == "091a" else self.sensor(native)

    def local(self, now):
        return now - self.origin - self.step * (now >= self.sensor(self.seam))

    def gap(self, start, end):
        return (self.step and start < self.sensor(self.seam)
                and end > self.origin + self.seam - TICK)


def clocks(march, april):
    steps = {"078c": march, "091a": april}
    return {k: Clock(k, origin, steps.get(k, 0)*10**6)
            for a, b, delta in PAIRS for k, origin in [(a, 0), (b, delta*NS//100)]}


def wear(root):
    path = root / "deployments.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != WEAR:
        raise ValueError("Check S1639B version")
    with path.open() as f:
        return {r["tag"][-4:]: (int(r["on_whale_s"])*NS, int(r["off_whale_s"])*NS)
                for r in csv.DictReader(f)}


def grid(tags, axis, counts):
    for left, right, _ in PAIRS:
        for a, b in [(left, right), (right, left)]:
            A, B = tags[a], tags[b]
            x, y = axis[a], axis[b]
            ta, tb = x.clicks(A.t), y.clicks(B.t)
            for s in range(600, len(B.p)//10, 60):
                now = y.sensor(s*NS)
                if not 600*NS <= x.local(now) < len(A.p)*TICK:
                    continue
                j = 10*s
                counts["grid"] += 1
                if B.p[j-300:j+1].max() > 10:
                    counts["deep"] += 1
                    continue
                db, vb, pb = B.motion(j)
                start, v0, p0 = B.motion(j-250)
                if min(pb, p0) < -5 or max(vb, v0) >= .2:
                    counts["moving"] += 1
                    continue
                if j+1900 >= len(B.p):
                    counts["short"] += 1
                    continue
                if x.gap(now-45*NS, now) or y.gap(now-600*NS, now+190*NS):
                    counts["skip"] += 1
                    continue
                i = x.local(now-5*NS)//TICK
                da, va, pa = A.motion(i)
                if da < 30:
                    counts["A shallow"] += 1
                    continue
                lo, mid, hi = ta.searchsorted(now - np.array([45, 25, 5])*NS, side="right")
                cue = ta[mid:hi]
                pace = old.regular(cue)
                if len(pace) < 8:
                    counts["sparse"] += 1
                    continue
                local = tb[tb.searchsorted(now-60*NS, "right"):tb.searchsorted(now, "right")]
                if old.copies(cue, local):
                    counts["shared"] += 1
                    continue
                earlier = old.regular(ta[lo:mid])
                deep = np.flatnonzero(B.p[j-6000:j+1] > 10)
                age = (6000-deep[-1])/10 if len(deep) else 600
                history = (db/3, vb/.2, pb/15, age/180, len(local)/20,
                           da/200, va, pa/30, (mid-lo)/20,
                           (np.median(earlier)-.5)/.15 if len(earlier) else 0,
                           int(bool(len(earlier))))
                counts["accepted"] += 1
                yield old.Case(a, b, s, A.lines[mid], A.lines[hi-1], len(pace),
                               np.median(pace), history, start-B.motion(j-450)[0],
                               old.departure(B.p, j))


def availability(rows, tags, axis, verbose):
    """Retimestamp inputs of unchanged T-509 decisions, without refitting."""
    counts = Counter()
    for r in rows:
        a, b = axis[r.a], axis[r.b]
        issue = b.sensor(r.sec*NS)
        cut = (r.sec-5)*NS + b.origin - a.origin
        A = tags[r.a]
        times = A.t[A.window(cut, 20)]
        assert A.lines[A.window(cut, 20)][-1] == r.last
        late = a.clicks(times) > issue
        dt = a.sensor(cut//TICK*TICK) - issue
        counts["motion"] += int(dt > 0)
        if late.any():
            counts["clicks"] += 1
            counts["marks"] += int(late.sum())
            gaps = old.regular(times[~late])
            if len(gaps) < 8:
                counts["lost"] += 1
            elif (np.median(gaps) < .5) != (r.median < .5):
                counts["flip"] += 1
        if verbose and (late.any() or dt > 0):
            print("late", r.b, r.sec, "motion s", dt/NS, "marks", late.sum(),
                  "last s", (a.clicks(times[-1])-issue)/NS)
    return dict(counts)


def stages(rows, tags, axis, mask):
    worn, early, first = [], [], []
    exclusions, seen = Counter(), set()
    for r in rows:
        s = r.sec*NS
        t = axis[r.a].local(axis[r.b].sensor(s))
        al, ah = mask[r.a]
        bl, bh = mask[r.b]
        if not (al <= t < ah and bl <= s < bh):
            exclusions["issue "+r.b] += 1
            print("outside wear", r.b, r.sec, "A", t/NS)
            continue
        if t-45*NS < al or s-600*NS < bl or s+190*NS >= bh:
            exclusions["wear edge "+r.b] += 1
            continue
        worn.append(r)
        if (r.a == "078c" and t >= axis[r.a].seam) or (r.b == "078c" and s >= axis[r.b].seam):
            exclusions["post-step "+r.b] += 1
            continue
        B = tags[r.b]
        j = 10*r.sec
        motion = np.array([B.motion(i) for i in range(j-250, j+1)])
        if motion[:, 2].min() < -5 or motion[:, 1].max() >= .2:
            exclusions["intervening motion "+r.b] += 1
            continue
        early.append(r)
        deep = np.flatnonzero(B.p[:j+1] > 10)
        key = (r.b, deep[-1] if len(deep) else -1)
        if key not in seen:
            first.append(r)
            seen.add(key)
    print("exclusions", dict(exclusions))
    return worn, early, first


def tilted(r, tags):
    if not r.crossing:
        return r
    p = tags[r.b].pitch[10*r.sec-8:r.crossing+1]
    if np.lib.stride_tricks.sliding_window_view(p, 10).mean(axis=1).min() < -5:
        return r
    return replace(r, crossing=0)


def fit(rows, simple=False, block=False):
    idx = np.arange(len(rows))
    dates = np.array([r.day for r in rows])
    w = old.weights(rows, idx, simple, block)
    if block:
        w[np.ix_(dates == "091", dates == "090")] = 0
    y = np.array([int(r.crossing > 0) for r in rows])
    z = np.array([int(r.median < .5) for r in rows])
    denom = w.sum(axis=1)+2
    p, q = (1+w@y)/denom, (1+w@z)/denom
    return dates, y, z, w, p, q, old.update(p, q, z)


def report(label, rows, details=False, **options):
    dates, y, z, w, p, q, f = fit(rows, **options)
    scores = []
    for name, mask in [("dev", dates != "091"), ("April", dates == "091")]:
        if not mask.any():
            continue
        days = sorted(set(dates[mask]))
        mass = sum((dates == d)/sum(dates == d) for d in days)/len(days)
        loss = np.array([mass@((pred-y)**2) for pred in [p, f, 0]])
        scores.extend(loss[:2])
        print(label, name, int(mask.sum()), "history cue zero",
              *(f"{v:.8f}" for v in loss), "gain %.8f" % (loss[0]-loss[1]))
        # Post hoc: is reducing all risks as effective as reading A?
        if label in ("worn", "first"):
            print("force slower", mass@((old.update(p, q, 0)-y)**2))
            for fast in [1, 0]:
                ids = mask & (z == fast)
                print("pace", fast, "hits/n", y[ids].sum(), ids.sum())
        if not details:
            continue
        for d in days:
            sl = dates == d
            print(d, "crossings", len({(r.b, r.crossing) for r in rows
                                       if r.day == d and r.crossing}),
                  "gaps", sum(r.gaps for r in rows if r.day == d),
                  "Brier", *(round(float(np.mean((pred[sl]-y[sl])**2)), 7) for pred in [p, f]))
            for pace in [1, 0]:
                ids = np.flatnonzero(sl & (z == pace))
                print("fast" if pace else "slower", y[ids].sum(), len(ids), "prior",
                      np.mean([rows[i].prior for i in ids]) if len(ids) else "-")
        rng = np.random.default_rng(509)
        shuffled = np.tile(z, (999, 1))
        senders = np.array([r.a for r in rows])
        for a in sorted(set(senders[mask])):
            ids = np.flatnonzero(senders == a)
            steps = rng.integers(len(ids), size=(999, 1))
            shuffled[:, ids] = z[ids[(np.arange(len(ids))-steps) % len(ids)]]
        shifted = old.update(p, (1+shuffled@w.T)/(w.sum(axis=1)+2), shuffled)
        print("as good / 999", np.sum(((shifted-y)**2)@mass <= loss[1]+1e-14))
        for i in np.flatnonzero(mask):
            r = rows[i]
            print("decision", r.b, r.sec, z[i], r.crossing, p[i], f[i])
    return scores


def main(root):
    tags = old.inputs(root, PAIRS)
    mask = wear(root)
    original = [r for pair in PAIRS for r in old.opportunities(tags, pair)]
    np.testing.assert_allclose(report("original", original),
                               [.196688, .194972, .222702, .196896], atol=1e-6, rtol=0)
    counts = Counter()
    assert original == list(grid(tags, clocks(0, 0), counts))
    print("original grid", dict(counts))
    before = {(r.b, r.sec): r.median < .5 for r in original}
    for march, april in product([11230, 9000, 13000, 17000], [11230, 11268]):
        nominal = march == april == 11230
        axis = clocks(march, april)
        print("skips ms", march, april, availability(original, tags, axis, nominal))
        counts = Counter()
        repaired = list(grid(tags, axis, counts))
        after = {(r.b, r.sec): r.median < .5 for r in repaired}
        print("entered", sorted(after.keys()-before.keys()), "left", sorted(before.keys()-after.keys()),
              "flipped", sorted(k for k in before.keys() & after.keys() if before[k] != after[k]))
        report("repaired", repaired)
        if nominal:
            print("repaired grid", dict(counts))
            worn, early, first = stages(repaired, tags, axis, mask)
    report("worn", worn)
    report("before tilt", early)
    report("first", first, details=True)
    report("tilt required", [tilted(r, tags) for r in first])
    report("time only", first, simple=True)
    report("block repeats and adjacent", first, block=True)
    for day in sorted({r.day for r in first}-{"091"}):
        report("drop "+day, [r for r in first if r.day != day])


if __name__ == "__main__":
    main(Path(sys.argv[1]))
