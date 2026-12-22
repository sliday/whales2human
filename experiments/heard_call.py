"""Can a tag wearer's movement reveal the moment another whale's coda arrived?

Plan: heard-call-plan.md. Needs NumPy, SciPy and the external S06 and S19A files.
  heard_call.py D --calibrate   planted responses at moments without a call
  heard_call.py D               score the real calls
  heard_call.py D --followup    checks chosen after seeing that score
  heard_call.py D --review      checks from a later adversarial review
"""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
# Suspected tag release in file seconds, from dive.py.
RELEASE = {"061b": 26830, "078a": 35600, "085a": 34260, "090b": 32485, "106a": 30655,
           "106b": 32175, "114b": 23390, "119a": 33470, "119b": 31620}
# The magnetic field direction is unstable in these files, so heading is unreliable.
COMPASS = ("106b", "114b", "119b", "134a")
DEVELOPMENT = ("14_106", "14_114", "14_119", "15_061", "15_078", "15_085", "15_090")
QUIET, PRE, POST, EARLIER = 3, 5, 8, 8            # seconds
SPAN, REACH, MOST, LEAST = PRE + POST, 600, 8, 2
C = 10 * (PRE + EARLIER)              # index of time zero inside a 211-sample window
BINS = ("0-2 s", "2-4 s", "4-6 s", "6-8 s")
NAMES = [f"vigour {b}" for b in BINS] + [f"rotation {b}" for b in BINS] + \
        ["vertical speed", "pitch", "axis swing", "roll"]
NAMES += [f"unusual {n}" for n in NAMES]
PLANTED = [("turn", v) for v in (10, 20, 30, 45)] + [("vigour", v) for v in (1.5, 2, 3)] + \
          [("stroke", v) for v in (3, 6, 10)]


def load(root):
    """Marked codas and 10 Hz movement by tag, with every input checksum verified."""
    listed = [line.split() for line in (HERE / "heard-call.sha256").read_text().splitlines()]
    for digest, name in listed:
        if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Check the release of {name}")
    calls = defaultdict(list)
    with (root / listed[0][1]).open(newline="") as stream:
        for row, r in enumerate(csv.DictReader(stream), 2):
            n, start = int(r["nClicks"]), float(r["TsTo"])
            end = start + sum(float(r[f"ICI{k}"]) for k in range(1, min(n, 41)))   # table holds 40 gaps
            voice = {"1.0": "wearer", "0.0": "other"}.get(r["Focal"], "uncredited")
            calls[r["Tag"][2:]].append((start, end, voice, n, row, r["REC"]))
    tags = {}
    for _, name in listed[1:]:
        year, tag = name.split("/sw")[1][:7].split("_")
        d = loadmat(root / name, squeeze_me=True, variable_names=["p", "pitch", "roll", "head", "A", "fs"])
        x = np.column_stack([d[k] for k in ("p", "pitch", "roll", "head", "A")])
        if d["fs"] != 10:
            for c in (1, 2, 3):                          # unwrap angles around missing samples
                ok = np.isfinite(x[:, c])
                x[ok, c] = np.unwrap(x[ok, c])
            t = np.arange(int((len(x) - 1) / d["fs"] * 10) + 1) / 10
            x = np.column_stack([np.interp(t, np.arange(len(x)) / d["fs"], c) for c in x.T])
        if tag in RELEASE:
            x = x[:10 * (RELEASE[tag] - 30)]
        tags[tag] = (f"{year}_{tag[:3]}", sorted(calls[tag]), x)
    return tags


