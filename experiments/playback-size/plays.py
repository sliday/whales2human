"""How many plays, whales and family-days would a test with played codas need? A design calculation. No whale's real answer is scored.

  python3 -I plays.py structure CODAS.csv DIR...   what the records allow: hours, times at the surface, plays per day
  python3 -I plays.py families  LOG.csv            how many families a season meets, from the field log S120
  python3 -I plays.py test                         the whole program on made-up whales
  python3 -I plays.py score     CODAS.csv DIR...   the planned tables
CODAS.csv is the table S19A, DIR folders with the prh files of S06. The rules are in plan.md. Needs NumPy and SciPy."""
import csv
import glob
import sys
import warnings
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore", message="Mean of empty slice")   # a day or a play without a whale to score
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

MONTH = {"מרץ": "03", "מאי": "05"}
START = {"sw14_106a": 9925, "sw14_114a": 3050, "sw14_119a": 697, "sw15_078b": 642, "sw15_091b": 5373}  # on the whale from, T-1632
AFTER_TAG, LAST = 3600, 17.5 * 3600            # first play an hour after tagging, last at 17:30
PLANS = ("clock", "soon", "quiet", "talk")
CALL, TURN, DIVE, PAUSE, ANY = range(5)
MEASURES = ("call", "turn", "dive", "pause", "any")
ANSWERS = ("call", "turn", "dive", "pause")
K, REPS, DRAWS, FLIPS = 16, 200, 2000, 999
GRID = (4, 5, 6, 7, 8, 9, 10, 12, 14, 18, 21, 25, 30, 40, 50, 60, 80, 100, 150)
SEASON, SEASONS = 7, 14                        # dates with tags in the best year, 2015, and in all three years


# ---------------------------------------------------------------- records

def whale(name, clock0, p, axis, own, other, start):
    """One whale, one value a second. A stay runs from reaching the top 10 m, after 50 m or more, to leaving it for 50 m or more."""
    n = len(p)
    up, deep = p <= 10, p >= 50
    begin, leave = np.full(n, -1), np.full(n, n + 10**6)
    first = last = None
    for s in range(n):
        if up[s]:
            first = s if first is None else first
            last = s
        elif deep[s] and first is not None:
            begin[first:last + 1], leave[first:last + 1] = first, last
            first = None
    if first is not None:
        begin[first:last + 1] = first          # the record ends during this stay: leaving is not seen
    return dict(name=name, t0=int(round(clock0)), n=n, up=up & (begin >= 0), begin=begin, leave=leave,
                axis=np.vstack([np.zeros((1, 3)), np.cumsum(axis, 0)]), own=np.sort(own), other=np.sort(other), start=start)


def movement(file):
    import s06
    m = s06.loadmat(file, variable_names=["p", "pitch", "head", "fs"])
    fs, p = float(np.ravel(m["fs"])[0]), np.ravel(m["p"]).astype(float)
    n = int(len(p) / fs)
    pitch, head = np.nan_to_num(np.ravel(m["pitch"])), np.nan_to_num(np.ravel(m["head"]))
    sec = (np.arange(len(p)) / fs).astype(int)
    ok = sec < n
    size = np.bincount(sec[ok], minlength=n)
    mean = lambda v: np.bincount(sec[ok], v[ok], n) / size
    return mean(p), np.c_[mean(np.cos(pitch) * np.cos(head)), mean(np.cos(pitch) * np.sin(head)), mean(np.sin(pitch))]


