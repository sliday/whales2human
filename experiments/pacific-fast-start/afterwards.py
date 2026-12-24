#!/usr/bin/env python3
"""Checks thought of after the counts, so none of them has a vote. From the tables alone, needs no packages.

    python3 -I afterwards.py DIRECTORY
"""
import csv, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as one

SOUND, STEEP = 1500.0, 1.0            # m/s; ms of echo delay per s, about 0.75 m/s for a whale straight above
FAST = 0.5                            # ms/s: the second bounce of a whale at the surface changes that fast only if it swims 1.9 m/s or more


def away(ms, deep):
    """Nearest whale at the surface, in km, whose second bounce comes as early as this. The microphone hangs 10 m above the seabed."""
    a, b = 0.0, 1e6
    for _ in range(60): c = (a + b) / 2; a, b = (c, b) if math.hypot(c, 3 * deep - 10) - math.hypot(c, deep - 10) > ms * SOUND / 1e3 else (a, c)
    return a / 1e3


def whale(first, second, deep):
    """Depth and distance (m) of a whale by the delays of its first echo and of its second bounce, both in ms."""
    h = deep - 10.0; q = first * SOUND / 1e3; p = second * SOUND / 1e3; best = None
    for i in range(1, int(h)):                                # for every depth the distance that gives the first echo, then the one that also gives the second
        R = (4 * h * i - q * q) / (2 * q)
        if R <= h - i: continue
        x = math.sqrt(R * R - (h - i) ** 2); miss = abs(math.hypot(x, 2 * deep + h - i) - R - p)
        if best is None or miss < best[0]: best = miss, i, x
    return best[1:]


