#!/usr/bin/env python3
"""Counts of the second test, from surface.csv, surface_looks.csv and the tables of the first test. Needs no packages.

    python3 -I surface_score.py DIRECTORY            the result
    python3 -I surface_score.py DIRECTORY --count    how many callers can be scored, not which way they went
"""
import csv, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import score as one

Z, CLICKS, REACH = 5.5, 20, 20.0      # score of a moving line, loud clicks in the next minute, s that they span
TAGS, WORSE = 5.8, 1.3                # on the tags fast calls are made 5.8 times as often on the way down; faint dives are found 1.3 times as often after slower calls (surface_planted.txt)
KINDS = ((True, "fast start"), (False, "slower start"))


def way(r, z=Z, v=0.0):
    """1 the caller goes down, -1 it comes up, 0 no movement seen."""
    d, u = one.num(r["down_z"]), one.num(r["up_z"]); k = 1 if d >= z and d >= u else -1 if u >= z else 0
    return k if not k or abs(one.num(r["down_v" if k > 0 else "up_v"])) >= v else 0


def ratio(a, n, c, m):
    """95% limits of (a of n) over (c of m), by the score test (Koopman 1984)."""
    if not a + c: return 0.0, math.inf
    def z(f):                                                # the two shares under a true ratio f
        A, B, C = (n + m) * f, -(f * (n + c) + a + m), a + c; q = (-B - math.sqrt(max(B * B - 4 * A * C, 0))) / (2 * A); p = min(f * q, 1 - 1e-12)
        s = p * (1 - p) / n + f * f * q * (1 - q) / m; return (a / n - f * c / m) / math.sqrt(s) if s > 0 else 0.0
    def cross(want, lo, hi):
        for _ in range(200):
            f = math.sqrt(lo * hi); lo, hi = (f, hi) if z(f) > want else (lo, f)
        return f
    return (cross(1.959964, 1e-6, 1e6) if a else 0.0), (cross(-1.959964, 1e-6, 1e6) if c else math.inf)


def share(R, **k): return sum(way(r, **k) > 0 for r in R), sum(way(r, **k) < 0 for r in R), len(R)


def line(name, F, S, **k):
    (a, au, n), (c, cu, m) = share(F, **k), share(S, **k)
    if not n or not m: return f"  {name:44s} fast {a} of {n}, slower {c} of {m}"
    lo, hi = ratio(a, n, c, m); r = (a / n) / (c / m) if c else math.inf
    return f"  {name:44s} fast {a:3d} of {n:3d} ({a / n:4.0%}), slower {c:3d} of {m:3d} ({c / m:4.0%}), ratio {r:.1f} ({lo:.1f} to {hi:.1f}), p {one.fisher(a, n - a, c, m - c):.2f}; coming up {au} and {cu}"


def encounters(d):
    """Encounters that the first test did not touch, the new calls of those that it did, and the numbers of calls before and after."""
    read = lambda f: list(csv.DictReader(open(os.path.join(d, f))))
    old = [r for f in ("calls.csv", "calls_weak.csv") for r in read(f) if r["beat"] and one.whale(r) and int(r["near"]) >= 1]; new = read("surface.csv")
    R = [r for r in new if one.num(r["next_n"]) >= CLICKS and one.num(r["next_to_s"]) >= REACH]; mark = {id(r) for r in old}; E = one.encounters(old + R)
    mixed = [[r for r in e if id(r) not in mark] for e in E if any(id(r) in mark for r in e)]; return [e for e in E if not any(id(r) in mark for r in e)], [e for e in mixed if e], new, R


def votes(E):
    """The first call of each kind in every encounter."""
    return {k: [c[0] for e in E for c in [[r for r in e if (float(r["opening_ms"]) < one.FAST) == k]] if c] for k, _ in KINDS}


def sample(E):
    """The votes for the blind look: all that move, up or down, and as many of the same kind that do not, by lot."""
    g = random.Random(1); out = []
    for V in votes(E).values(): go = [r for r in V if way(r)]; stay = [r for r in V if not way(r)]; out += go + g.sample(stay, min(len(go), len(stay)))
    return out


def planned(V, looks):
    """The planned count by kind: going down, callers judged clear (an estimate, scaled up from the pictures), coming up, what the look gave, and its numbers."""
    out = {}
    for k, _ in KINDS:
        see = lambda r: looks.get((r["file"], r["at_s"])); go = [r for r in V[k] if way(r)]; stay = [r for r in V[k] if not way(r)]; q = [see(r) == "call" for r in stay if see(r)]; good = [r for r in go if see(r) == "call"]
        rest = round(sum(q) / len(q) * len(stay)) if q else 0; out[k] = sum(way(r) > 0 for r in good), len(good) + rest, sum(way(r) < 0 for r in good), f"moving {len(go)}, clear {len(good)}; not moving {len(stay)}, looked at {len(q)}, clear {sum(q)}, so about {rest} of all", (len(good), sum(q), len(q), len(stay))
    return out


