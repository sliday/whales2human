"""Checks chosen after the score.   python3 -I after.py DATA CORRECTED-heading-windows.csv

Corrected 24 December 2026: in the first version the rows with another course length in parts 3 and 7 still chose their moments with the
two-hour course, because rank.py had bound SIDE as a default value on import. @DenisSergeevitch found it. Part 8 was added then."""
import importlib.util
import pathlib
import sys

import numpy as np


def load(name):
    spec = importlib.util.spec_from_file_location(name, pathlib.Path(__file__).with_name(name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


rank, lander = load("rank"), load("lander")


def days(day, z, least):
    day, z = np.array(day), np.array(z)
    return np.array([z[day == x].mean() for x in sorted(set(day)) if (day == x).sum() >= least]), [x for x in sorted(set(day)) if (day == x).sum() >= least]


print("1. THE LANDER COUNTED THE WAY WE COUNT THE TAGS: groups at 0.4 m/s or faster, no weights by speed, each day once, days of 3 pair-minutes")
r = [x for x in lander.rows(lander.load(sys.argv[2])) if x[1] >= .16]
rng = np.random.default_rng(0)
for label, keep in (("all sites", r), ("the main site alone", [x for x in r if x[0].startswith("ble")])):
    for least in (3, 10):
        m, names = days([x[0] for x in keep], [x[2] for x in keep], least)
        b = m[rng.integers(len(m), size=(4000, len(m)))].mean(1)
        print(f"  {label:20s} days of {least:2d} or more: {m.mean():+.3f} ({np.percentile(b, 2.5):+.3f} to {np.percentile(b, 97.5):+.3f}), {len(m)} days, {(m < 0).sum()} below 0; "
              f"all pair-minutes alike {np.mean([x[2] for x in keep]):+.3f}")

sea, _ = rank.read(sys.argv[1])
rows, grp, day = rank.collect(sea)
z, v, d = rank.angles(sea, rows)
table = rank.tally(z, grp, day)
print("2. THE TAGS WITH OTHER WEIGHTS")
g, n, k = np.array([x[3].real for x in table]), np.array([x[1] for x in table]), np.array([x[2] for x in table])
for label, w in (("root of the days, as planned", n ** .5), ("each day alike", n), ("each group alike", n * 0 + 1), ("each moment alike", k)):
    w = w / w.sum()
    s = (w * g).sum()
    pick = rng.integers(len(g), size=(4000, len(g)))
    b = (g[pick] * w[pick]).sum(1) / w[pick].sum(1)
    se = np.sqrt((w ** 2 * (g - s) ** 2).sum() * len(g) / (len(g) - 1))
    print(f"  {label:30s} {s:+.3f} ({np.percentile(b, 2.5):+.3f} to {np.percentile(b, 97.5):+.3f}), by Student's t with 6 degrees {s - 2.447 * se:+.3f} to {s + 2.447 * se:+.3f}")
all_days = np.array([e.real for x in table for e in x[4]])
b = all_days[rng.integers(len(all_days), size=(4000, len(all_days)))].mean(1)
print(f"  days drawn instead of groups   {all_days.mean():+.3f} ({np.percentile(b, 2.5):+.3f} to {np.percentile(b, 97.5):+.3f}), {(all_days < 0).sum()} of {len(all_days)} days below 0")

print("3. OTHER CONSTANTS")
old = {x: getattr(rank, x) for x in ("SIDE", "GAP", "SLOW", "FIX", "LEAST")}
for label, c in (("as planned", {}), ("course over 1 hour, gaps of 1 hour", dict(SIDE=1800., GAP=3600.)), ("course over 30 min, fixes within 10, gaps of 40 min", dict(SIDE=900., GAP=2400., FIX=600.)),
                 ("course over 4 hours", dict(SIDE=7200.)), ("course over 8 hours", dict(SIDE=14400.)), ("any speed", dict(SLOW=0.)), ("0.6 m/s or faster", dict(SLOW=.6)),
                 ("1 m/s or faster", dict(SLOW=1.)), ("gaps of 1 hour", dict(GAP=3600.)), ("days of one moment or more", dict(LEAST=1)), ("days of 6 or more", dict(LEAST=6))):
    for x, y in {**old, **c}.items():
        setattr(rank, x, y)
    ro, gr, da = [], [], []
    for name, whales in sea.items():
        ro += [(name, *x) for x in rank.moments(whales, fix=rank.FIX)]
    gr, da = rank.groups([x[1:] for x in ro]), [int(x[3] // 86400) for x in ro]
    t = rank.tally(rank.angles(sea, ro, rank.SIDE, rank.SIDE)[0], gr, da) if c.get("SIDE", 3600.) else None
    q = rank.verdict(t, np.random.default_rng(0))
    print(f"  {label:52s} {q[0]:+.3f} ({q[1]:+.3f} to {q[2]:+.3f})  p {q[3]:.3f}  {q[5]:22s} {len(t)} groups, {sum(x[1] for x in t)} days, {sum(x[2] for x in t)} moments")
for x, y in old.items():
    setattr(rank, x, y)

print("4. HOW OFTEN MADE-UP WHALES SCORE AS HIGH AS THE REAL ONES (300 trials)")
real = rank.verdict(table, np.random.default_rng(0))[0]
for label, a in (("rank as at the lander", .38), ("as in its first season", .56), ("half of it", .65), ("weak, true -0.15", .74)):
    s = np.array([rank.trial(sea, rows, grp, day, 5000 + i, along=a * rank.A, across=rank.A)[0] for i in range(300)])
    print(f"  {label:26s} mean {s.mean():+.3f}, at {real:+.3f} or above in {(s >= real).mean():.1%}")

print("5. THE PAIR OF 2013, THE ONLY LARGE GROUP BELOW -0.2")
e = np.array([x.real for x in max(table, key=lambda x: x[1])[4]])
c = np.array(max(table, key=lambda x: x[1])[4])
sign = rng.choice([-1, 1], (20000, len(e)))
print(f"  {len(e)} days, mean {e.mean():+.3f}, {(e < 0).sum()} below 0, as low with random signs of the days in {np.mean((sign * e).mean(1) <= e.mean()):.4f}; "
      f"first half {e[:8].mean():+.3f}, second half {e[8:].mean():+.3f}; size of the mean arrow {abs(c.mean()):.3f}, lying {np.degrees(np.angle(c.mean())) / 2:+.0f} degrees from the course")

print("6. DO THE TWO PLACES DIFFER? The lander as in part 1 less the tags as planned, days and groups drawn anew")
w = n ** .5
pick = rng.integers(len(g), size=(4000, len(g)))
tags = (g[pick] * w[pick]).sum(1) / w[pick].sum(1)
for label, keep in (("all sites", r), ("the main site alone", [x for x in r if x[0].startswith("ble")])):
    m, _ = days([x[0] for x in keep], [x[2] for x in keep], 3)
    b = m[rng.integers(len(m), size=(4000, len(m)))].mean(1) - tags
    print(f"  {label:20s} {m.mean() - (g * w).sum() / w.sum():+.3f} ({np.percentile(b, 2.5):+.3f} to {np.percentile(b, 97.5):+.3f})")

print("7. THE SAME MOMENTS WITH THE COURSE TAKEN OVER A SHORTER OR LONGER TIME, mean of moments")
rank.SIDE, rank.GAP = 1800., 3600.                                          # moments that allow a course over one hour, gaps of an hour or less
ro = [(name, *x) for name, whales in sea.items() for x in rank.moments(whales)]
rank.GAP = 7200.
z = {h: rank.angles(sea, ro, h, h)[0].real for h in (900., 1800., 3600., 7200.)}
ok = np.all([np.isfinite(x) for x in z.values()], 0)
print(f"  {ok.sum()} moments, {len({x[1:3] for x, y in zip(ro, ok) if y})} pairs: " + ", ".join(f"{2 * h / 3600:g} h {x[ok].mean():+.3f}" for h, x in z.items()))
rank.SIDE, rank.GAP = old["SIDE"], old["GAP"]

print("8. A CLOSER LOOK AT THE COURSE OVER ONE HOUR, gaps of 1 hour (added after the review of #2593)")
rank.SIDE, rank.GAP = 1800., 3600.
r1, g1, d1 = rank.collect(sea)
t1 = rank.tally(rank.angles(sea, r1)[0], g1, d1)
q = rank.verdict(t1, np.random.default_rng(0))
print(f"  score {q[0]:+.3f} ({q[1]:+.3f} to {q[2]:+.3f}), p {q[3]:.4f}, without the largest group {q[4]:+.3f}")
a1, n1 = np.array([x[3].real for x in t1]), np.array([x[1] for x in t1])
w1 = n1 ** .5 / (n1 ** .5).sum()
s1 = (w1 * a1).sum()
se = np.sqrt((w1 ** 2 * (a1 - s1) ** 2).sum() * len(a1) / (len(a1) - 1))
print(f"  by Student's t with {len(a1) - 1} degrees {s1 - 2.571 * se:+.3f} to {s1 + 2.571 * se:+.3f}")
for x in t1:
    rest = [y for y in t1 if y is not x]
    e = rank.verdict(rest, np.random.default_rng(0))
    print(f"    {str(x[0]):32s} {x[3].real:+.3f}  {x[1]} days, {x[2]} moments; without this group {e[0]:+.3f} ({e[1]:+.3f} to {e[2]:+.3f}), p {e[3]:.3f}")
p = [rank.verdict(t1, np.random.default_rng(i), 40000)[3] for i in range(5)]
print(f"  p with 40,000 turned sets, five times: {min(p):.4f} to {max(p):.4f}")
both = rank.angles(sea, r1)[0], rank.angles(sea, r1, 3600., 3600.)[0]
ok = np.isfinite(both[0]) & np.isfinite(both[1])
a, b = [rank.tally(np.where(ok, x, np.nan), g1, d1) for x in both]
x, y, k = np.array([v[3].real for v in a]), np.array([v[3].real for v in b]), np.array([v[1] for v in a]) ** .5
pick = rng.integers(len(k), size=(4000, len(k)))
dif = ((x - y)[pick] * k[pick]).sum(1) / k[pick].sum(1)
print(f"  the same {sum(v[2] for v in a)} moments: one hour {(x * k).sum() / k.sum():+.3f}, two hours {(y * k).sum() / k.sum():+.3f}, difference {((x - y) * k).sum() / k.sum():+.3f} "
      f"({np.percentile(dif, 2.5):+.3f} to {np.percentile(dif, 97.5):+.3f})")
rank.GAP = 7200.
r2, g2, d2 = rank.collect(sea)
t2 = rank.tally(rank.angles(sea, r2)[0], g2, d2)
q2 = rank.verdict(t2, np.random.default_rng(0))
print(f"  one hour, but gaps of 2 hours as planned: {q2[0]:+.3f} ({q2[1]:+.3f} to {q2[2]:+.3f}), p {q2[3]:.3f}, without the largest group {q2[4]:+.3f}, {q2[5]}, "
      f"{len(t2)} groups, {sum(x[1] for x in t2)} days, {sum(x[2] for x in t2)} moments")
rank.GAP = 3600.
print("  made-up whales judged by the same one-hour course, 300 trials")
for label, c in (("no rank, places last 6 h", dict(along=rank.A, across=rank.A, stick=False)), ("no rank, places last 2 days", dict(along=rank.A, across=rank.A, stick=False, keep=48.)),
                 ("each group a shape at a random angle", dict(along=.33 * rank.A, across=rank.A, keep=48., fixed=True)), ("rank as at the lander, -0.45", dict(along=.38 * rank.A, across=rank.A)),
                 ("as in its first season, -0.28", dict(along=.56 * rank.A, across=rank.A)), ("weak, -0.15", dict(along=.74 * rank.A, across=rank.A)),
                 ("no places kept, equal speeds", dict(along=0, across=0, free=(15, .03)))):
    s = [rank.trial(sea, r1, g1, d1, 7000 + i, **c) for i in range(300)]
    m = np.array([x[0] for x in s])
    print(f"    {label:38s} mean {m.mean():+.3f} sd {m.std():.3f}, at {q[0]:+.3f} or below in {(m <= q[0]).mean():.1%}, side by side {np.mean([x[5] == 'SIDE BY SIDE' for x in s]):.0%}", flush=True)
rank.SIDE, rank.GAP = old["SIDE"], old["GAP"]