def main(d):
    read = lambda f: list(csv.DictReader(open(os.path.join(d, f)))) if os.path.exists(os.path.join(d, f)) else []; M = [r for r in read("minutes.csv") if one.num(r["z"]) >= 7]; delay = lambda r: float(r["delay_ms"]); v = lambda r: float(r["v"])

    print("1. Does the reader see real dives? Ordinary clicking, the strongest line of a minute, by echo delay:")
    for lo, hi in ((30, 100), (100, 200), (200, 400), (400, 600), (600, 1200)):
        q = [v(r) for r in M if lo <= delay(r) < hi]; print(f"  {lo:4d} to {hi:4d} ms: {len(q):4d} minutes, sinking {sum(x >= one.DEEPER for x in q):3d}, rising {sum(x <= -one.DEEPER for x in q):3d}; steeply ({STEEP:g} ms/s or more) sinking {sum(x >= STEEP for x in q):2d}, rising {sum(x <= -STEEP for x in q):2d}")

    print("\n2. Are they echoes off the surface? None can come later than the way up from the seabed and back takes (5% allowed):")
    deep = {r["recorder"]: max(float(x) for x in r["recorder_m"].split()) for r in read("effort.csv") if r["recorder_m"].split()}; T = {}
    for rec, m in deep.items():
        end = 2e3 * m / SOUND * 1.05; q = [delay(r) > end for r in M if r["recorder"] == rec]
        if end < 1200 and q: T[rec] = sum(q), len(q), (1200 - end) / 1170, m
    late, n = sum(q[0] for q in T.values()), sum(q[1] for q in T.values()); most = sorted(T, key=lambda r: -T[r][0])[:4]
    print(f"  {len(T)} recorders where that limit lies in the range we search: {late} of {n} strong lines come later ({late / n:.0%}), and {sum(q[1] * q[2] for q in T.values()) / n:.0%} of the delays searched do")
    print("  most of them at " + ", ".join(f"{r} ({T[r][0]} of {T[r][1]}, {T[r][3]:.0f} m by its header)" for r in most))

    S = [r for r in read("calls.csv") if one.readable(r) and int(r["near"]) >= one.BOUT]; print("\n3. The first test with echoes from part of the range only (fast, slower going down):")
    for lo, hi in ((30, 1200), (36, 1200), (60, 1200), (36, 300), (60, 300), (300, 1200)):
        F = one.firsts(one.encounters([r for r in S if lo <= float(r["after_delay_ms"]) <= hi])); a, n, c, m = one.table(F); print(f"  {lo:4d} to {hi:4d} ms: {a} of {n}, {c} of {m}. {one.verdict(a, n, c, m)[0]}")

    H, A = deep, {(r["file"], r["at_s"]): r for r in read("angle.csv")}
    if not A: return
    def deep(r):                                              # angle.py: the second bounce would come later, or a whale at the surface would have to swim 1.9 m/s or more
        q = A.get((r["file"], r["at_s"]), {}); return abs(float(r["after_v"])) >= FAST or one.num(q.get("second_bounce_ms", "")) >= 1.15 * float(r["after_delay_ms"])
    late = lambda r: float(r["after_delay_ms"]) > 300; F = one.firsts(one.encounters(S)); print("\n4. Could a late echo have touched the seabed first (angle.py)? Calls that vote and have an echo later than 300 ms:")
    for k, name in ((True, "fast start"), (False, "slower start")): q = [r for r in F[k] if late(r)]; print(f"  {name}: {len(q)}, surely deep {sum(deep(r) for r in q)}, with a sinking echo at 8 to 200 ms {sum(one.num(A[r['file'], r['at_s']]['sinking_z']) >= 5.5 for r in q)}")
    F = one.firsts(one.encounters([r for r in S if not late(r) or deep(r)])); a, n, c, m = one.table(F); print(f"  the first test without the others: {a} of {n}, {c} of {m}. {one.verdict(a, n, c, m)[0]}")
    far = lambda r: away(float(r["after_delay_ms"]), H[r["recorder"]]); q = sorted((far(r), r["recorder"]) for k in F for r in F[k] if not late(r) and r["recorder"] in H)
    F = one.firsts(one.encounters([r for r in S if (not late(r) or deep(r)) and float(r["after_delay_ms"]) >= 60])); a, n, c, m = one.table(F); print(f"  and without echoes earlier than 60 ms: {a} of {n}, {c} of {m}. {one.verdict(a, n, c, m)[0]}")
    print(f"  an echo up to 300 ms can be a second bounce only if a whale at the surface is far away, for these {len(q)} callers at least " + ", ".join(f"{x:.1f} ({r})" for x, r in q[:4]) + " km and more")
    F = one.firsts(one.encounters([r for r in S if deep(r) or not late(r) and r["recorder"] in H and far(r) >= 3])); a, n, c, m = one.table(F); print(f"  only callers that are surely deep or for whom it would be 3 km or more: {a} of {n}, {c} of {m}. {one.verdict(a, n, c, m)[0]}")


    E = {(r["file"], r["at_s"]): r for r in read("earlier.csv")}
    if not E: return
    def shown(F): a, n, c, k = one.table(F); return f"{a} of {n}, {c} of {k}. {one.verdict(a, n, c, k)[0]}"
    F = one.firsts(one.encounters(S)); V = [(r, E[r["file"], r["at_s"]]) for k in F for r in F[k]]; far = [q for q in V if late(q[0])]; print(f"\n5. Is there an earlier echo than the one that was counted (earlier.py)? {len(V)} votes, {len(far)} with an echo later than 300 ms:")
    for name in ("no earlier echo", "earlier echo", "a beat", "amid a beat"): q = [e["file"] for _, e in far if e["reading"] == name]; print(f"  {name}: {len(q)}" + (" (" + ", ".join(q) + ")" if len(q) < 5 else "") + f", of all votes {sum(e['reading'] == name for _, e in V)}")
    for r, e in V:
        if e["reading"] != "earlier echo": continue
        a, b = float(e["earlier_ms"]), float(r["after_delay_ms"]); u, w = float(e["earlier_v"]), float(r["after_v"]); print(f"  {r['file']}, {float(r['at_s']):.1f} s: counted {b:g} ms with {w:+g} ms/s, earlier {a:g} ms with {u:+g} ms/s")
        if a > 60: (z, x), (z1, x1) = whale(a, b, H[r["recorder"]]), whale(a + 60 * u, b + 60 * w, H[r["recorder"]]); print(f"    if the later one is the second bounce: a whale {z:.0f} m deep, {x / 1e3:.1f} km away, and a minute later {z1:.0f} m deep, {x1 / 1e3:.1f} km away")
    eye = {(r["file"], r["at_s"]): r for r in read("looks.csv")}; clear = lambda r: eye[r["file"], r["at_s"]]["call"] == "call"; right = lambda r: dict(r, after_v=E[r["file"], r["at_s"]]["earlier_v"]) if E[r["file"], r["at_s"]]["reading"] == "earlier echo" else r
    G = {k: [right(r) for r in F[k]] for k in F}; print("  the first test as planned:                                    " + shown(F)); print("  with the earlier echo in place of the counted one:            " + shown(G)); print("  the same, only clear calls:                                   " + shown({k: [r for r in G[k] if clear(r)] for k in G}))
    still = [right(r) for r in S if "beat" not in E[r["file"], r["at_s"]]["reading"]]; print("  the same, without the calls on or amid a beat:                " + shown(one.firsts(one.encounters(still))))
    print("  of these only callers surely deep or with an echo up to 300 ms: " + shown(one.firsts(one.encounters([r for r in still if not late(r) or deep(r)]))))

    print("\n6. What are the lines that come too late for an echo (see 2)? Do they sit on a beat?")
    for rec in most[:2]:
        q = [delay(r) for r in M if r["recorder"] == rec and delay(r) > 2e3 * H[rec] / SOUND * 1.05]; on = lambda P: sum(abs(x - P * round(x / P)) <= 3 for x in q); P = max((25 + .1 * i for i in range(1751)), key=lambda P: on(P) - len(q) * 6 / P)
        print(f"  {rec}: {on(P)} of {len(q)} lie within 3 ms of a multiple of {P:.1f} ms, by chance it would be about {len(q) * 6 / P:.0f}")


if __name__ == "__main__":
    main(sys.argv[1])
