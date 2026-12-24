"""Checks prompted by @YevgeniyMovsesov's review of #1606. after_review.py S06 retag.csv"""
import sys

import numpy as np

import deaf_minute as m

OFFSET = {"sw090a": 0, "sw090b": 1449.72, "sw091a": 0, "sw091b": 2011.47, "sw100a": 0, "sw100b": 2751.0}   # clocks of T-1229 and T-1401
D, rng = m.load(sys.argv[1], sys.argv[2]), np.random.default_rng(16)
rows = []
for tag, (z, c) in D.items():
    t = c[c[:, 1] == 0, 0]
    for a, b in m.rests(z):
        k = t[(t >= a) & (t < b)]
        if len(k):
            rows.append((tag, a, b, m.Rest(tag, z, a, b, k)))
print("1. rests of two tags of one date on one clock: start, end, last coda before leaving, min")
twin = []
for i, (s, a, b, r) in enumerate(rows):
    for j, (t, c, d, q) in enumerate(rows[:i]):
        if s[:-1] == t[:-1] and s != t and s in OFFSET:
            x, y = OFFSET[s], OFFSET[t]
            if min(b + x, d + y) > max(a + x, c + y):
                print(f"   {t} {(c + y) / 60:.1f} to {(d + y) / 60:.1f}, {(q.size - q.when.max()) / 60:.1f} | {s} {(a + x) / 60:.1f} to {(b + x) / 60:.1f}, {(r.size - r.when.max()) / 60:.1f}")
                twin.append((j, i))
print("2. rests in which a window is filled by every turn, or by none")
for tag, a, b, r in rows:
    p = m.recent(r, r.turn("by listing", rng, 4000), m.BEFORE).mean()
    if p > .99 or p < .01:
        print(f"   {tag}: {(b - a) / 60:.1f} min, {len(r.when)} codas, one to five minutes before is filled in {p:.0%}, truly {bool(m.recent(r, r.when, m.BEFORE))}")


def tell(name, drop):
    R = [r[3] for i, r in enumerate(rows) if i not in drop]
    out, p = [], []
    for w in ((m.LAST, -1), m.BEFORE):
        real, null = sum(bool(m.recent(r, r.when, w)) for r in R), m.chance(R, "by listing", w, rng, 9999)
        p.append(m.p_low(null, real))
        out.append(f"{real} against {null.mean():.2f}, p {p[-1]:.4f}")
    print(f"   {name}, {len(R)} rests:", " | ".join(out), "->", m.verdict(*p))


print("3. last minute | one to five minutes before")
short = {i for i, r in enumerate(rows) if r[0] == "sw134a"}
tell("as scored", set())
tell("one of each shared rest, first tag dropped", {j for j, _ in twin})
tell("one of each shared rest, second tag dropped", {i for _, i in twin})
tell("without 134a", short)
tell("without 134a, first tag dropped", short | {j for j, _ in twin})
tell("without 134a, second tag dropped", short | {i for _, i in twin})