def lot(T, draws=100000):
    """95% limits of the ratio, and of both numbers of clear callers, when those numbers are not taken as known. The share of clear calls among
    callers that do not move is drawn from the few pictures looked at, then both rates from the counts, each from a beta distribution (Jeffreys)."""
    g = random.Random(1); X = []
    for _ in range(draws):
        q = []
        for k, _ in KINDS: a, (good, clear, seen, stay) = T[k][0], T[k][4]; n = good + clear + (stay - seen) * g.betavariate(clear + .5, seen - clear + .5); q += [n, g.betavariate(a + .5, n - a + .5)]
        X.append((q[1] / q[3], q[0], q[2]))
    return [(v[draws // 40], v[-draws // 40]) for v in (sorted(x) for x in zip(*X))]


def looked(d): return {(r["file"], r["at_s"]): r["call"] for r in csv.DictReader(open(os.path.join(d, "surface_looks.csv")))}


def main(d, count=False):
    fresh, mixed, new, R = encounters(d); V = votes(fresh)
    print(f"{len(new)} calls pass the checks, {len(R)} with enough clicks after them. {len(fresh)} encounters that the first test did not touch: {len(V[True])} with a fast start, {len(V[False])} with a slower one. {len(mixed)} more that it did.")
    if count: return
    T = planned(V, looked(d)); print("\nThe blind look, at every vote that moves and at as many that do not:")
    for k, name in KINDS: print(f"  {name:12s} {T[k][3]}")
    (a, n, au), (c, m, cu) = T[True][:3], T[False][:3]; lo, hi = ratio(a, n, c, m); wide, N, M = lot(T); p = one.fisher(a, n - a, c, m - c)
    verdict = "CARRIES OVER" if p <= .05 and a >= 2 / 3 * (a + au) else "DOES NOT CARRY OVER" if p > .05 and hi * WORSE < TAGS else "UNDECIDED"
    print("\nSECOND TEST. First call of each kind in an encounter, clear calls only. Is the caller seen going down in the next minute?")
    print(f"  The totals are estimates, scaled up from the look above: {n} could be {N[0]:.0f} to {N[1]:.0f}, and {m} could be {M[0]:.0f} to {M[1]:.0f}.")
    print(f"  fast start   {a} of about {n} ({a / n:.1%}), coming up {au}\n  slower start {c} of about {m} ({c / m:.1%}), coming up {cu}\n  ratio {a / n / (c / m) if c else math.inf:.2f}, 95% limits {wide[0]:.2f} to {wide[1]:.1f} with the uncertain totals in them")
    print(f"  the planned formula takes the totals as known: 95% limits {lo:.2f} to {hi:.2f}, one-sided p {p:.2f}")
    print(f"  its upper limit times {WORSE} for the reader: {hi * WORSE:.1f}, with the uncertain totals {wide[1] * WORSE:.0f}. On the tags {TAGS}. {verdict}")
    F, S = V[True], V[False]; alone = lambda r: one.num(r["alone"]) <= 2; kind = lambda r: float(r["opening_ms"]) < one.FAST
    print("\nOther counts, no vote:"); print(line("all first calls, clear or not", F, S)); print(line("first calls that stand alone", [r for r in F if alone(r)], [r for r in S if alone(r)]))
    for z in (5.0, 6.0, 7.0): print(line(f"score of {z:g} or more", F, S, z=z))
    print(line("moving 0.5 ms/s or more", F, S, v=.5))
    A = [r for e in fresh for r in e]; B = [r for e in mixed for r in e]
    for name, Q in (("every call, new encounters", A), ("the same, calls that stand alone", [r for r in A if alone(r)]), ("every call, encounters of the first test", B)): print(line(name, [r for r in Q if kind(r)], [r for r in Q if not kind(r)]))
    print(line("fast calls of five clicks only", [r for r in F if r["clicks"] == "5"], S))
    g = random.Random(1); W = [[(kind(r), way(r) > 0) for r in e] for e in fresh]; X = []
    for _ in range(4000):
        q = [w for e in g.choices(W, k=len(W)) for w in e]; f, s = [w for k, w in q if k], [w for k, w in q if not k]
        if f and s and sum(s): X.append(sum(f) / len(f) / (sum(s) / len(s)))
    X.sort(); print(f"  ratio over every call of the new encounters, encounters resampled: {X[len(X) // 40]:.1f} to {X[-len(X) // 40]:.1f}" if X else "")
    for s in sorted({one.site(r["recorder"]) for r in F + S}): print(line("only " + s, [r for r in F if one.site(r["recorder"]) == s], [r for r in S if one.site(r["recorder"]) == s]))
    print(f"\nFalse lines: with the clicks in shuffled order {sum(one.num(r['shuffled_down_z']) >= Z for r in R)} of {len(R)} calls are read as going down and {sum(one.num(r['shuffled_up_z']) >= Z for r in R)} as coming up.")


if __name__ == "__main__":
    main(sys.argv[1], "--count" in sys.argv)
