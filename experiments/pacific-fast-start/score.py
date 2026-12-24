#!/usr/bin/env python3
"""Does a fast start go with sinking? Counts from calls.csv, minutes.csv and effort.csv.

    python3 -I score.py DIRECTORY            the whole result
    python3 -I score.py DIRECTORY --count    only how many encounters can be scored
"""
import csv, math, os, random, sys, time

FAST, DEEPER = 500.0, 0.3             # ms for the first five clicks; ms of echo delay per s
Z, CLICKS, REACH, BOUT = 6.0, 20, 20.0, 1
BEAT = .15                            # share of clicks that come back after one fixed time: a machine
CLEAN, KNOCK = .60, 12.0              # share of the sound inside the call that lies in its clicks; dB of low sound over click sound
HIGH, FALL = 4.0, 7.0                 # dB over the noise above 3 kHz, and how much less than at 1.3 to 2.8 kHz that may be
SONG = 4.0                            # tones a minute around the call: a humpback sings
APART = 6 * 3600.0                    # s between encounters
BAR_FAST, BAR_SLOW, P = 2 / 3, 1 / 3, .05
MISSED = 1.4                          # level callers are read this much more often than sinking ones (planted.py)
JOIN = {"tinian": "marianas", "saipan": "marianas", "pagan": "marianas", "laddsm": "ladd", "phr": "phr"}


def site(rec):
    s = rec.split("_")[0]; return JOIN.get(s, s)


def num(x): return float(x) if x != "" else 0.0


def whale(r, high=True, song=True):
    """Not a machine, not a blur, not a knock, heard above 3 kHz, and not amid a humpback's song (beat.py)."""
    return (num(r["beat"]) < BEAT and num(r["clean"]) >= CLEAN and num(r["low_db"]) < KNOCK and (not song or num(r["song"]) < SONG)
            and (not high or num(r["high_db"]) >= HIGH and num(r["mid_db"]) - num(r["high_db"]) <= FALL))


def readable(r, side="after", z=Z, whales=True):
    return (num(r[side + "_z"]) >= z and num(r[side + "_null_z"]) < Z and num(r[side + "_n"]) >= CLICKS
            and max(abs(num(r[side + "_from_s"])), abs(num(r[side + "_to_s"]))) >= REACH and (whale(r) or not whales))


def encounters(R):
    """Scored calls of one site less than six hours apart."""
    E = []
    for s in sorted({site(r["recorder"]) for r in R}):
        last = None
        for r in sorted((r for r in R if site(r["recorder"]) == s), key=lambda r: float(r["utc"])):
            if last is None or float(r["utc"]) - last >= APART: E.append([])
            E[-1].append(r); last = float(r["utc"])
    return E


def firsts(E, fast=FAST):
    """The first scored call of each kind in every encounter."""
    out = {True: [], False: []}
    for e in E:
        for kind in out:
            c = [r for r in e if (float(r["opening_ms"]) < fast) == kind]
            if c: out[kind].append(c[0])
    return out


def fisher(a, b, c, d):
    """One-sided: first row has more successes. a of a+b, c of c+d."""
    n, k, m = a + b + c + d, a + c, a + b
    return sum(math.comb(k, x) * math.comb(n - k, m - x) for x in range(a, min(k, m) + 1)) / math.comb(n, m) if n else 1.0


def exact(k, n, level=.95):
    """Clopper-Pearson interval."""
    if not n: return 0.0, 1.0
    a = (1 - level) / 2
    def tail(p, lo): return sum(math.comb(n, x) * p ** x * (1 - p) ** (n - x) for x in (range(k, n + 1) if lo else range(0, k + 1)))
    def solve(lo):
        u, v = 0.0, 1.0
        for _ in range(60):
            m = (u + v) / 2
            if (tail(m, lo) < a) == lo: u = m
            else: v = m
        return (u + v) / 2
    return (0.0 if k == 0 else solve(True)), (1.0 if k == n else solve(False))


def share(k, n):
    lo, hi = exact(k, n); return f"{k} of {n} ({100 * k / n:.0f}%, {100 * lo:.0f} to {100 * hi:.0f})" if n else "0 of 0"


def table(F, cut=DEEPER):
    down = {k: sum(float(r["after_v"]) >= cut for r in F[k]) for k in F}
    return down[True], len(F[True]), down[False], len(F[False])


def verdict(a, n, c, m):
    p = fisher(a, n - a, c, m - c)
    if n and m and a / n >= BAR_FAST and c / m <= BAR_SLOW and p <= P: return "CARRIES OVER", p
    k = math.ceil(MISSED * a - 1e-9)
    if n and exact(k, k + n - a)[1] < BAR_FAST: return "DOES NOT CARRY OVER", p
    return "UNDECIDED", p