def load(table, folders):
    """{date: [whales]}. Clocks: time of tagging in the table, and for two tags with 20 or more shared codas their median difference."""
    import s06
    files = {s06.tag_of(f): f for d in folders for f in sorted(glob.glob(d + "/*prh1*.mat"))}
    T = {}
    for r in csv.DictReader(open(table, encoding="utf-8")):
        if not r["Focal"]:                     # 133b: the table does not say which calls are the wearer's
            continue
        d, m, y = r["Date"].split("-")
        t = T.setdefault(f"sw{y[2:]}_{r['Tag'][2:]}", dict(date=f"{y}-{MONTH.get(m, m)}-{d}", unit=r["Unit"], on=r["TagOnTime"], c=[]))
        k = int(float(r["nClicks"]))
        t["c"].append((float(r["TsTo"]), float(r["Focal"]) == 1, tuple(float(r[f"ICI{i}"] or 0) for i in range(1, min(k, 40)))))
    dates, unit = {}, {}
    for tag in sorted(T):
        t = T[tag]
        h = [int(x) for x in t["on"].split(":")] if t["on"] else [10, 0, 0]   # 133a has no time of tagging. 133b, same day: 09:48
        t["zero"] = h[0] * 3600 + h[1] * 60 + h[2]
        for a in sorted(T):
            if a >= tag:
                break
            if T[a]["date"] == t["date"]:
                same = [x[0] - y[0] for x in T[a]["c"] for y in t["c"] if len(x[2]) == len(y[2]) >= 3
                        and max(abs(g - i) for g, i in zip(x[2], y[2])) < .002]
                if len(same) >= 20:
                    t["zero"] = T[a]["zero"] + float(np.median(same))
        p, axis = movement(files[tag])
        own, other = [np.array([x[0] for x in t["c"] if x[1] == w and x[0] < len(p)]) for w in (True, False)]
        dates.setdefault(t["date"], []).append(whale(tag, t["zero"], p, axis, own, other, START.get(tag, 0)))
        unit[t["date"]] = t["unit"]
    return dates, unit


def madeup(rng, days=14):
    """Whales with a dive cycle, bouts of calls and a wandering course, none of whom hears anything."""
    out = {}
    for d in range(days):
        ws, shift = [], rng.normal(0, 600)
        for w in range(1 + d % 2):
            p, day = [], rng.uniform(.5, 1.5)
            while len(p) < 8 * 3600:
                up = int(rng.uniform(1200, 4000) if rng.random() < .15 else np.clip(rng.normal(540, 120), 200, 900))
                down = int(np.clip(rng.normal(2700, 400), 1200, 3600))
                p += [2.] * up + list(800 * np.sin(np.pi * (np.arange(down) + 1) / (down + 1)))
            p = np.array(p[:8 * 3600])
            turn = np.cumsum(rng.normal(0, .02 * day, len(p)))
            calls = [b + np.cumsum(rng.exponential(6, rng.integers(5, 40))) for b in rng.uniform(0, len(p), 12)]
            calls = np.concatenate(calls)
            calls = np.sort(calls[(calls < len(p) - 1)])
            calls = calls[p[calls.astype(int)] < 200]
            mine = rng.random(len(calls)) < .5
            ws.append(whale(f"d{d}w{w}", 9 * 3600 + shift + 900 * w, p, np.c_[np.cos(turn), np.sin(turn), 0 * turn], calls[mine], calls[~mine], 0))
        out[f"day {d:02d}"] = ws
    return out


# ---------------------------------------------------------------- plays

def moments(ws, plan, gap, rng, reach=120):
    """Times (clock seconds) at which a boat that follows the plan would play, for one day, and nothing from the future."""
    lo = min(w["t0"] + w["start"] for w in ws) + AFTER_TAG
    hi = int(min(LAST, max(w["t0"] + w["n"] for w in ws) - 180))
    if hi <= lo:
        return []
    clock = np.arange(lo, hi)
    seen, codas = np.zeros(len(clock), bool), []
    for w in ws:
        s = clock - w["t0"]
        ok = (s >= w["start"] + AFTER_TAG) & (s < w["n"] - 180)
        i = np.where(ok, s, 0)
        seen |= ok & w["up"][i] & (s - w["begin"][i] >= (0 if plan == "clock" else reach))
        codas += [w["own"] + w["t0"], w["other"] + w["t0"]]
    codas = np.sort(np.concatenate(codas))
    if plan == "clock":
        return [t for t in range(lo + int(rng.integers(gap)), hi, gap) if seen[t - lo]][:K]
    j = np.searchsorted(codas, clock, "right") - 1          # the last coda that had begun
    since = np.where(j >= 0, clock - codas[np.maximum(j, 0)], 10**6) if len(codas) else np.full(len(clock), 10**6)
    fit = seen & (since >= 180 if plan == "quiet" else since <= 60 if plan == "talk" else True)
    out, t, where = [], 0, np.flatnonzero(fit)
    while len(out) < K:
        k = np.searchsorted(where, t)
        if k == len(where):
            break
        s = where[k] + int(rng.integers(0, 31))             # up to half a minute to get ready, then look again
        if s < len(fit) and fit[s]:
            out.append(int(clock[s]))
            t = s + gap
        else:
            t = max(s, where[k] + 1)
    return out


def mean_axis(w, a, b):
    v = w["axis"][b] - w["axis"][a]
    return v / max(np.linalg.norm(v), 1e-9)


