"""Tests on made-up tracks. With DATA as a second argument: cell 24 only, two sets, on the data file.

  python test_outside.py SCRATCH_FOLDER [DATA]
"""
import math
import sys

import numpy as np

import outside as fast
import reference as slow

folder = sys.argv[1]
NAMES = [n for n in fast.SUMS if n not in ("edge_hits", "smallest_interval")] + ["pooled", "nearest"]


def write(path, tracks):
    """tracks: (day, first click, intervals, first bin, directions)"""
    with open(path, "w") as fh:
        for j, (day, first, xs, b, d) in enumerate(tracks):
            fh.write(f"{day} {j} {first} {' '.join(map(str, xs))} | {b} "
                     + " ".join("-" if q is None else str(q) for q in d) + "\n")


def made_up(path, seed, per_day=14, minutes=16):
    """Clicking with drift, missed clicks, stray clicks, holes, tied and missing directions."""
    g = np.random.default_rng(seed)
    out = []
    for day in ("2001-01-01", "2001-01-02", "2001-01-03"):
        for j in range(per_day):
            start = g.uniform(0, 0.6) * minutes * 60
            stop = start + g.uniform(0.2, 0.9) * minutes * 60
            pace, t, c = g.uniform(0.55, 1.1), start, [round(start * 1e5)]
            while t < stop:
                pace = min(1.5, max(0.45, pace * math.exp(g.normal(0, 0.012))))
                t += pace * (g.choice([1, 2, 3, 4, 9, 0.4], p=[.93, .03, .015, .01, .01, .005]))
                c.append(round(t * 1e5))
            if j == 0:
                c = c[:1]                       # one click only
            b0, b1 = c[0] // 1_000_000, c[-1] // 1_000_000
            base = int(g.integers(-6, 7)) * 5000   # steps of 0.25 ms: many exact ties and 0.5 ms gaps
            d = [None if g.random() < 0.15 else base for _ in range(b0, b1 + 1)]
            out.append((day, c[0], list(np.diff(c)), b0, d))
    write(path, out)


def same(a, b, what):
    for n in NAMES:
        x, y = float(a[n]), float(b[n])
        assert math.isclose(x, y, rel_tol=1e-7, abs_tol=1e-9), (what, n, x, y)


def compare(path, check, cells, sets):
    F, R = fast.read(path, check), slow.read(path)
    pairs, seen = 0, {}
    for cell, size, rule, L in cells:
        for i in sets:
            m1, a, det = fast.one_set(F, cell, i, size, rule, L)
            m2, b, built = slow.one_set(R, cell, i, size, rule, L)
            assert m1 == m2
            same(a, b, (rule, L, i))
            for e, (s, chosen, reached), new in zip(F, det, built):
                for q, (ss, who, _, _) in enumerate(new):
                    lo = e.off[q]
                    assert np.allclose(s[lo:e.off[q + 1]], ss, rtol=0, atol=1e-8)
                    if rule != "every":
                        assert [(-1 if w is None else w) for w, _ in who] == list(chosen[lo:lo + len(who)])
                        assert [h for _, h in who] == list(reached[lo:lo + len(who)])
            pairs += a["pair_minutes"]
            seen.setdefault((rule, L), []).append(a)
    print("agree:", len(cells), "plantings x", len(sets), "sets,", int(pairs), "pair-minutes")
    return seen


# 1. random made-up tracks, all rules, with and without a delay
kinds = [(900, 5.0, "every", 0.0), (901, 5.0, "A", 0.0), (902, 4.0, "B", 0.0), (903, 4.0, "C", 0.0),
         (904, 5.0, "Cmuted", 0.0), (905, 5.0, "B", 1.0), (906, 5.0, "C", 1.0)]
total = {}
for seed in range(3):
    p = f"{folder}/made_up_{seed}.txt"
    made_up(p, seed)
    for k, v in compare(p, False, kinds, range(4)).items():
        total.setdefault(k, []).extend(v)