def boot(E, stat, seed=1, reps=4000):
    g = random.Random(seed); S = sorted(q for q in (stat([E[g.randrange(len(E))] for _ in E]) for _ in range(reps)) if q is not None)
    return S[int(.025 * len(S))], S[int(.975 * len(S))]


def main(d, count):
    load = lambda f: list(csv.DictReader(open(os.path.join(d, f))))
    C, W, M = load("calls.csv"), load("effort.csv"), load("minutes.csv")
    S = [r for r in C if readable(r) and int(r["near"]) >= BOUT]; E = encounters(S); F = firsts(E)
    print(f"Searched {sum(float(w['hours']) for w in W):.0f} hours of {len(W)} deployments: {sum(int(w['calls']) for w in W)} calls, {len(S)} with a readable minute after them, "
          f"{len(E)} encounters. Encounters with a fast start {len(F[True])}, with a slower one {len(F[False])}.")
    if count: return
    a, n, c, m = table(F); v, p = verdict(a, n, c, m); every = v
    print(f"\nPRIMARY. First call of each kind per encounter, caller sinking in the next minute:\n  fast start   {share(a, n)}\n  slower start {share(c, m)}\n  one-sided p {p:.3g}. {v}")

    def way(r): x = float(r["after_v"]); return 0 if x >= DEEPER else 2 if x <= -DEEPER else 1
    print("\nWhere callers go (sinking, level, rising), first calls:")
    for k, lab in ((True, "fast start"), (False, "slower start")):
        q = [sum(way(r) == i for r in F[k]) for i in range(3)]; print(f"  {lab:13s}", *q, f" level {share(q[1], sum(q))}")
    O = [r for r in M if num(r["z"]) >= 7]
    for lab, x in (("", O), (", April to November, when no humpback sings", [r for r in O if 4 <= time.gmtime(float(r["utc"])).tm_mon <= 11])):
        q = [sum((0 if float(r["v"]) >= DEEPER else 2 if float(r["v"]) <= -DEEPER else 1) == i for r in x) for i in range(3)]
        print(f"  ordinary clicking, strongest line of a minute{lab}:", *q, f" sinking {100 * q[0] / max(1, len(x)):.0f}%")

    print("\nAll scored calls, each encounter one vote:")
    def mean(E, kind, f):
        x = [sum(f(r) for r in q) / len(q) for q in ([r for r in e if (float(r["opening_ms"]) < FAST) == kind] for e in E) if q]; return sum(x) / len(x) if x else None
    down = lambda r: float(r["after_v"]) >= DEEPER
    for k, lab in ((True, "fast"), (False, "slower")):
        lo, hi = boot(E, lambda e: mean(e, k, down)); print(f"  {lab:7s} sinking {100 * mean(E, k, down):.0f}% ({100 * lo:.0f} to {100 * hi:.0f}), calls {sum((float(r['opening_ms']) < FAST) == k for r in S)}")
    diff = lambda e: None if mean(e, True, down) is None or mean(e, False, down) is None else mean(e, True, down) - mean(e, False, down)
    lo, hi = boot(E, diff); print(f"  difference {100 * diff(E):+.0f} points ({100 * lo:+.0f} to {100 * hi:+.0f})")

    both = [e for e in E if len({float(r["opening_ms"]) < FAST for r in e}) == 2]; pair = [tuple(down(next(r for r in e if (float(r["opening_ms"]) < FAST) == k)) for k in (True, False)) for e in both]
    print(f"\nEncounters with both kinds, first calls: {len(pair)}. Only the fast caller sinks {pair.count((True, False))}, only the slower {pair.count((False, True))}, both {pair.count((True, True))}, neither {pair.count((False, False))}")

    print("\nAt the same echo delay (deeper or steeper callers have longer delays), all scored calls:")
    for lo, hi in ((30, 100), (100, 200), (200, 400), (400, 1200)):
        x = [r for r in S if lo <= float(r["after_delay_ms"]) < hi]; t = {k: [r for r in x if (float(r["opening_ms"]) < FAST) == k] for k in (True, False)}
        print(f"  {lo:4d} to {hi:4d} ms: fast {sum(map(down, t[True]))} of {len(t[True])}, slower {sum(map(down, t[False]))} of {len(t[False])}, encounters {len(encounters(x))}")

    print("\nThe rival, movement before the call. First calls that are readable on both sides:")
    B = [r for k in F for r in F[k] if readable(r, "before")]
    was = lambda r: float(r["before_v"]) >= DEEPER
    for k, lab in ((True, "fast"), (False, "slower")):
        for b, w in ((True, "sinking before"), (False, "not sinking before")):
            x = [r for r in B if (float(r["opening_ms"]) < FAST) == k and was(r) == b]; print(f"  {lab:7s} {w:19s} sinking after {sum(map(down, x))} of {len(x)}")
    if B: print(f"  right forecasts of {len(B)}: opening {sum((float(r['opening_ms']) < FAST) == down(r) for r in B)}, earlier movement {sum(was(r) == down(r) for r in B)}, always 'not sinking' {sum(not down(r) for r in B)}")

    print("\nOther choices, first calls (sinking of fast, of slower, one-sided p):")
    def line(lab, S, fast=FAST, cut=DEEPER):
        a, n, c, m = table(firsts(encounters(S), fast), cut); print(f"  {lab:34s} {a} of {n}, {c} of {m}, p {fisher(a, n - a, c, m - c):.3g}")
    for cut in (.2, .5): line(f"sinking from {cut} ms/s", S, cut=cut)
    for f in (400., 600.): line(f"fast below {f:.0f} ms", S, fast=f)
    may = {k: sum(num(r["after_high"]) >= DEEPER for r in F[k]) for k in F}; print(f"  {'sinking if any line within 2 of z':34s} {may[True]} of {n}, {may[False]} of {m}, p {fisher(may[True], n - may[True], may[False], m - may[False]):.3g}")
    line("stronger lines, z from 8", [r for r in S if readable(r, z=8)])
    line("single calls too", [r for r in C if readable(r)])
    line("fast calls of five clicks only", [r for r in S if float(r["opening_ms"]) >= FAST or int(r["clicks"]) == 5])
    loose = [r for r in C if readable(r, whales=False) and int(r["near"]) >= BOUT]
    line("without the check above 3 kHz", [r for r in loose if whale(r, high=False)])
    line("calls amid song too", [r for r in loose if whale(r, song=False)])
    line("amid song if low sound under -2 dB", [r for r in loose if whale(r, song=False) and (whale(r) or num(r["low_db"]) < -2)])
    line("without the checks of beat.py", loose)
    line("echo later than 60 ms", [r for r in S if float(r["after_delay_ms"]) >= 60])
    for s in sorted({site(r["recorder"]) for r in S}): line("only " + s, [r for r in S if site(r["recorder"]) == s])
    if os.path.exists(os.path.join(d, "looks.csv")):
        L = {(r["file"], r["at_s"]): r for r in load("looks.csv")}; eye = lambda r: L[r["file"], r["at_s"]]; V = list({(r["file"], r["at_s"]): r for k in F for r in F[k]}.values()); names = ("down", "level", "up")
        print("\nThe blind look at every call that votes (looks.csv), program against eye:")
        for i, lab in enumerate(names): x = [eye(r)["way"] for r in V if way(r) == i]; print(f"  program {lab:5s} " + ", ".join(f"eye {w} {x.count(w)}" for w in names + ("cannot tell",)))
        for k, lab in ((True, "fast"), (False, "slower")): x = [eye(r)["call"] for r in F[k]]; print(f"  {lab:6s} starts: clear call {x.count('call')}, not clear {x.count('not clear')}")
        def split(f, sink): return [n for k in (True, False) for x in [[r for r in F[k] if f(eye(r))]] for n in (sum(sink(r) for r in x), len(x))]
        for lab, f, sink in (("clear calls only", lambda q: q["call"] == "call", down), ("the eye's reading", lambda q: q["way"] in names, lambda r: eye(r)["way"] == "down"), ("both", lambda q: q["call"] == "call" and q["way"] in names, lambda r: eye(r)["way"] == "down")):
            a, n, c, m = split(f, sink); v, p = verdict(a, n, c, m); print(f"  {lab:18s} {a} of {n}, {c} of {m}, p {p:.3g}. {v}")
            if lab == "clear calls only": clear = v
        print(f"  VERDICT, which must be the same for all calls that vote and for the clear ones alone: {every if every == clear else 'UNDECIDED'}")
    enough = [r for r in C if num(r["after_n"]) >= CLICKS and num(r["after_to_s"]) >= REACH and int(r["near"]) >= BOUT and whale(r)]
    n0, n1 = (sum(num(r[k]) >= Z for r in enough) for k in ("after_null_z", "after_z"))
    print(f"\nFalse lines: looking before the clicks, where no echo can be, gives {n0} lines against {n1} real ones.")


if __name__ == "__main__":
    main(sys.argv[1], "--count" in sys.argv)