def angle(a, b):
    return np.degrees(np.arccos(np.clip(a @ b, -1, 1)))


def outcomes(w, t, rng, size=60., slow=1.):
    """Scores of one whale after a play at clock time t: as recorded, and with each planted answer. None if it is not at the surface."""
    s = t - w["t0"]
    if not (w["start"] + AFTER_TAG <= s < w["n"] - 180) or w["begin"][s] < 0:
        return None
    own = lambda a, b: np.searchsorted(w["own"], b, "right") > np.searchsorted(w["own"], a, "right")
    before, after = mean_axis(w, s - 15, s), mean_axis(w, s + 10, s + 25)
    y = np.zeros((5, 5))                                     # rows: recorded, then four answers. Columns: measures
    y[:, CALL], y[:, TURN], y[:, DIVE] = own(s, s + 30), angle(before, after), w["leave"][s] - s <= 120
    y[:, PAUSE] = np.nan if not own(s - 60, s) else not own(s, s + 60)
    wait = rng.lognormal(np.log(4 * slow), .6)
    if wait <= 30:
        y[1, CALL] = 1
    if wait <= 60 and not np.isnan(y[1, PAUSE]):
        y[1, PAUSE] = 0
    a = np.radians(size) * rng.choice([-1, 1]) * np.clip((17.5 - rng.uniform(2, 8) * slow) / 5, 0, 1)
    y[2, TURN] = angle(before, np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]) @ after)
    if rng.lognormal(np.log(40 * slow), .6) <= 120:
        y[3, DIVE] = 1
    if not np.isnan(y[4, PAUSE]):
        first = w["own"][np.searchsorted(w["own"], s, "right"):][:1]
        y[4, PAUSE] = 1 if not len(first) or first[0] - s > 2 * slow else 0
        y[4, CALL] = own(s, s + 2 * slow)
    y[:, ANY] = (y[:, CALL] > 0) | (y[:, DIVE] > 0) | (y[:, TURN] > 45)
    earlier = np.array([own(s - 30, s), angle(mean_axis(w, max(s - 50, 0), max(s - 35, 1)), mean_axis(w, max(s - 25, 0), max(s - 10, 1))), 0, np.nan, 0])
    earlier[ANY] = (earlier[CALL] > 0) | (earlier[TURN] > 45)
    return y, earlier


def library(dates, plan, tags="one", gap=600, seed=1, reach=120, **how):
    """REPS plans for each day. y[day x rep, play, whale, answer, measure], the same before the play, nan where nobody is scored."""
    rng = np.random.default_rng(seed)
    n = len(dates) * REPS
    y, e, m = np.full((n, K, 3, 5, 5), np.nan), np.full((n, K, 3, 5), np.nan), np.zeros((n, K, 3), bool)
    for d, ws in enumerate(dates.values()):
        for r in range(REPS):
            use = [ws[rng.integers(len(ws))]] if tags == "one" else ws
            for k, t in enumerate(moments(use, plan, gap, rng, reach)):
                for j, w in enumerate(use):
                    got = outcomes(w, t, rng, **how)
                    if got:
                        y[d * REPS + r, k, j], e[d * REPS + r, k, j], m[d * REPS + r, k, j] = *got, True
    return dict(y=y, e=e, m=m, days=len(dates), date=np.repeat(np.arange(len(dates)), REPS), names=list(dates))


