"""Would our test of calls before a departure (T-128) find it in meerkats? Implements plan.md.

    python3 -I experiments/meerkat-control/score.py --test            synthetic groups only
    python3 -I experiments/meerkat-control/score.py --counts  DIR     real data, counts without any outcome
    python3 -I experiments/meerkat-control/score.py           DIR     the planned score

DIR holds the unpacked files of doi:10.17632/f6y7pcvz9p.1. Standard library only. Nothing from the
download is run: the .RData files are parsed as data by the small reader below.
"""
import array
import collections
import concurrent.futures
import csv
import gzip
import hashlib
import math
import random
import statistics
import struct
import sys

STEP = 10                 # seconds between moments, as in T-128
STAY, NEAR = 5.0, 2.0     # metres: moved in the last 60 s to be "on the patch"; in the last 10 s to be "not leaving yet"
FAR = (15.0, 30.0)        # metres within 120 s that count as leaving: ordinary, and as rare as a whale's dive
MINREF = 20
SHA = {
    "all_calls_sync_resolved_2023-09-10_cc_sn_filt_with_oor_anon.csv": "bf49f8e249c49e9cf8b1e51d007dccc7e8557f25da0a09bda67ba2e6d6c22502",
    "HM2017_COORDINATES_all_sessions_anon.RData": "c04fb43edc7f123ba10511ebddf81e24eae43d4fd4f637be99fe9e2f25bea6cc",
    "HM2017_DATAPRESENCE_all_sessions_anon.RData": "f836af194365158d4834e8988f783a18ea21a8e28f2e9dbdf6fb6fa0d77f9b01",
    "HM2019_COORDINATES_all_sessions_anon.RData": "e68b17c5ff4ae7075cc96993ca1c3c870d73380a26b4bbc7b439da62cba7be62",
    "HM2019_DATAPRESENCE_all_sessions_anon.RData": "807754245f63ddbc4b1d7381abb44649cb2913401e5163415c85ed953772e4e2",
    "L2019_COORDINATES_all_sessions_anon.RData": "28bdfb056af6a5e0eec0e11f9180548caf97843d96d00e3b5acb14dd04334b9c",
    "L2019_DATAPRESENCE_all_sessions_anon.RData": "060baaf17eb290a012af330a99c84f814f33e5e43ec4444fa3942e5b60cb1d37",
}


# ---------------------------------------------------------------- reading
class RData:
    """Reads vectors, lists and attributes of an XDR .RData file. Anything else raises an error."""

    def __init__(self, path):
        self.b, self.p, self.refs = gzip.open(path, "rb").read(), 7, []
        if self.b[:5] not in (b"RDX2\n", b"RDX3\n") or self.b[5:7] != b"X\n":
            raise ValueError("not an XDR RData file")
        version = self.i()
        self.i(), self.i()
        if version == 3:
            n = self.i()
            self.p += n

    def i(self):
        v = struct.unpack_from(">i", self.b, self.p)[0]
        self.p += 4
        return v

    def vec(self, code, size):
        n = self.i()
        a = array.array(code)
        a.frombytes(self.b[self.p:self.p + n * size])
        self.p += n * size
        if sys.byteorder == "little":
            a.byteswap()
        return a

    def pairs(self, f):
        out = []
        while f & 255 != 254:
            if f & 255 != 2:
                raise ValueError("unexpected list type")
            if f & 512:
                self.item()
            tag = self.item() if f & 1024 else None
            out.append((tag, self.item()))
            f = self.i()
        return dict(out)

    def item(self):
        f = self.i()
        t = f & 255
        if t in (254, 253, 242, 241, 251, 252, 250):
            return None
        if t == 1:
            self.refs.append(self.item())
            return self.refs[-1]
        if t == 255:
            return self.refs[(f >> 8 or self.i()) - 1]
        if t == 9:
            n = self.i()
            if n == -1:
                return None
            self.p += n
            return self.b[self.p - n:self.p].decode("latin1")
        if t == 2:
            return self.pairs(f)
        if t in (10, 13):
            v = self.vec("i", 4)
        elif t == 14:
            v = self.vec("d", 8)
        elif t in (16, 19):
            v = [self.item() for _ in range(self.i())]
        else:
            raise ValueError(f"unexpected type {t}")
        return {"v": v, "a": self.pairs(self.i()) if f & 512 else {}}


