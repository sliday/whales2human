"""Replay #34, propagate duration changes and forecast at marked starts."""
import math
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rubato_bound as parent  # noqa: E402


def audit(recs, calls):
    rows, why = parent.opportunities(recs)
    if len(rows) != 546 or round(parent.fit(rows)[2], 3) != -0.124:
        raise ValueError("T-34 selection or coefficient differs")
    targets = {r["lines"][0] for r in rows}
    print("T-34", len(rows), "targets", len({r["rec"] for r in rows}), "REC", dict(why))
    print("P/H/F uses of targets", [sum(r["lines"][j] in targets for r in rows)
                                   for j in (1, 2, 3)])
    print("Distinct reused targets", len(targets & {i for r in rows for i in r["lines"][1:]}))
    for mode in ("target-only", "consistent"):
        first = None
        for k in parent.KS:
            values = {i: math.log(c["dur"]) for i, c in calls.items() if c["dur"] > 0}
            # H starts before T. A second pass is needed to read the later F.
            for r in rows:
                t, p, h, f = r["lines"]
                cue = r["h"] if mode == "target-only" else values[h]
                values[t] = (1 - k) * r["y"] + k * cue
            sample = []
            for r in rows:
                t, p, h, f = r["lines"]
                q = dict(r, y=values[t])
                if mode == "consistent":
                    q.update(p=values[p], h=values[h], f=values[f])
                sample.append(q)
            s = parent.decide(sample, reps=2000)
            if s["passed"] and first is None:
                first = k
            print(mode, f'{k:.2f} D {s["b"][2]:+.6f} [{s["ci"][0]:+.6f},{s["ci"][1]:+.6f}]',
                  "omissions+", s["pos"], "wins", s["better"], "pass", s["passed"])
            if k == .25:
                if mode == "target-only" and not s["passed"]:
                    raise ValueError("Original injection failed")
                for day, d in s["lodo"].items():
                    n, base, cue = s["oos"][day]
                    print(day, n, f"omitted D {d:+.6f} MSE {base:.6f} {cue:.6f}")
                if mode == "consistent":
                    late, early = [], []
                    for q in sample:
                        t, p, h, f = q["lines"]
                        if calls[h]["t0"] + math.exp(q["h"]) > calls[t]["t0"]:
                            late.append(t)
                        if calls[t]["t0"] + math.exp(q["y"]) >= calls[f]["t0"]:
                            early.append(t)
                    print("H overrun / F overlap at .25, target lines", late, early)
                    restored = [dict(q, f=r["f"]) for q, r in zip(sample, rows)]
                    alt = parent.decide(restored, reps=2000)
                    print("post hoc recorded F only", f'D {alt["b"][2]:+.6f}',
                          f'[{alt["ci"][0]:+.6f},{alt["ci"][1]:+.6f}]',
                          "omissions+", alt["pos"], "wins", alt["better"], "pass", alt["passed"])
        print(mode, "first pass", first)


def issue(history, role, start, lead):
    """Given a marked start and its role, no target gaps or future rows."""
    prev = [c for c in history if c["role"] == role and start - 60 <= c["t0"] < start]
    if not prev:
        return "no P"
    p = prev[-1]
    if p["n"] < 3 or p["dur"] <= 0 or p["t0"] + p["dur"] >= start:
        return "invalid P"
    eligible = [c for c in history if c["role"] != role and c["n"] == p["n"]
                and c["dur"] > 0 and p["t0"] < c["t0"] < start
                and start - 10 <= c["t0"] + c["dur"] <= start - lead]
    if not eligible:
        return "no H"
    h = max(eligible, key=lambda c: c["t0"] + c["dur"])
    activity = sum(start - 10 <= c["t0"] < start for c in history)
    x = (1., math.log(p["dur"]), start - p["t0"], start - h["t0"], p["n"], activity)
    return p["line"], h["line"], h["role"], x, math.log(h["dur"])


def forecast(recs, tags, lead, details):
    why, groups, cases = Counter(), defaultdict(list), []
    for rec, series in sorted(recs.items()):
        if rec[:6] != min(tags[rec[:5]]):
            why["other tag"] += len(series)
            continue
        for j, t in enumerate(series):
            args = (t["role"], t["t0"], lead)
            decision = issue(series[:j], *args)
            assert decision == issue(series, *args)
            if isinstance(decision, str):
                why[decision] += 1
                continue
            p, h, a, x, z = decision
            category = "longer" if z > x[1] else "other"
            if t["dur"] <= 0:
                why["missing " + category] += 1
                continue
            why["scored " + category] += 1
            row = dict(day=t["date"], lines=(t["line"], p, h), x=x, z=z, y=math.log(t["dur"]))
            groups[rec, t["role"], a, x[4]].append(row)
            cases.append(row)
    for g in groups.values():
        for r, nxt in zip(g, g[1:] + g[:1]):
            r["rot"] = nxt["z"]
    print("lead", lead, dict(why), "changed by rotation", sum(r["rot"] != r["z"] for r in cases))
    days = sorted({r["day"] for r in cases})
    gains, placebo, sizes = [], [], []
    for day in days:
        train = [r for r in cases if r["day"] != day]
        test = [r for r in cases if r["day"] == day]
        sizes.append(len(test))
        errors = []
        for key in (None, "z", "rot"):
            def features(r):
                return r["x"] + ((r[key],) if key else ())
            b = parent.ols([features(r) for r in train], [r["y"] for r in train])
            if b is None:
                print("singular fold", day)
                return
            errors.append([(r["y"] - sum(v * w for v, w in zip(features(r), b))) ** 2 for r in test])
        base, real, rot = map(mean, errors)
        gains.append(base - real)
        placebo.append(base - rot)
        worse = [(r["lines"], v - u) for r, u, v in zip(test, *errors[:2]) if v > u]
        print(day, len(test), "MSE base H rotated", f"{base:.6f} {real:.6f} {rot:.6f}",
              "worse", len(worse), "largest miss", max(worse, key=lambda pair: pair[1], default=None))
        if details:
            for r, u, v, w in zip(test, *errors):
                print("T P H", *r["lines"], "squared errors", u, v, w)
    rng = random.Random(20261220)
    sims = sorted(mean(rng.choice(gains) for _ in days) for _ in range(10000))
    j = sizes.index(max(sizes))
    print("n", len(cases), "wins", sum(g > 0 for g in gains), "/", len(days),
          f"gain {mean(gains):+.6f} [{sims[250]:+.6f},{sims[9750]:+.6f}]",
          f"rotated {mean(placebo):+.6f} without {days[j]} {mean(gains[:j]+gains[j+1:]):+.6f}")


if __name__ == "__main__":
    recs = parent.load(Path(sys.argv[1]))
    calls = {c["line"]: c for series in recs.values() for c in series}
    tags = defaultdict(set)
    for rec in recs:
        tags[rec[:5]].add(rec[:6])
    for tag in sorted(set().union(*tags.values())):
        starts = [c["t0"] for c in calls.values() if c["rec"].startswith(tag)]
        print(parent.DATES[tag[:5]], tag, len(starts), min(starts), max(starts))
    audit(recs, calls)
    for lead in (.3, 0., 1.):
        forecast(recs, tags, lead, "--details" in sys.argv)