def select(tags, voice="other", quiet=QUIET):
    """Sets of one call (member 0) and its comparison moments, with their raw windows."""
    sets, tally = [], Counter()
    for tag, (date, calls, x) in tags.items():
        start, end = (np.array([c[i] for c in calls]) for i in (0, 1))
        own = np.array([c[0] for c in calls if c[2] == "wearer"])

        def covered(t):
            k = int(10 * t)
            return k >= C and k + 10 * POST < len(x) and np.isfinite(x[k - C:k + 10 * POST + 1]).all()

        def state(t):
            k = int(10 * t)
            speed = (x[k, 0] - x[k - 10 * PRE, 0]) / PRE
            return x[k, 0], int(speed > .3) - int(speed < -.3)

        cues, last = [], -np.inf
        for s, _, v, n, row, _ in calls:
            if v != voice or n < 3:
                continue
            tally["codas"] += 1
            if ((start < s) & (end >= s - quiet)).any():
                tally["not quiet before"] += 1
            elif voice == "other" and ((own >= s) & (own <= s + POST)).any():
                tally["wearer calls after"] += 1
            elif not covered(s):
                tally["no movement record"] += 1
            elif s - PRE <= last:
                tally["overlaps previous"] += 1
            else:
                last = s + POST
                cues.append((s, row))
        # Take turns, so that early calls do not use up every comparison moment.
        used, members, states = [s for s, _ in cues], [[s] for s, _ in cues], [state(s) for s, _ in cues]
        near = [s + sign * j for s, _ in cues for j in range(SPAN, REACH + 1) for sign in (-1, 1)]
        near = [iter(near[i:i + 2 * (REACH + 1 - SPAN)]) for i in range(0, len(near), 2 * (REACH + 1 - SPAN))]
        for _ in range(MOST):
            for own_moments, (depth, way), moments in zip(members, states, near):
                for t in moments:
                    if not covered(t) or np.abs(np.array(used) - t).min() < SPAN - 1e-6 or \
                            ((start <= t + POST) & (end >= t - quiet)).any():
                        continue
                    d, w = state(t)
                    if w == way and abs(d - depth) <= max(5, .25 * depth):
                        own_moments.append(t)
                        used.append(t)
                        break
        for (s, row), (depth, _), members in zip(cues, states, members):
            if len(members) - 1 < LEAST:
                tally["too few comparisons"] += 1
                continue
            tally["kept"] += 1
            w = np.full((MOST + 1, C + 10 * POST + 1, x.shape[1]), np.nan)
            for m, t in enumerate(members):
                w[m] = x[int(10 * t) - C:int(10 * t) + 10 * POST + 1]
            sets.append({"date": date, "tag": tag, "row": row, "s": s, "depth": depth, "n": len(members), "w": w,
                         "moments": members})
    return sets, tally


def turned(a, b, fixed=False):
    """Total rotation, swing of the body axis and roll about it, in degrees, between two postures.
    With `fixed`, about the level axis at heading zero instead, which is no part of the whale."""
    def quaternion(z):
        p, r, h = (z[..., i] / 2 for i in (1, 2, 3))
        cp, sp, cr, sr, ch, sh = np.cos(p), np.sin(p), np.cos(r), np.sin(r), np.cos(h), np.sin(h)
        return ch*cp*cr - sh*sp*sr, ch*cp*sr + sh*sp*cr, -ch*sp*cr + sh*cp*sr, sh*cp*cr + ch*sp*sr

    def angle(c):
        return np.degrees(2 * np.arccos(np.clip(c, 0, 1)))
    a, b = quaternion(a), quaternion(b)
    if fixed:
        a, b = ((q[0], -q[1], -q[2], -q[3]) for q in (a, b))
    w = sum(i * j for i, j in zip(a, b))
    x = a[0]*b[1] - a[1]*b[0] - a[2]*b[3] + a[3]*b[2]
    roll = np.degrees(2 * np.arctan2(x, w))
    return angle(np.abs(w)), angle(np.hypot(w, x)), np.abs((roll + 180) % 360 - 180)