def med(v):
    v = [x for x in v if x == x]
    return statistics.median(v) if len(v) >= 3 else math.nan


def load(folder):
    """One dict per date: positions and coverage every 10 s, and calls (seconds, animal, set of types)."""
    for name, want in SHA.items():
        got = hashlib.sha256(open(f"{folder}/{name}", "rb").read()).hexdigest()
        if got != want:
            sys.exit(f"{name}: SHA-256 differs")
    calls, seen = collections.defaultdict(list), set()
    with open(f"{folder}/all_calls_sync_resolved_2023-09-10_cc_sn_filt_with_oor_anon.csv", encoding="latin1", newline="") as f:
        for r in csv.DictReader(f):
            key = (r["ind"], r["t0GPS_UTC"], r["tendGPS_UTC"])
            if r["isCall"] != "1" or r["focalType"] != "F" or key in seen:
                continue
            seen.add(key)
            calls[r["date"]].append(r)
    days = []
    for g in ("HM2017", "HM2019", "L2019"):
        c = RData(f"{folder}/{g}_COORDINATES_all_sessions_anon.RData").item()
        q = RData(f"{folder}/{g}_DATAPRESENCE_all_sessions_anon.RData").item()
        X, Y = c[g + "_allX"]["v"], c[g + "_allY"]["v"]
        n = c[g + "_allX"]["a"]["dim"]["v"][0]
        clock = {t: k for k, t in enumerate(c[g + "_timeLine"]["v"])}
        audio, gps = q[g + "_audioOn"]["v"], q[g + "_gpsOn"]["v"]
        info = c[g + "_indInfo"]
        codes = info["v"][info["a"]["names"]["v"].index("code")]["v"]
        first = [int(x) - 1 for x in c[g + "_dayIdx"]["v"]]
        for k, date in enumerate(c[g + "_dates"]["v"]):
            if date not in calls:
                continue
            a, b = first[k], first[k + 1]
            grid = range(a, b, STEP)

            def at(M, i, s):
                return M[s * n + i] if a <= s < b and gps[s * n + i] == 1 else math.nan
            P = [[(med([at(X, i, s) for s in range(t - 2, t + 3)]), med([at(Y, i, s) for s in range(t - 2, t + 3)]))
                  for t in grid] for i in range(n)]
            A = [[audio[t * n + i] == 1 for t in grid] for i in range(n)]
            C = [(clock[r["t0GPS_UTC"][:19]] - a + float("0" + (r["t0GPS_UTC"][19:] or ".0")), codes.index(r["ind"]),
                  frozenset(r["stn_call_type"].split())) for r in calls[date]]
            days.append({"group": g, "date": date, "P": P, "A": A, "C": sorted(C, key=lambda x: x[:2])})
    return days