for k, rows in total.items():
    print("  ", k, "minutes", int(sum(r["minutes"] for r in rows)),
          "share 1 %.3f share 2 %.3f" % (sum(r["changes_reached"] for r in rows) / sum(r["changes"] for r in rows),
                                         sum(r["kept_reached_by_A"] for r in rows) / sum(r["kept"] for r in rows)))

# 2. small cases with known answers
t = np.array([0.0, 1.0, 2.0])
ok = np.array([True, True, False])
e0 = np.zeros(1, dtype=np.int64)
assert fast.phase(t, ok, 0, 3, 1.0, e0) == 0.0                     # a click at s is "at or before"
assert abs(fast.phase(t, ok, 0, 3, 1.0 - 5e-10, e0)) < 1e-8        # also within the margin
assert np.isnan(fast.phase(t, ok, 0, 3, 2.0, e0)) and np.isnan(fast.phase(t, ok, 0, 3, -0.1, e0))
assert abs(fast.phase(t, ok, 0, 3, 1.25, e0) - math.pi / 2) < 1e-12
assert not fast.clear(t, 0, 3, 1.015, e0) and fast.clear(t, 0, 3, 1.01501, e0)
assert fast.minute(60.0 - 5e-10) == 1 and fast.minute(59.99999) == 0
assert [fast.nearest_whole(v) for v in (2.5, 3.5, 2.49, 2.51, 3.5 + 5e-10)] == [2, 4, 2, 3, 4]
assert fast.first_smallest(np.array([np.nan, 0.7 + 5e-10, 0.7])) == 1
assert fast.first_smallest(np.array([np.nan, np.nan])) == -1

# 3. who pushes. B (track 0) clicks for 10 minutes. The nearest whale 1 stops half-way in many
#    minutes, whale 2 is further off and always clicks.
rng = np.random.default_rng(5)
steady = lambda n: [int(v) for v in 80000 + rng.integers(-900, 900, n)]
near = []
while sum(near) < 200_000_000:
    near += steady(14) + [2_000_000]                               # 11 s of clicks, 20 s of silence
rows = [("d", 100_000_000, steady(750), 100, [0] * 61),
        ("d", 0, near, 0, [12000] * (sum(near) // 1_000_000 + 1)),
        ("d", 0, steady(2600), 0, [40000] * 209)]
p = f"{folder}/who.txt"
write(p, rows)
F = fast.read(p, False)
e = F[0]
for cell in range(910, 916):
    share = {}
    for rule in ("A", "B", "C", "Cmuted"):
        _, r, det = fast.one_set(F, cell, 0, 5.0, rule, 0.0)
        s, chosen, reached = det[0]
        who, got = chosen[:750], reached[:750]
        share[rule] = got.mean()
        if rule == "A":
            assert set(who) == {1} and 0.2 < got.mean() < 0.6      # nobody pushes in the silence
        if rule == "B":
            assert set(who) == {1, 2} and got.all()                # the other whale takes over
        if rule == "C":
            assert set(who) <= {-1, 1, 2} and 2 in set(who)
            assert all(got[who == 2])
        if rule == "Cmuted":
            quiet = fast.draw_muted(F, cell, 0)[0]
            w0 = fast.minute(e.t[0])
            assert all(who[k] == -1 for k in range(750) if quiet[fast.minute(e.t[k]) - w0])
        assert not reached[chosen < 0].any()
    print("   who pushes, cell", cell, {k: round(float(v), 3) for k, v in share.items()})
compare(p, False, [(910, 5.0, r, 0.0) for r in ("A", "B", "C", "Cmuted")], range(3))

# 4. a push of zero gives back the recorded tracks
_, _, det = fast.one_set(F, 910, 0, 0.0, "B", 0.0)
assert np.allclose(det[0][0], e.t, rtol=0, atol=1e-9)

# 5. the data file, cell 24 only
if len(sys.argv) > 2:
    compare(sys.argv[2], True, [(24, 5.0, "A", 0.0)], range(2))
print("all tests passed")