def changes(w, c=C):
    """Twelve changes from the previous five seconds, for windows (..., sample, channel)."""
    def at(k):
        return w[..., c + k, :]
    steps = np.sum(np.diff(w[..., 4:], axis=-2)**2, axis=-1)      # steps[i] ends at sample i+1

    def vigour(a, b):
        return .5 * np.log(np.maximum(steps[..., c + a:c + b].mean(-1), 1e-12))

    def rotation(a, b):
        return np.log(1 + turned(at(a), at(b))[0] * 10 / (b - a))
    out = []
    for f in (vigour, rotation):
        base = np.mean([f(k, k + 10) for k in range(-50, 0, 10)], axis=0)
        out += [f(k, k + 20) - base for k in range(0, 80, 20)]
    _, swing, roll = turned(at(0), at(80))
    out += [(at(80)[..., 0] - at(0)[..., 0]) / 8 - (at(0)[..., 0] - at(-50)[..., 0]) / 5,
            np.degrees(at(80)[..., 1] - at(0)[..., 1]), np.log(1 + swing), np.log(1 + roll)]
    return np.stack(out, -1)


def outranked(f):
    """Share of the other members that each member outranks, on 12 changes and how unusual each is."""
    order, n = np.sort(f, 1), np.isfinite(f).sum(1, keepdims=True)
    low, high = (np.take_along_axis(order, k, 1) for k in ((n - 1) // 2, n // 2))
    # The two middle values of an even set are equally far from the median. Rounding must not split them.
    unusual = np.where((f == low) | (f == high), (high - low) / 2, np.abs(f - (low + high) / 2))
    f = np.concatenate((f, unusual), -1)
    a, b = f[:, :, None], f[:, None]
    wins = np.where(np.isnan(a - b), 0, (a > b) + .5 * (a == b)).sum(2) - .5
    size = np.isfinite(f[..., 0]).sum(1)
    return np.where(np.isfinite(f), wins / (size - 1)[:, None, None], np.nan), size


def draws(u, size, runs, rng):
    """Largest distance from 50% when a random member of every set is named the call."""
    pick = (rng.random((runs, len(u))) * size).astype(int)
    return np.array([np.abs(u[np.arange(len(u)), p].mean(0) - .5).max() for p in pick])


def plant(w, kind, size, rng):
    """Add a response to raw windows (call, sample, channel), starting 0 to 3 s after time zero."""
    w, t = w.copy(), (np.arange(w.shape[1]) - C) / 10
    since = t - rng.uniform(0, 3, len(w))[:, None]
    if kind == "turn":
        w[..., 3] += np.radians(size) * np.clip(since / 3, 0, 1) * rng.choice([-1, 1], len(w))[:, None]
    elif kind == "stroke":
        cycle = np.where((since > 0) & (since < 5), np.sin(2 * np.pi * since / 5), 0) * np.radians(size)
        w[..., 1] += cycle
        w[..., 4] += np.sin(cycle)                              # gravity along the tilting tag, in g
    else:
        gain = np.where((since > 0) & (since <= 3), size, 1)[:, 1:, None]
        steps = np.diff(w[..., 4:], axis=1) * gain
        w[:, 1:, 4:] = w[:, :1, 4:] + np.cumsum(steps, 1)
    return w


def calibrate(sets, runs):
    """Detection of planted responses. Member 0, the real call, is dropped first."""
    windows = np.stack([s["w"][1:] for s in sets])
    base, rows = changes(windows), np.arange(len(sets))
    u, size = outranked(base)
    limit = np.quantile(draws(u, size, 9999, np.random.default_rng(1)), .95)
    alarms = (draws(u, size, 9999, np.random.default_rng(2)) > limit).mean()
    print(f"{len(sets)} sets, 5% limit {limit:.4f}, false alarms {alarms:.3f}")
    print("planted response, detected when half of calls are answered, smallest share detected in 80%")
    for i, (kind, amount) in enumerate(PLANTED):
        power = {}
        for tenth in range(1, 11):
            rng, found = np.random.default_rng([i, tenth]), []
            for _ in range(runs):
                f, call = base.copy(), (rng.random(len(sets)) * size).astype(int)
                answer = np.flatnonzero(rng.random(len(sets)) < tenth / 10)
                f[answer, call[answer]] = changes(plant(windows[answer, call[answer]], kind, amount, rng))
                found.append(np.abs(outranked(f)[0][rows, call].mean(0) - .5).max())
            power[tenth] = np.mean(np.array(found) > limit)
        enough = [f"{10 * t}%" for t in power if power[t] >= .8]
        print(f"  {kind:7}{amount:5}  {power[5]:.3f}  {enough[0] if enough else 'none'}")


def report(name, sets, c=C, runs=9999, values=None):
    u, size = outranked(changes(np.stack([s["w"] for s in sets]), c) if values is None else values)
    score = u[:, 0].mean(0)
    lead = int(np.abs(score - .5).argmax())
    null = draws(u, size, runs, np.random.default_rng(7))
    top = abs(score[lead] - .5)
    p = (1 + (null >= top - 1e-12).sum()) / (runs + 1)
    print(f"{name:30} n={len(sets):4} largest distance {top:.4f} (5% limit {np.quantile(null, .95):.4f}) "
          f"p={p:.4f}  {NAMES[lead]} {score[lead]:.4f}")
    return u[:, 0], lead


FOCUS = (("axis swing", slice(10, 11), "turn", 30), ("roll", slice(11, 12), "turn", 30),
         ("mean rotation", slice(4, 8), "turn", 30), ("mean vigour", slice(0, 4), "vigour", 2))


def whole(u, labels, runs=9999):
    """p value of the leading measure when all calls with one label flip around 50% together."""
    kinds, index = np.unique(labels, return_inverse=True)
    sums = np.zeros((len(kinds), u.shape[1]))
    np.add.at(sums, index, u - .5)
    signs = np.random.default_rng(11).choice([-1, 1], (runs, len(sums)))
    null = np.abs(signs @ sums).max(1)
    return (1 + (null >= np.abs(sums.sum(0)).max() - 1e-9).sum()) / (runs + 1)


def sensitivity_by_date(w, dates, runs=400):
    """False alarms and detection of whole() by date. Member 0, the real call, is dropped first."""
    w, rows, rng = w[:, 1:], np.arange(len(w)), np.random.default_rng(12)
    base = changes(w)
    u, size = outranked(base)

    def pretend():
        return (rng.random(len(w)) * size).astype(int)
    alarms = np.mean([whole(u[rows, pretend()], dates, 999) <= .05 for _ in range(5 * runs)])
    print(f"  test by whole dates: false alarms {alarms:.3f}")
    for kind, amount in (("turn", 30), ("vigour", 2)):
        for share in (.5, 1):
            found = []
            for _ in range(runs):
                f, call, answer = base.copy(), pretend(), np.flatnonzero(rng.random(len(w)) < share)
                f[answer, call[answer]] = changes(plant(w[answer, call[answer]], kind, amount, rng))
                found.append(whole(outranked(f)[0][rows, call], dates, 999) <= .05)
            print(f"    detects {kind} {amount} in {share:.0%} of calls: {np.mean(found):.3f}")


def followup(tags):
    """Checks chosen after the frozen score. None of them has a vote."""
    earlier = C - 10 * EARLIER
    for quiet in (3, 8, 13):
        sets = select(tags, quiet=quiet)[0]
        w, dates = np.stack([s["w"] for s in sets]), np.array([s["date"] for s in sets])
        base, rng = changes(w), np.random.default_rng(9)
        print(f"{quiet} quiet seconds before every call and comparison")
        for voice in ("other", "wearer"):
            heard = [[any(a < t and b >= t - EARLIER and v == voice for a, b, v, *_ in tags[s["tag"]][1])
                      for t in s["moments"]] for s in sets]
            print(f"  coda from {voice} in the 8 s before: calls {np.mean([h[0] for h in heard]):.0%}, "
                  f"comparisons {np.mean(sum((h[1:] for h in heard), [])):.0%}")
        for name, c in (("before", earlier), ("after", C)):
            swing = np.exp(changes(w, c)[..., 10]) - 1
            print(f"  median axis swing {name}: calls {np.median(swing[:, 0]):.1f}, "
                  f"comparisons {np.median([np.nanmedian(v[1:]) for v in swing]):.1f} degrees")
        after = report("  after", sets)[0]
        before, lead = report("  before", sets, earlier)
        across = report("  after minus before", sets, values=base - changes(w, earlier))[0]
        for name, u in (("after", after), ("before", before), ("after minus before", across)):
            print(f"  {name}, keeping whole tags together p={whole(u, np.array([s['tag'] for s in sets])):.4f}, "
                  f"whole dates p={whole(u, dates):.4f}")
        print(f"  {NAMES[5]} alone, after minus before {across[:, 5].mean():.4f}, whole dates p={whole(across[:, 5:6], dates):.4f}")
        away = np.array([np.pad(np.abs(np.array(s["moments"]) - s["s"]), (0, MOST + 1 - s["n"]),
                                constant_values=np.nan) for s in sets])[:, 1:]
        marked = defaultdict(list)                       # first start and last end by tag and recording
        for tag, (_, calls, _) in tags.items():
            for a, b, _, _, _, rec in calls:
                lo, hi = marked[tag, rec] or (a, b)
                marked[tag, rec] = min(lo, a), max(hi, b)
        inside = sum(any(a <= t <= b for (tag, _), (a, b) in marked.items() if tag == s["tag"])
                     for s in sets for t in s["moments"][1:])
        print(f"  {inside} of {np.isfinite(away).sum()} comparisons inside the marked span of any recording, "
              f"seconds from the call, quartiles {np.nanpercentile(away, [25, 50, 75]).round()}")
        bands = {"within 60 s": away <= 60, "further away": away > 60}
        both = np.all([b.any(1) for b in bands.values()], 0)
        print(f"  {np.nansum(away <= 60)} of {np.isfinite(away).sum()} comparisons within 60 s, both kinds for {both.sum()} calls")
        for name, v in (("axis swing before", changes(w, earlier)[..., 10]), ("axis swing after", base[..., 10]),
                        (f"{NAMES[5]}, after minus before", (base - changes(w, earlier))[..., 5])):
            wins = (v[:, :1] > v[:, 1:]) + .5 * (v[:, :1] == v[:, 1:])
            print(f"    {name}: " + ", ".join(f"{band} {np.mean([wins[i, b[i]].mean() for i in np.flatnonzero(both)]):.4f}"
                                             for band, b in bands.items()))
        sensitivity_by_date(w, dates)
        gain = np.sign(np.round(after[:, 10] - before[:, 10], 9))
        print(f"  axis swing ranks higher after the call in {(gain > 0).sum()}, lower in {(gain < 0).sum()}, "
              f"the same in {(gain == 0).sum()}")
        for offset in range(-24, 17, 8):
            moved = np.full_like(w, np.nan)
            for i, s in enumerate(sets):
                x = tags[s["tag"]][2]
                for m, t in enumerate(s["moments"]):
                    k = int(10 * t) + 10 * offset
                    if k >= C and k + 10 * POST < len(x):
                        moved[i, m] = x[k - C:k + 10 * POST + 1]
            u = outranked(changes(moved))[0][:, 0]
            u = u[np.isfinite(u).all(1)]
            print(f"  {offset:+} to {offset + POST:+} s, n={len(u)}  " +
                  "  ".join(f"{name} {u[:, c].mean():.3f}" for name, c, _, _ in FOCUS))
        parts = [np.flatnonzero(dates == d) for d in sorted(set(dates))]
        boot = [np.concatenate([parts[j] for j in rng.integers(len(parts), size=len(parts))]) for _ in range(9999)]
        print("  gain from before to after, date bootstrap 95%, gain with a response planted in half of the calls")
        for name, c, kind, amount in FOCUS:
            gain, planted = (after - before)[:, c].mean(1), []
            low, high = np.quantile([gain[i].mean() for i in boot], (.025, .975))
            for _ in range(200):
                f, answer = base.copy(), np.flatnonzero(rng.random(len(sets)) < .5)
                f[answer, 0] = changes(plant(w[answer, 0], kind, amount, rng))
                planted.append((outranked(f)[0][:, 0] - before)[:, c].mean())
            print(f"    {name:14} {gain.mean():+.3f} [{low:+.3f}, {high:+.3f}]  {kind} {amount}: {np.mean(planted):+.3f}")
        if quiet == QUIET:
            for d in sorted(set(dates)):
                print(f"  {d} n={(dates == d).sum():3} before the call, {NAMES[lead]} "
                      f"{before[dates == d, lead].mean():.3f}, all other dates {before[dates != d, lead].mean():.3f}")
    own = select(tags, "wearer")[0]
    report("Wearer's own codas, after", own)
    report("Wearer's own codas, before", own, earlier)


def wins(v, keep=None):
    """Share of the comparisons that the call outranks on one value, optionally on some comparisons only."""
    a, b = v[:, :1], v[:, 1:]
    w = np.where(np.isnan(b) | (False if keep is None else ~keep), np.nan, (a > b) + .5 * (a == b))
    n = np.isfinite(w).sum(1)
    return np.where(n, np.nansum(w, 1) / np.maximum(n, 1), np.nan)


def twins(tags, sets):
    """Pairs of calls that are one coda, heard by two tags on one date and credited to a non-wearer on both."""
    pairs = 0
    for a in sorted(tags):
        for b in sorted(tags):
            if a < b and a[:3] == b[:3]:
                d = np.array([y[0] - x[0] for x in tags[a][1] for y in tags[b][1]
                              if x[3] == y[3] >= 3 and abs((x[1] - x[0]) - (y[1] - y[0])) < .004])
                near = (np.abs(d[:, None] - d) < .3).sum(1) if len(d) else np.zeros(1)
                if near.max() >= 5:
                    clock = np.median(d[np.abs(d - d[near.argmax()]) < .3])
                    one, two = ([s["s"] for s in sets if s["tag"] == t] for t in (a, b))
                    pairs += sum(abs(j - i - clock) < .4 for i in one for j in two)
    return pairs


def review(tags):
    """What an adversarial review found after publication. None of this has a vote."""
    earlier = C - 10 * EARLIER
    for quiet in (3, 8):
        sets = select(tags, quiet=quiet)[0]
        w, dates = np.stack([s["w"] for s in sets]), np.array([s["date"] for s in sets])

        def rate(a, b):
            return np.log(1 + turned(w[..., C + 10 * a, :], w[..., C + 10 * b, :])[0] / (b - a))

        def line(name, v, keep=None):
            u = wins(v, keep)
            ok = np.isfinite(u)
            print(f"    {name:52} n={ok.sum():3} {u[ok].mean():.4f}, whole dates p={whole(u[ok][:, None], dates[ok]):.4f}")
            return u
        print(f"{quiet} quiet seconds. {len(sets)} calls, {twins(tags, sets)} codas counted for two listeners")
        later = [[any(t < a <= t + POST for a, *_ in tags[s["tag"]][1]) for t in s["moments"]] for s in sets]
        print(f"  a marked coda starts in the next 8 s: calls {np.mean([v[0] for v in later]):.0%}, "
              f"comparisons {np.mean(sum((v[1:] for v in later), [])):.0%}")
        print("  the parts of the published change in rotation at 2-4 s")
        after, others = rate(2, 4), np.mean([rate(a, a + 2) for a in (0, 4, 6)], 0)
        base, old = (np.mean([rate(k + j, k + j + 1) for j in range(-5, 0)], 0) for k in (0, -8))
        line("published: (after - 5 s before) - (same, 8 s earlier)", after - base - (rate(-6, -4) - old))
        line("the same without the term after the call", old - base - rate(-6, -4))
        line("rotation 2-4 s after the call", after)
        line("rotation in the 5 s before the call", base)
        line("rotation 2-4 s, minus the other bins after the call", after - others)
        print("  plain rotation around the call:", ", ".join(f"{a:+} s {wins(rate(a, a + 2)).mean():.3f}" for a in range(-12, 8, 2)))
        a, b = outranked(changes(w))[0][:, 0], outranked(changes(w, earlier))[0][:, 0]
        change = outranked(changes(w) - changes(w, earlier))[0][:, 0]
        for name, k in (("15_078 and 15_090", np.isin(dates, ("15_078", "15_090"))), ("the other dates", ~np.isin(dates, ("15_078", "15_090")))):
            part = [s for s, i in zip(sets, k) if i]
            print(f"  {name}: axis swing after {a[k, 10].mean():.3f}, before {b[k, 10].mean():.3f}")
            report("    after", part)
            report("    before", part, earlier)
        away = np.array([np.pad(np.abs(np.array(s["moments"]) - s["s"]), (0, MOST + 1 - s["n"]), constant_values=np.inf)
                         for s in sets])[:, 1:]
        print("  comparisons within 60 s and further away")
        for name, v in (("axis swing before", changes(w, earlier)[..., 10]), ("axis swing after", changes(w)[..., 10])):
            near, far = line(name + ", within 60 s", v, away <= 60), wins(v, away > 60)
            gap, ok = far - near, np.isfinite(far - near)
            parts, rng = [np.flatnonzero(ok & (dates == d)) for d in sorted(set(dates[ok]))], np.random.default_rng(5)
            boot = [gap[np.concatenate([parts[j] for j in rng.integers(len(parts), size=len(parts))])].mean() for _ in range(9999)]
            print(f"      further away minus within, n={ok.sum()} {gap[ok].mean():+.3f} "
                  f"[{np.quantile(boot, .025):+.3f}, {np.quantile(boot, .975):+.3f}]")
        print(f"  largest change across the call, p by whole dates {whole(change, dates):.4f}. With the clock moved:")
        for offset in range(-20, 21, 2):
            moved = np.full_like(w, np.nan)
            for i, s in enumerate(sets):
                x = tags[s["tag"]][2]
                for m, t in enumerate(s["moments"]):
                    k = int(10 * t) + 10 * offset
                    if k >= C and k + 10 * POST < len(x):
                        moved[i, m] = x[k - C:k + 10 * POST + 1]
            u = outranked(changes(moved) - changes(moved, earlier))[0][:, 0]
            ok = np.isfinite(u).all(1)
            top = np.abs(u[ok].mean(0) - .5).argmax()
            print(f"    {offset:+} s p={whole(u[ok], dates[ok]):.4f} {NAMES[top]} {u[ok, top].mean():.3f}")


def orientation(tags):
    """Is the pitch sign right, and does it matter? Exact p values over all sign patterns of the dates."""
    flip, steady = np.array([1, -1, 1, 1, 1, 1, 1]), []
    for _, _, x in tags.values():
        steep = np.abs(x[:-10, 1]) > np.radians(70)
        steady.append([np.nanmedian(turned(y[:-10], y[10:])[0][steep]) for y in (x, x * flip)])
    steady = np.array(steady)
    print(f"steeper than 70 degrees, median rotation per second {np.median(steady, 0).round(1)} with our pitch sign and "
          f"the other, ours is steadier on {(steady[:, 0] < steady[:, 1]).sum()} of {len(steady)} tags")
    for quiet in (3, 8, 13):
        sets = select(tags, quiet=quiet)[0]
        w, dates = np.stack([s["w"] for s in sets]), np.array([s["date"] for s in sets])
        days, index = np.unique(dates, return_inverse=True)
        signs = 1 - 2 * ((np.arange(2**len(days))[:, None] >> np.arange(len(days))) & 1)
        for name, c in (("before", C - 10 * EARLIER), ("after", C)):
            a, b = w[..., c, :], w[..., c + 80, :]
            plain = np.abs((np.degrees(b[..., 2] - a[..., 2]) + 180) % 360 - 180)
            for reading, f, roll in (("ours", changes(w, c), None), ("other pitch sign", changes(w * flip, c), None),
                                     ("difference of roll angles", changes(w, c), plain),
                                     ("about a fixed compass axis", changes(w, c), turned(a, b, fixed=True)[2])):
                if roll is not None:
                    f[..., 11] = np.log(1 + roll)
                u, sums = outranked(f)[0][:, 0], np.zeros((len(days), 24))
                np.add.at(sums, index, u - .5)
                p = (np.abs(signs @ sums).max(1) >= np.abs(sums.sum(0)).max() - 1e-9).mean()
                print(f"  {quiet} s quiet, {name}, roll {reading}: {u[:, 11].mean():.4f}, all 24 measures by whole dates p={p:.4f}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("--calibrate", action="store_true")
    parser.add_argument("--followup", action="store_true")
    parser.add_argument("--review", action="store_true")
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--orientation", action="store_true")
    args = parser.parse_args()
    tags = load(args.root)
    sets, tally = select(tags)
    print(dict(tally))
    print("sets by tag", dict(Counter(s["tag"] for s in sets)), "comparisons", sum(s["n"] - 1 for s in sets))
    if args.calibrate:
        return calibrate(sets, 400)
    if args.followup:
        return followup(tags)
    if args.review:
        return review(tags)
    if args.orientation:
        return orientation(tags)
    after, lead = report("After the call", sets)
    before, _ = report("Before the call", sets, C - 10 * EARLIER)
    print("measure, after, before")
    for name, a, b in zip(NAMES, after.mean(0), before.mean(0)):
        print(f"  {name:24} {a:.4f} {b:.4f}")
    dates = np.array([s["date"] for s in sets])
    days = sorted(set(dates))
    print(f"{NAMES[lead]} by date")
    for d in days:
        i = dates == d
        print(f"  {d} n={i.sum():3} after {after[i, lead].mean():.4f} before {before[i, lead].mean():.4f}")
    sign = np.sign(after[:, lead].mean() - .5)
    gap = sign * (after[:, lead] - .5) - np.abs(before[:, lead].mean() - .5)
    rng, parts = np.random.default_rng(8), [np.flatnonzero(dates == d) for d in days]
    boot = []
    for _ in range(9999):
        i = np.concatenate([parts[j] for j in rng.integers(len(parts), size=len(parts))])
        boot.append(sign * (after[i, lead].mean() - .5) - abs(before[i, lead].mean() - .5))
    print(f"further from 50% after than before by {gap.mean():+.4f}, date bootstrap 95% "
          f"[{np.quantile(boot, .025):+.4f}, {np.quantile(boot, .975):+.4f}]")
    if args.details:
        for s, a, b in zip(sets, after, before):
            print(f"  {s['tag']} row {s['row']} s={s['s']:.2f} depth={s['depth']:.1f} "
                  f"comparisons={s['n'] - 1} after={a[lead]:.4f} before={b[lead]:.4f}")
    most = Counter(s["tag"] for s in sets).most_common(1)[0][0]
    report(f"Without {most}", [s for s in sets if s["tag"] != most])
    for d in days:
        report(f"Without {d}", [s for s in sets if s["date"] != d])
    report("Development dates", [s for s in sets if s["date"] in DEVELOPMENT])
    report("Later dates", [s for s in sets if s["date"] not in DEVELOPMENT])
    report("Without unreliable compasses", [s for s in sets if s["tag"] not in COMPASS])
    report("Five quiet seconds", select(tags, quiet=5)[0])
    report("Wearer's own codas", select(tags, "wearer")[0])


if __name__ == "__main__":
    main()