# ---------------------------------------------------------------- T-128 carried over
def prepare(day):
    """Everything about the moments that does not depend on which calls are counted."""
    P, A = day["P"], day["A"]
    n, m = len(P), len(P[0])

    def d(i, s, t):
        return math.hypot(P[i][s][0] - P[i][t][0], P[i][s][1] - P[i][t][1]) if s >= 0 and t < m else math.nan
    d60 = [[d(i, k - 6, k) for k in range(m)] for i in range(n)]
    on = [sum(A[i][k] for i in range(n)) for k in range(m)]
    day["cover"] = [on[k] >= 4 for k in range(m)]       # the listener and at least three others
    out = []
    stay = 0
    for i in range(n):
        k = 0
        while k < m:
            if not d60[i][k] <= STAY:
                k += 1
                continue
            j = k
            while j < m and d60[i][j] <= STAY:
                j += 1
            if j - k >= 7:
                stay += 1
                for t in range(k, j):
                    if t < 24 or t + 12 >= m or not all(day["cover"][t - s] for s in (0, 6, 12, 18, 24)):
                        continue
                    if not (A[i][t] and A[i][t - 12]) or not d(i, t - 1, t) <= NEAR:
                        continue
                    ahead = [d(i, t, t + s) for s in range(1, 13)]
                    if any(x != x for x in ahead):
                        continue
                    age = (t - k) * STEP / 60
                    oth = [d60[o][t] for o in range(n) if o != i and d60[o][t] == d60[o][t]]
                    out.append((i, t, stay, 0 if age < 2 else 1 if age < 5 else 2 if age < 10 else 3,
                                d(i, t - 1, t) > 1.0, tuple(max(ahead) >= D for D in FAR),
                                bool(oth) and sum(x > STAY for x in oth) * 3 <= len(oth)))
            k = j
    day["M"], day["n"], day["m"] = out, n, m
    return day