def lottery(rng, n, arms):
    """which of the arms comes when: every block holds each arm once, in random order"""
    return np.concatenate([rng.permuted(np.tile(np.arange(arms), (n, 1)), axis=1) for _ in range(-(-K // arms))], 1)[:, :K]


def world(lib, rng, answer, measure, coda=0., noise=0., boat=0., cap=8, tire=1., joint=False, arms=2, order=None, more=0., design="lottery"):
    """One score per day: mean after codas minus mean of the control. coda, noise, boat: share of plays answered by a whale at the start of a day.
    Arms: 0 coda, 1 noise (or the silent play if noise is 0), 2 silent play. boat: the boat's own doings before every trial are answered."""
    y, m = lib["y"][..., measure], lib["m"].copy()
    n = len(m)
    arm = lottery(rng, n, arms) if order is None else np.tile(np.resize(order, K), (n, 1))
    share = np.array([coda, noise, 0.])[arm]
    heard, gone, count = np.zeros(n), np.zeros((n, 3), int), np.zeros(n, int)
    score = np.full(m.shape, np.nan)
    u, v = rng.random(m.shape), rng.random(m.shape)
    if joint:
        u, v = np.repeat(u[..., :1], 3, 2), np.repeat(v[..., :1], 3, 2)
    extra = np.zeros(n)
    if more:                                                 # calls that the table did not list: on half of the days, at twice this share of plays
        extra = 2 * more * (rng.random(n) < .5)
    a = ANSWERS.index(answer) + 1
    for k in range(K):
        here = m[:, k] & (gone == 0)
        on = here.any(1) & (count < cap)
        yes = (u[:, k] < (share[:, k] * tire ** heard)[:, None]) | (v[:, k] < boat)
        plain = y[:, k, :, 0]
        if more:
            plain = np.where(here, np.maximum(plain, rng.random(plain.shape) < extra[:, None]), np.nan)
        score[:, k] = np.where(here & on[:, None], np.where(yes, np.fmax(y[:, k, :, a], plain) if more else y[:, k, :, a], plain), np.nan)
        count += on
        heard += on & (arm[:, k] < 2) & (share[:, k] > 0)
        gone = np.maximum(gone - 1, 0)
        if answer == "dive":                                 # it is away for the next four turns, some 45 minutes
            gone = np.where(here & on[:, None] & yes & (y[:, k, :, a] > 0), 4, gone)
    with np.errstate(all="ignore"):
        play = np.nanmean(score, 2)
        good = ~np.isnan(play)
        side = lambda j: np.where(good & (arm == j), play, 0).sum(1) / (good & (arm == j)).sum(1)
        if design == "lottery":
            D = side(0) - side(1)
        elif design == "before":
            b = np.nanmean(np.where(np.isnan(score), np.nan, lib["e"][..., measure]), 2)
            D = np.where(good, play - b, 0).sum(1) / good.sum(1)
        else:                                                # moments picked later from the same day, no boat, no sound
            swap = np.concatenate([d * REPS + rng.permutation(REPS) for d in range(lib["days"])])
            base = np.where(m[swap], y[swap, :, :, 0], np.nan)[:, :cap]
            D = side(0) - np.nanmean(base, (1, 2))
    pairs = None
    if design == "lottery" and arms == 2 and order is None:
        s = np.where(arm == 0, play, -play).reshape(n, -1, 2).sum(2)
        pairs = np.where(np.isnan(s), 0, s)
    return dict(D=D, plays=good.sum(1), whales=(~np.isnan(score)).sum((1, 2)), pairs=pairs, score=score, arm=arm)


# ---------------------------------------------------------------- the test

def passes(x, rng, level=.05):
    """Two-sided sign-flip test on each row of x. +1, -1 or 0. A day without a score is 0 and has no say."""
    x = np.nan_to_num(x)
    n = x.shape[1]
    if n <= 9:
        s = 1 - 2 * ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1)
        extra = 0
    else:
        s, extra = rng.choice([-1, 1], (FLIPS, n)), 1
    obs = x.sum(1)
    p = ((np.abs(x @ s.T) >= np.abs(obs)[:, None] - 1e-9).sum(1) + extra) / (len(s) + extra)
    return np.where(p <= level, np.sign(obs), 0)


def draw(D, lib, n, rng, other=None, visits=1):
    """DRAWS made-up studies of n families. With `other`, half of the families follow D and half follow it."""
    pick = rng.integers(0, len(D), (DRAWS, n, visits))
    x = D[pick]
    if other is not None:
        x = np.where((rng.random((DRAWS, n)) < .5)[..., None], x, other[pick])
    return np.nanmean(x, 2)


def power(D, lib, n, seed=5, sign=1, level=.05, **k):
    rng = np.random.default_rng(seed)
    r = passes(draw(D, lib, n, rng, **k), rng, level)
    return float((r == sign).mean()) if sign else float((r != 0).mean())


def need(D, lib, **k):
    """smallest number of families in GRID with 80% found there and at the next step. None: more than 150"""
    last = None
    for n in GRID:
        if power(D, lib, n, **k) >= .8:
            if last is not None:
                return last
            last = n
        else:
            last = None
    return last


def say(n):
    return "over 150" if n is None else str(n)


# ---------------------------------------------------------------- tables

def structure(dates, unit):
    print("date, unit | tag: hours in the playing time, at the surface, stays, own codas listed in them")
    for d, ws in dates.items():
        for w in ws:
            s = np.arange(w["n"])
            on = (s >= w["start"] + AFTER_TAG) & (s < w["n"] - 180) & (s + w["t0"] < LAST)
            top = on & (w["begin"] >= 0)
            own = w["own"].astype(int)
            print(f"{d} {unit.get(d, ''):3} | {w['name']}: {on.sum() / 3600:.1f} h, {top.sum() / 3600:.1f} h, {len(set(w['begin'][top]))} stays, {int(top[own].sum())} own codas")
    for tags in ("one", "all"):
        for plan in PLANS:
            rng, rows, both = np.random.default_rng(3), [], []
            for d, ws in dates.items():
                got = []
                for _ in range(100):
                    use = [ws[rng.integers(len(ws))]] if tags == "one" else ws
                    t = moments(use, plan, 600, rng)
                    got.append(len(t))
                    if tags == "all" and len(ws) > 1:
                        both += [sum(0 <= x - w["t0"] < w["n"] - 180 and w["begin"][x - w["t0"]] >= 0 and x - w["t0"] >= w["start"] + AFTER_TAG for w in ws) for x in t]
                rows.append(np.mean(got))
            print(f"{tags:3} tags, {plan:5}: plays a day {np.mean(rows):.1f}, middle day {np.median(rows):.1f}, days with fewer than two {sum(x < 2 for x in rows)} of {len(rows)}"
                  + (f"; two or more tagged whales up at {np.mean(np.array(both) > 1):.0%} of plays" if both else "") + "  by day " + " ".join(f"{x:.0f}" for x in rows))


def line(*x):
    print("| " + " | ".join(str(v) for v in x) + " |")


FAULTS = [("Lottery, coda against noise", dict()), ("Lottery, coda against silent play", dict(silent=1)),
          ("Codas in the first half of the day, noises in the second", dict(order=(0, 0, 0, 0, 1, 1, 1, 1))), ("After the coda against before it", dict(design="before")),
          ("Coda against moments picked later, no boat", dict(design="picked"))]


def false_yes(lib, n, measure, answer, tire, joint=False, **k):
    """Yes in either direction when a coda is no more than any noise, for each fault: nobody answers, the boat is answered, any sound is"""
    out = []
    for i, (name, f) in enumerate(FAULTS):
        f = dict(f)
        silent = f.pop("silent", 0)
        row = []
        for coda, noise, boat in ((0, 0, 0), (0, 0, .33), (.33, .33, 0)):
            w = world(lib, np.random.default_rng(100 + i), answer, measure, coda=coda, noise=0 if silent else noise, boat=boat, tire=tire, joint=joint, **f, **k)
            row.append(power(w["D"], lib, n, sign=0))
        out.append((name, row))
    return out


def pooled(lib, rng_seed, measure, answer, n, **k):
    """The careless count: every whale at every play is its own case, chi-square of answers after coda and noise"""
    rng = np.random.default_rng(rng_seed)
    w = world(lib, rng, answer, measure, **k)
    s, arm = w["score"], np.repeat(w["arm"][..., None], 3, 2)
    c = [np.where((arm == j) & ~np.isnan(s), v, 0).sum((1, 2)) for j in (0, 1) for v in (np.nan_to_num(s), 1.)]
    pick = rng.integers(0, len(s), (DRAWS, n))
    a, A, b, B = (x[pick].sum(1) for x in c)
    with np.errstate(all="ignore"):
        q = (a + b) / (A + B)
        z = (a / A - b / B) / np.sqrt(q * (1 - q) * (1 / A + 1 / B))
    return float((np.abs(np.nan_to_num(z)) > 1.96).mean())


def tables(dates, brief=False):
    several = {d: ws for d, ws in dates.items() if len(ws) > 1}
    lib = {p: library(dates, p, seed=11 + i) for i, p in enumerate(PLANS)}
    W = lambda l, seed=7, **k: world(l, np.random.default_rng(seed), **k)

    print("\n## 1. What the whales do anyway at the moment of a play (no sound, no answer)")
    line("Plan", "Plays a day", "Calls within 30 s", "Turns, middle angle", "Turns over 45", "Leaves within 120 s", "Has just called", "of these silent for 60 s", "Any")
    for p in PLANS:
        y = lib[p]["y"][:, :, 0, 0]
        ok = lib[p]["m"][:, :, 0]
        v = y[ok]
        line(p, f"{ok.sum() / len(ok):.1f}", f"{v[:, CALL].mean():.1%}", f"{np.median(v[:, TURN]):.0f}", f"{(v[:, TURN] > 45).mean():.0%}", f"{v[:, DIVE].mean():.1%}",
             f"{(~np.isnan(v[:, PAUSE])).mean():.0%}", f"{np.nanmean(v[:, PAUSE]):.0%}" if (~np.isnan(v[:, PAUSE])).any() else "-", f"{v[:, ANY].mean():.0%}")

    print("\n## 2. False yes, plan soon, up to 8 plays a day, per 100 studies")
    line("Days", "Answer", "Tiring", "Comparison", "nobody answers", "the boat is answered, 33%", "any sound is answered, 33%")
    for n in (SEASON, SEASONS, 30):
        for a, tire in (("call", 1.), ("call", .7), ("turn", 1.), ("dive", 1.)):
            if tire < 1 and n != SEASONS:
                continue
            for name, row in false_yes(lib["soon"], n, MEASURES.index(a), a, tire):
                line(f"{n} days", a, f"tiring {tire}", name, *(f"{100 * x:.1f}" for x in row))
    print("the same by plan quiet, call, 14 days")
    for name, row in false_yes(lib["quiet"], SEASONS, CALL, "call", 1.):
        line(name, *(f"{100 * x:.1f}" for x in row))
    print("best of four measures (call, turn, dive, any) called a yes, nobody answers, 14 days:")
    rng, w = np.random.default_rng(8), [W(lib["soon"], answer="call", measure=k)["D"] for k in (CALL, TURN, DIVE, ANY)]
    pick = rng.integers(0, len(w[0]), (DRAWS, SEASONS))
    print(f"  {100 * np.mean(np.any([passes(x[pick], rng) != 0 for x in w], 0)):.1f}")

    print("half of the families answer only codas (33%), half only noises, so that families in general prefer neither. Yes in either direction:")
    A, B = W(lib["soon"], answer="call", measure=CALL, coda=.33)["D"], W(lib["soon"], answer="call", measure=CALL, noise=.33)["D"]
    rng = np.random.default_rng(9)
    side, pick = rng.random((DRAWS, 5, 1)) < .5, rng.integers(0, len(A), (DRAWS, 5, 3))
    x = np.where(side, A[pick], B[pick]).reshape(DRAWS, 15)
    print(f"  15 days with 5 families, the day as unit {100 * np.mean(passes(x, rng) != 0):.1f}; 15 families, one day each {100 * power(A, lib['soon'], 15, sign=0, other=B):.1f}")

    print("\n## 3. Main table: days with a tag needed for 80% (plan, answer scored by its own measure), nobody answers noise, up to 8 plays")
    shares = (.1, .2, .33, .5, .67)
    line("Answer", "Plan", "False yes at 14 days", *(f"{s:.0%} answered" for s in shares))
    main = {}
    for a in ANSWERS + ("any",):
        for p in PLANS:
            if a == "pause" and p != "talk":
                continue
            meas = MEASURES.index(a)
            real = "call" if a == "any" else a
            f = power(W(lib[p], answer=real, measure=meas)["D"], lib[p], SEASONS, sign=0)
            main[a, p] = [need(W(lib[p], answer=real, measure=meas, coda=s)["D"], lib[p]) for s in shares] + [f]
            line(a + (" (they call)" if a == "any" else ""), p, f"{100 * f:.1f}", *map(say, main[a, p][:-1]))
    w = W(lib["soon"], answer="turn", measure=ANY, coda=.33)
    print("any, soon, when they turn, 33%:", say(need(w["D"], lib["soon"])), " when they dive:", say(need(W(lib["soon"], answer="dive", measure=ANY, coda=.33)["D"], lib["soon"])))

    print("\n## 4. Decision, one coda in three answered")
    fair = {k: v for k, v in main.items() if v[-1] <= .075}
    words = {}
    for a in ("call", "turn", "dive"):
        plan = min((p for p in PLANS if (a, p) in fair), key=lambda p: fair[a, p][2] or 999)
        v = fair[a, plan][2] or 999
        words[a] = v
        print(f"  {a}: {say(fair[a, plan][2])} days by plan {plan}:", "one good season" if v <= SEASON else "three seasons" if v <= SEASONS else "out of reach")
    inside = sum(v <= SEASONS for v in words.values())
    print("VERDICT:", "within reach" if inside == 3 else "out of reach" if not inside else "depends on the answer")
    total = {p: sum(main[a, p][2] or 999 for a in ("call", "turn", "dive")) for p in PLANS if all((a, p) in fair for a in ("call", "turn", "dive"))}
    best = min(total, key=total.get)
    print("RECOMMENDED PLAN:", best, total)
    line("Up to so many plays a day", "call", "turn", "dive", "plays a day")
    caps = {}
    for c in (2, 4, 6, 8, 16):
        w = [W(lib[best], answer=a, measure=MEASURES.index(a), coda=.33, cap=c) for a in ("call", "turn", "dive")]
        caps[c] = [need(x["D"], lib[best]) for x in w]
        line(c, *map(say, caps[c]), f"{w[0]['plays'].mean():.1f}")
    few = next(c for c in caps if (caps[c][0] or 999) <= 1.25 * (caps[16][0] or 999))
    print("RECOMMENDED LIMIT, the fewest plays with at most a quarter more days than 16 plays (call):", few)
    print("  three measures at once, each at 5%/3, with that plan and limit, 33% and 50%:", *(f"{a} " + " ".join(say(need(W(lib[best], answer=a, measure=MEASURES.index(a), coda=s, cap=few)["D"], lib[best], level=.05 / 3)) for s in (.33, .5)) for a in ("call", "turn", "dive")))

    k = lambda a, s: need(W(lib[best], answer=a, measure=MEASURES.index(a), coda=s, cap=few)["D"], lib[best])
    print("  SMALLEST HONEST VERSION, days until every second coda answered is found, call / turn / dive:", *(say(k(a, .5)) for a in ("call", "turn", "dive")))
    print("  noise answered half as often as codas, same plan and limit, 33%, 50%, 67%:", *(f"{a} " + " ".join(say(need(W(lib[best], answer=a, measure=MEASURES.index(a), coda=s, noise=s / 2, cap=few)["D"], lib[best])) for s in (.33, .5, .67)) for a in ("call", "turn", "dive")))

    print("\n## 5. What helps and what hurts (answer: call, plan soon, 33% and 50% answered)")
    base, L = dict(answer="call", measure=CALL), lib["soon"]
    line("Change", "33%", "50%", "plays a day", "false yes at 14 days")

    def row(name, l=L, **k):
        g = dict(base, **k)
        ws = [W(l, coda=s, **g) for s in (.33, .5)]
        line(name, *(say(need(x["D"], l)) for x in ws), f"{ws[0]['plays'].mean():.1f}", f"{100 * power(W(l, **g)['D'], l, SEASONS, sign=0):.1f}")
    row("as planned, up to 8 plays")
    row("each sound heard cuts the next answer by 30%", tire=.7)
    row("the same, up to 4 plays", tire=.7, cap=4)
    row("the same, up to 2 plays", tire=.7, cap=2)
    row("three kinds of play (coda, noise, silent)", arms=3)
    row("whales call by themselves after 10% more plays than listed", more=.1)
    row("the same, 20% more", more=.2)
    row("half an hour between plays", library(dates, "soon", gap=1800, seed=21))
    row("the boat needs 5 minutes to reach a whale that came up, not 2", library(dates, "soon", seed=24, reach=300))
    row("answers four times slower", library(dates, "soon", seed=22, slow=4.))
    for s in (.33, .5):
        ws = [W(L, coda=min(2 * s, 1), **base)["D"], W(L, **base)["D"]]
        print(f"  half of the families answer {min(2 * s, 1):.0%}, half never: 1, 2, 3 days with each family: families", *(say(need(ws[0], L, other=ws[1], visits=v)) for v in (1, 2, 3)))
    for s in (.33, .5):
        w = W(L, coda=s, noise=s / 2, **base)["D"]
        print(f"  noise is answered half as often, {s:.0%}: {say(need(w, L))}")
    for g in (30., 90.):
        l = library(dates, "soon", seed=23, size=g)
        print(f"  answer turn of {g:.0f} degrees, 33% and 50%:", *(say(need(W(l, answer='turn', measure=TURN, coda=s)["D"], l)) for s in (.33, .5)))

    print("\n## 6. A second and third tagged whale, on the days that have them")
    one, all_ = library(several, "soon", seed=31), library(several, "soon", "all", seed=32)
    print(f"  {len(several)} days; plays a day with one tag {W(one, **base)['plays'].mean():.1f}, with all {W(all_, **base)['plays'].mean():.1f}, whales scored {W(all_, **base)['whales'].mean():.1f}")
    line("Answer", "One tag", "All tags, each decides alone", "All tags, all or none answer")
    for a in ("call", "turn", "dive"):
        for s in (.33, .5):
            k = dict(answer=a, measure=MEASURES.index(a), coda=s)
            line(f"{a} {s:.0%}", say(need(W(one, **k)["D"], one)), say(need(W(all_, **k)["D"], all_)), say(need(W(all_, joint=True, **k)["D"], all_)))
    print("  false yes when any sound is answered by all or none (33%), 14 days: families as unit, every whale at every play as its own case")
    for a in ("call", "dive"):
        k = dict(answer=a, measure=MEASURES.index(a), coda=.33, noise=.33, joint=True)
        print(f"   {a}: {100 * power(W(all_, **k)['D'], all_, SEASONS, sign=0):.1f} and {100 * pooled(all_, 9, k['measure'], a, SEASONS, **{x: k[x] for x in ('coda', 'noise', 'joint')}):.1f}")

    L = lib[best]
    print(f"\n## 7. The lottery as the unit: do THESE whales answer? Share found, call, plan {best}, up to {few} plays, days 3 5 7 10 14")
    for s in (0, .2, .33, .5, .67):
        w = W(L, coda=s, cap=few, **base)
        got = []
        for n in (3, 5, 7, 10, 14):
            rng = np.random.default_rng(6)
            x = w["pairs"][rng.integers(0, len(w["pairs"]), (DRAWS, n))].reshape(DRAWS, -1)
            got.append(np.mean(passes(x, rng) != 0) if s == 0 else np.mean(passes(x, rng) == 1))
        fam = [power(w["D"], L, n, sign=1 if s else 0) for n in (3, 5, 7, 10, 14)]
        print(f"  {s:.0%}: by pairs of plays " + " ".join(f"{x:.0%}" for x in got) + "   by families " + " ".join(f"{x:.0%}" for x in fam))

    print(f"\n## 8. What a no would rule out: share found, plan {best}, up to {few} plays")
    line("Answer", "Days", *(f"{s:.0%}" for s in (.1, .2, .33, .5, .67, .9)))
    for a in ("call", "turn", "dive"):
        for n in (SEASON, SEASONS, 30):
            line(a, n, *(f"{power(W(L, answer=a, measure=MEASURES.index(a), coda=s, cap=few)['D'], L, n):.0%}" for s in (.1, .2, .33, .5, .67, .9)))


def families(log):
    """Families met in each year of the field log. F and U travel together and count as one. Males and unknown whales are left out."""
    years = {}
    for r in csv.DictReader(open(log, encoding="utf-8")):
        got = {("F&U" if k in ("F", "U") else k) for k, v in r.items() if k and k not in ("Date", "Male", "UNK", "NoUnit") and v not in ("0", "0.0", "")}
        years.setdefault(r["Date"][:4], []).append(got)
    many = []
    for y, days in sorted(years.items()):
        count = {f: sum(f in d for d in days) for d in days for f in d}
        many.append(len(count))
        print(f"{y}: {len(days)} days at sea, {len(count)} families, {sum(v >= 3 for v in count.values())} of them on 3 days or more")
    print("families in a year: middle", np.median(many), "least", min(many), "most", max(many))


def selftest():
    rng = np.random.default_rng(1)
    x = rng.normal(0, 1, (DRAWS, 12))
    assert (passes(np.ones((1, 6)), rng) == 1).all() and (passes(np.ones((1, 5)), rng) == 0).all()
    f = (passes(x, rng) != 0).mean()
    assert .035 < f < .065, f
    dates = madeup(np.random.default_rng(2))
    ws = next(iter(dates.values()))
    for p in PLANS:
        t = moments(ws, p, 600, np.random.default_rng(3))
        assert all(b - a >= 600 for a, b in zip(t, t[1:]))
        assert all(any(w["up"][x - w["t0"]] for w in ws if 0 <= x - w["t0"] < w["n"]) for x in t)
    print("small checks passed; false yes of the sign test on plain numbers", round(float(f), 3))
    structure(dates, {})
    tables(dates)


if __name__ == "__main__":
    if sys.argv[1] == "test":
        selftest()
    elif sys.argv[1] == "families":
        families(sys.argv[2])
    else:
        got, unit = load(sys.argv[2], sys.argv[3:])
        structure(got, unit) if sys.argv[1] == "structure" else tables(got)