def masks(calls, m, shift=0):
    """For every moment, who called in the last 120 s and who in the 120 s before that (bit masks)."""
    new, old = [0] * m, [0] * m
    for s, who, *_ in calls:
        s = s + shift * STEP
        lo = max(0, math.ceil(s / STEP))
        for k in range(lo, min(m, int((s + 120) // STEP) + 1)):
            new[k] |= 1 << who
        for k in range(max(0, int((s + 120) // STEP) + 1), min(m, int((s + 240) // STEP) + 1)):
            old[k] |= 1 << who
    return new, old


def study(days, pick, need=2, donors=None, quiet=False, placebo=False):
    """Cues and their expected share of departures. pick(day) gives the calls that count as voices."""
    cues, abstain = [], 0
    for di, day in enumerate(days):
        own_new, own_old = masks(pick(day), day["m"])
        cover = None
        if donors:
            src = days[donors[di]]
            shift = day["cover"].index(True) - src["cover"].index(True)
            new, old = masks(pick(src), day["m"], shift)
            cover = [0 <= k - shift < src["m"] and src["cover"][k - shift] for k in range(day["m"])]
        else:
            new, old = own_new, own_old
        refs, first = collections.defaultdict(list), {}
        for i, t, stay, age, moved, y, still in day["M"]:
            if (cover and not all(cover[t - s] for s in (0, 12, 24))) or (quiet and not still):
                continue
            me = 1 << i
            v, w = (new[t] & ~me).bit_count(), (old[t] & ~me).bit_count()
            s = (i, age, bool(own_new[t] & me), moved)
            if v <= 1:
                refs[s].append(y)
            if ((v <= 1 and w >= need) if placebo else v >= need) and stay not in first:
                first[stay] = (t, s, y)
        for t, s, y in first.values():
            r = refs[s]
            if len(r) < MINREF:
                abstain += 1
                continue
            cues.append((di, t // 30, y, tuple(sum(z[q] for z in r) / len(r) for q in range(len(FAR)))))
    return cues, abstain


def tail(obs, probs):
    """Exact chance of at least obs departures when cue j departs with probability probs[j]."""
    dist = [1.0]
    for p in probs:
        dist = [(dist[k] if k < len(dist) else 0) * (1 - p) + (dist[k - 1] * p if k else 0) for k in range(len(dist) + 1)]
    return min(1.0, sum(dist[obs:]))


def ratio(cues, q):
    o, e = sum(c[2][q] for c in cues), sum(c[3][q] for c in cues)
    return o, e, (o / e if e else math.nan)


def says(cues, plac, q):
    """The verdict of T-128: support, shared timing or neither."""
    p = tail(sum(c[2][q] for c in cues), [c[3][q] for c in cues])
    pp = tail(sum(c[2][q] for c in plac), [c[3][q] for c in plac])
    by = collections.defaultdict(list)
    for c in cues:
        by[c[0]].append(c[2][q] - c[3][q])
    big = [sum(v) > 0 for v in by.values() if len(v) >= 3]
    if p < .05 and pp < .05:
        return "shared", p, pp
    if p < .05 and pp >= .2 and (not big or sum(big) / len(big) >= .6):
        return "support", p, pp
    return "no", p, pp


def small(cues, plac, n, q, rng, runs):
    """Share of studies with n cues, each from its own chorus (date and 5 minutes), that say support."""
    def groups(cs):
        g = collections.defaultdict(list)
        for c in cs:
            g[c[:2]].append(c)
        return list(g.values())
    a, b = groups(cues), groups(plac)
    if not a or not b:
        return math.nan, math.nan
    res = [says([rng.choice(rng.choice(a)) for _ in range(n)], [rng.choice(rng.choice(b)) for _ in range(n)], q)
           for _ in range(runs)]
    return sum(r[0] == "support" for r in res) / runs, sum(r[1] < .05 for r in res) / runs


def boot(cues, ndays, q, rng, runs=2000):
    by = collections.defaultdict(lambda: [0, 0.0])
    for c in cues:
        by[c[0]][0] += c[2][q]
        by[c[0]][1] += c[3][q]
    vals = []
    for _ in range(runs):
        o = e = 0
        for _ in range(ndays):
            x = by[rng.randrange(ndays)]
            o, e = o + x[0], e + x[1]
        if e:
            vals.append(o / e)
    vals.sort()
    return vals[int(.025 * len(vals))], vals[int(.975 * len(vals))]


def derange(days, rng):
    """Another date of the same group for every date."""
    groups = collections.defaultdict(list)
    for k, d in enumerate(days):
        groups[d["group"]].append(k)
    out = {}
    for ks in groups.values():
        s = ks[:]
        while any(a == b for a, b in zip(ks, s)):
            rng.shuffle(s)
        out.update(zip(ks, s))
    return out


def move(day):
    return [c for c in day["C"] if "mo" in c[2]]


def anykind(rng, kind=None):
    """As many calls as there are move calls that day, drawn from all calls (the kind is not known) or from one kind."""
    pickd = {}

    def pick(day):
        if id(day) not in pickd:
            pool = [c for c in day["C"] if kind is None or kind in c[2]]
            pickd[id(day)] = rng.sample(pool, min(len(move(day)), len(pool)))
        return pickd[id(day)]
    return pick


# ---------------------------------------------------------------- the planned score
def matters(cues, sets, ndays, q, rng, runs=2000):
    """Ratio after move calls over ratio after any call, with dates redrawn together for both."""
    t = [[0, 0.0, 0, 0.0] for _ in range(ndays)]
    for c in cues:
        t[c[0]][0] += c[2][q]
        t[c[0]][1] += c[3][q]
    for a in sets:
        for c in a:
            t[c[0]][2] += c[2][q]
            t[c[0]][3] += c[3][q]

    def f(rows):
        a, b, c, d = (sum(r[k] for r in rows) for k in range(4))
        return (a / b) / (c / d) if b and c and d else math.nan
    vals = sorted(v for v in (f([t[rng.randrange(ndays)] for _ in range(ndays)]) for _ in range(runs)) if v == v)
    return f(t), vals[int(.025 * len(vals))], vals[int(.975 * len(vals))]


def valid(days, rng, need=2, q=0, runs=200, quiet=False):
    cues, _ = study(days, move, need, quiet=quiet)
    o, e, r = ratio(cues, q)
    strangers = []
    for _ in range(runs):
        strangers.append(ratio(study(days, move, need, derange(days, rng), quiet=quiet)[0], q)[2])
    p = (1 + sum(s >= r for s in strangers)) / (1 + runs)
    return cues, o, e, r, boot(cues, len(days), q, rng), statistics.median(strangers), p


def report(days):
    rng = random.Random(128)
    print("1. Is the reaction there? All cues, planned departure 15 m, then 30 m")
    ok = None
    for need in (2, 3):
        for q, D in enumerate(FAR):
            cues, o, e, r, ci, s, p = valid(days, rng, need, q)
            print(f"   >= {need} callers, {D:.0f} m: {len(cues)} cues, {o} left, {e:.1f} expected, ratio {r:.2f} "
                  f"({ci[0]:.2f} to {ci[1]:.2f}), strangers {s:.2f}, p {p:.3f}")
            if need == 2 and q == 0:
                ok = r > 1 and ci[0] > 1 and p <= .05
    print(f"   control valid: {ok}")
    print("2. The same with the other animals still (at most a third moved more than 5 m in the last 60 s)")
    for q, D in enumerate(FAR):
        cues, o, e, r, ci, s, p = valid(days, rng, 2, q, quiet=True)
        print(f"   {D:.0f} m: {len(cues)} cues, {o} left, {e:.1f} expected, ratio {r:.2f} ({ci[0]:.2f} to {ci[1]:.2f}), "
              f"strangers {s:.2f}, p {p:.3f}")
    print("3. T-128 on all cues")
    cues, ab = study(days, move)
    plac, pab = study(days, move, placebo=True)
    for q, D in enumerate(FAR):
        v = says(cues, plac, q)
        print(f"   {D:.0f} m: says {v[0]}, p {v[1]:.4f}; placebo {len(plac)} cues, {ratio(plac, q)[0]} left, "
              f"{ratio(plac, q)[1]:.1f} expected, p {v[2]:.4f}; abstained {ab} and {pab}")
    print("4. Studies as small as the whale one. Share with p < .05 (in brackets: that say support by all rules of T-128)")
    kinds = {"move calls": [(cues, plac)], "strangers": [], "any call": []}
    for _ in range(100):
        dn = derange(days, rng)
        kinds["strangers"].append((study(days, move, 2, dn)[0], study(days, move, 2, dn, placebo=True)[0]))
        pick = anykind(rng)
        kinds["any call"].append((study(days, pick)[0], study(days, pick, placebo=True)[0]))
    main = {}
    for q in (1, 0):
        for name, sets in kinds.items():
            line = []
            for n in (21, 50, 100, 200, 400, 800):
                runs = 1000 if n == 21 else 200
                got = [small(a, b, n, q, rng, max(1, runs // len(sets))) for a, b in sets]
                got = [x for x in got if x[0] == x[0]]
                share = [statistics.mean(x[k] for x in got) for k in (0, 1)]
                main[name, q, n] = share[1]
                line.append(f"{n}: {100 * share[1]:.1f}% ({100 * share[0]:.1f}%)")
            print(f"   {FAR[q]:.0f} m, {name:10s} " + "  ".join(line))
        r = [ratio(a, q)[2] for a, _ in kinds["any call"]]
        print(f"   {FAR[q]:.0f} m, any call: median ratio {statistics.median(r):.2f}, "
              f"{statistics.mean(len(a) for a, _ in kinds['any call']):.0f} cues on average")
    print("5. Does it matter which call it is? Ratio after move calls over ratio after any call")
    for q, D in enumerate(FAR):
        gain = matters(cues, [a for a, _ in kinds["any call"]], len(days), q, rng)
        print(f"   {D:.0f} m: {gain[0]:.2f} ({gain[1]:.2f} to {gain[2]:.2f})")
        if q == 0:
            kindmatters = gain
    print("6. One kind at a time, as many calls as move calls or fewer, 50 draws, no vote")
    for kind in ("mo", "ld", "al", "sn", "cc", "soc", "agg"):
        c = [x for _ in range(50) for x in study(days, anykind(rng, kind))[0]]
        print(f"   {kind:4s} {len(c) / 50:.0f} cues, ratio 15 m {ratio(c, 0)[2]:.2f}, 30 m {ratio(c, 1)[2]:.2f}")
    if not ok:
        print("VERDICT: no verdict about the test, the reaction is not shown in these data")
        return
    for name in ("move calls", "any call"):
        x = main[name, 1, 21]
        print(f"VERDICT, {name}, 21 cues, 30 m: {'finds it' if x >= .8 else 'blind' if x < .5 else 'unreliable'} ({100 * x:.1f}%)")
    lo, hi = kindmatters[1:]
    print("VERDICT, which call it is:", "matters" if lo > 1 else "any call does better" if hi < 1 else "undecided")


# ---------------------------------------------------------------- synthetic groups
def world(kind, rng, ndays=23, n=10, m=460):
    """kind: 'none', 'answer', 'spells' (restless minutes raise calls and leaving alike) or 'sight'
    (animals follow each other by sight, and walking animals call). Only 'answer' has listeners."""
    days = []
    for d in range(ndays):
        chorus, restless = [], [False] * m
        for _ in range(5):
            s = rng.randrange(10, m - 40)
            chorus.append(s)
            for k in range(s - 6, s + 30):
                restless[k] = True
        calls = []
        if kind != "sight":
            for s in chorus:
                for who in rng.sample(range(n), rng.randint(2, 5)):
                    for _ in range(rng.randint(1, 4)):
                        calls.append((s * STEP + rng.uniform(0, 60), who, frozenset(["mo"])))
            for _ in range(10):
                calls.append((rng.uniform(0, m * STEP), rng.randrange(n), frozenset(["mo"])))
        mos = calls[:]
        for _ in range(1000):                       # calls nobody answers; in 'spells' they too come in restless minutes
            k = rng.randrange(m)
            if kind != "spells" or restless[k] or rng.random() < .1:
                calls.append((k * STEP + rng.uniform(0, 9), rng.randrange(n), frozenset(["cc"])))
        x = [[rng.gauss(0, 5), rng.gauss(0, 5)] for _ in range(n)]
        go = [0] * n
        P = [[] for _ in range(n)]
        head = rng.uniform(0, 2 * math.pi)
        for k in range(m):
            head += rng.gauss(0, .05)
            walking = sum(g > 0 for g in go)
            new = []
            for i in range(n):
                h = .02
                if kind == "answer":
                    if len({w for s, w, _ in mos if (k - 12) * STEP <= s <= k * STEP and w != i}) >= 2:
                        h *= 3
                elif kind == "spells" and restless[k]:
                    h *= 3
                elif kind == "sight":
                    h = .01 + .12 * walking / n
                if go[i] == 0 and rng.random() < h:
                    new.append(i)
            for i in new:
                go[i] = 1 + int(rng.expovariate(1 / 8))
            for i in range(n):
                step = 3.0 if go[i] else 0
                x[i][0] += step * math.cos(head) + rng.gauss(0, .7)
                x[i][1] += step * math.sin(head) + rng.gauss(0, .7)
                P[i].append(tuple(x[i]))
                if go[i]:
                    go[i] -= 1
                    if kind == "sight" and rng.random() < .08:
                        calls.append((k * STEP + rng.uniform(0, 9), i, frozenset(["mo"])))
        days.append(prepare({"group": "G" + str(d % 3), "date": str(d), "P": P, "A": [[True] * m for _ in range(n)],
                             "C": sorted(calls, key=lambda c: c[:2])}))
    return days


def trial(job):
    """One synthetic study: is the reaction found, with the others still too, and what does T-128 say?"""
    kind, seed = job
    rng = random.Random(1000 * seed + len(kind))
    days = world(kind, rng)
    out = {}
    for name, quiet in (("valid", False), ("still", True)):
        cues, _, _, r, ci, _, p = valid(days, rng, runs=40, quiet=quiet)
        out[name] = r > 1 and ci[0] > 1 and p <= .05
        out["r" + name] = r
    cues, plac = study(days, move)[0], study(days, move, placebo=True)[0]
    out["says"] = says(cues, plac, 0)[0]
    for q, D in enumerate(FAR):
        for n in (21, 200):
            out[D, n] = small(cues, plac, n, q, rng, 100 if n == 21 else 20)
    out["kind"] = matters(cues, [study(days, anykind(rng))[0] for _ in range(20)], len(days), 0, rng, 500)
    out["base"] = [statistics.mean(y[5][q] for d in days for y in d["M"]) for q in (0, 1)]
    return out


def selftest():
    assert abs(tail(1, [.5, .5]) - .75) < 1e-12 and tail(0, [.1]) == 1
    new, old = masks([(100.0, 0, None), (95.5, 1, None)], 60)
    assert [k for k in range(60) if new[k] & 1] == list(range(10, 23)) and [k for k in range(60) if old[k] & 1] == list(range(23, 35))
    assert [k for k in range(60) if new[k] & 2] == list(range(10, 22))
    print("Synthetic groups, 20 studies of each kind, 23 days of 10 animals")
    with concurrent.futures.ProcessPoolExecutor(3) as pool:
        for kind in ("none", "answer", "spells", "sight"):
            t = list(pool.map(trial, [(kind, s) for s in range(20)]))
            print(f"{kind:7s} ratio {statistics.median(x['rvalid'] for x in t):.2f}, reaction 'there' in {sum(x['valid'] for x in t)}/20; "
                  f"others still: {statistics.median(x['rstill'] for x in t):.2f}, {sum(x['still'] for x in t)}/20; "
                  f"T-128 on all cues {dict(collections.Counter(x['says'] for x in t))}; left {statistics.mean(x['base'][0] for x in t):.3f} (15 m), "
                  f"{statistics.mean(x['base'][1] for x in t):.3f} (30 m)")
            print(f"        move calls over any call {statistics.median(x['kind'][0] for x in t):.2f}, 'matters' in {sum(x['kind'][1] > 1 for x in t)}/{len(t)}")
            for D in FAR:
                print(f"        {D:.0f} m: p < .05 with 21 cues {100 * statistics.mean(x[D, 21][1] for x in t):.0f}%, with 200 cues "
                      f"{100 * statistics.mean(x[D, 200][1] for x in t):.0f}%; support {100 * statistics.mean(x[D, 21][0] for x in t):.0f}% and "
                      f"{100 * statistics.mean(x[D, 200][0] for x in t):.0f}%", flush=True)


def counts(days):
    """No outcome is read here."""
    print("group  date      animals moments move calls  all calls")
    for d in days:
        print(f"{d['group']:6s} {d['date']}  {len({x[0] for x in d['M']}):3d}   {len(d['M']):6d}   {len(move(d)):5d}     {len(d['C']):6d}")
    print(f"dates {len(days)}, listener-days {sum(len({x[0] for x in d['M']}) for d in days)}, moments {sum(len(d['M']) for d in days)}, "
          f"stays {sum(len({x[2] for x in d['M']}) for d in days)}, move calls {sum(len(move(d)) for d in days)}")
    for name, kw in (("2 callers", {}), ("3 callers", {"need": 3}), ("placebo", {"placebo": True}), ("2 callers, others still", {"quiet": True})):
        c, a = study(days, move, **kw)
        print(f"{name}: {len(c)} cues, {len({x[:2] for x in c})} choruses, {len({x[0] for x in c})} dates, abstained {a}")
    rng = random.Random(5)
    for name, kw in (("strangers", 1), ("any call", 0)):
        k = [study(days, move, 2, derange(days, rng)) if kw else study(days, anykind(rng)) for _ in range(10)]
        print(f"{name}, 10 draws: {statistics.mean(len(c) for c, _ in k):.0f} cues, abstained {statistics.mean(a for _, a in k):.0f}")


if __name__ == "__main__":
    if "--test" in sys.argv:
        selftest()
    else:
        data = [prepare(d) for d in load(sys.argv[-1])]
        data = [d for d in data if d["M"]]
        counts(data) if "--counts" in sys.argv else report(data)
