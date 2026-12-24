"""What would listener.py find? Trials on displaced codas only. Steps 8 and 9 of plan.md.

python3 -s power.py test   S19A.csv MOVEDIR MODELDIR                     the six worlds of test.txt, 99 copies
python3 -s power.py past   S19A.csv MOVEDIR MODELDIR                     does any input of the forecast see the last 5 seconds?
python3 -s power.py trials S19A.csv MOVEDIR MODELDIR WORLD FIRST LAST COPIES    one line per trial
python3 -s power.py table  power.csv                                     shares of trials, power.txt

Every coda played here lies at least 60 s from its true place or comes from a tag of another date, so the real pairing is
never scored. Reactions are written into the published sensor rows, before any filter, and the movement series, the outcomes
and the forecast are then made again from the altered rows.
"""
import csv
import json
import pathlib
import sys

import numpy as np
from scipy.signal import lfilter

import forecast as F
import listener as L
import movement as M

SEC, CELL = L.SEC, 20261223
# world: which codas are played, share of them answered, and what else differs from a full, prompt reaction
WORLDS = {
    "1 in 3": ("missed", 1 / 3, {}), "1 in 5": ("missed", .2, {}), "1 in 10": ("missed", .1, {}),
    "1 in 3, half as strong": ("missed", 1 / 3, dict(size=.5)), "1 in 5, half as strong": ("missed", .2, dict(size=.5)),
    "1 in 3, half of the dates": ("missed", 1 / 3, dict(half=True)), "1 in 3, up or down by whale": ("missed", 1 / 3, dict(sign=True)),
    "1 in 5, all listed": ("listed", .2, {}),
    "state 30 s, 1 in 3": ("missed", 1 / 3, dict(state=30)), "state 120 s, 1 in 3": ("missed", 1 / 3, dict(state=120)),
    "state 30 s, every coda": ("missed", 1, dict(state=30)), "state 120 s, every coda": ("missed", 1, dict(state=120)),
    "nothing, never met": ("never", 0, {}), "nothing, missed": ("missed", 0, {}), "nothing, listed": ("listed", 0, {}),
    "nothing, after vigorous": ("vigorous", 0, {}),
    "new 12, 1 in 5": ("listed", .2, dict(dates=12)), "new 16, 1 in 5": ("listed", .2, dict(dates=16)), "new 45, 1 in 10": ("listed", .1, dict(dates=45)),
    "new 20, nothing": ("listed", 0, dict(dates=20)),
    # added when 16 dates had turned out too few
    "new 20, 1 in 5": ("listed", .2, dict(dates=20)), "new 24, 1 in 5": ("listed", .2, dict(dates=24)), "new 30, 1 in 5": ("listed", .2, dict(dates=30))}


def react(rng, v, g, share, size=1, sign=1, state=0):
    """The seven series after 10 s reactions to a random share of the codas, planted in the sensor rows."""
    raw, end = v["raw"], g[rng.random(len(g)) < share, 1]
    if state:                                                       # not after the coda but anywhere around it
        end = end + rng.integers(-state, state + 1, len(end)) * SEC
    end = end[(end > (v["on"] + 20) * SEC) & (end < (v["off"] - 20) * SEC)]
    side = rng.choice([-1, 1], len(end))
    fs, n = float(raw["fs"]), len(raw["p"])
    first = -(-end * int(2 * fs) // (2 * SEC))                      # first row at or after the end of the coda
    long, inside = int(10 * fs), np.zeros(n + 1, bool)
    for a in first:
        inside[a:min(a + long, n)] = True
    out = {k: raw[k].copy() for k in ("p", "pitch", "roll", "head", "a")}
    speed = np.where(inside[:n], .3 * size * sign / fs, 0)          # metres a row; the gain fades with 300 s
    out["p"] += lfilter([1.], [1., -np.exp(-1 / (300 * fs))], np.r_[0, speed[:-1]])
    edge = np.flatnonzero(np.diff(np.r_[False, inside].astype(int)))
    more = (1 + .5 * size)**sign
    for a, b in zip(edge[::2], edge[1::2]):                         # each unbroken run once: away from the line through its ends
        x = np.column_stack([raw["pitch"][a:b], np.unwrap(raw["roll"][a:b]), np.unwrap(raw["head"][a:b]), raw["a"][a:b]])
        if np.isfinite(x).all():
            line = x[0] + (x[-1] - x[0]) * np.linspace(0, 1, b - a)[:, None]
            x = line + more * (x - line)
            out["pitch"][a:b], out["roll"][a:b], out["head"][a:b], out["a"][a:b] = np.clip(x[:, 0], -np.pi / 2, np.pi / 2), x[:, 1], x[:, 2], x[:, 3:]
    if sign > 0:                                                    # a turn of 20 degrees within the first second, kept
        turn, step = np.zeros(n), int(fs)
        for a, s in zip(first, side):
            turn[a:a + step] += s * np.radians(20) * size / step
        out["head"] += np.cumsum(turn)
    new = M.seconds(dict(raw, **out))
    return dict(v["rec"], **{k: new[k] for k in ("p", "level", "up", "rate", "odba", "jerk", "roll")})


def listed(rng, v, g, moved):
    """The codas a table would list: a share by depth that varies between exchanges, and faint ones more often missed."""
    r = np.clip(v["share"], .002, .998)
    x = np.cumsum(np.r_[True, np.diff(g[:, 0]) > 60 * SEC]) - 1
    U = rng.beta(2 * r, 2 * (1 - r), (x[-1] + 1, 5))
    layer = np.searchsorted([.5, 2, 200, 400], v["rec"]["p"][g[:, 0] // SEC], "right")
    loud = rng.random(len(g)) < .7
    seen = (rng.random(len(g)) < U[x, layer]) & (rng.random(len(g)) > np.where(loud, .01, .22))
    return g, g[seen], moved[seen]


def played(rng, v, kind, donor=None):
    """All codas that arrive, those listed, and how far the listed ones are from their true place."""
    if kind == "never":                                             # codas heard on another date, laid anywhere on this record
        h = donor["heard"]
        for _ in range(60):
            g = h + np.array([1, 1, 0]) * rng.integers(v["on"] * SEC - h[-1, 1], v["off"] * SEC - h[0, 0])
            g = g[(g[:, 0] >= v["on"] * SEC) & (g[:, 1] < v["off"] * SEC)]
            if len(g) >= 12:
                break
        return g, g, None
    if kind == "vigorous":                                          # of 40 streams the one that follows the most vigorous 30 s
        c = F.total(np.log(v["rec"]["jerk"] + .01))
        before = lambda e: np.mean(c[np.maximum(e // SEC, 30)] - c[np.maximum(e // SEC, 30) - 30])
        many = [w for w in (played(rng, v, "missed") for _ in range(40)) if len(w[1]) >= 3]
        return max(many, key=lambda w: before(w[1][:, 1]))
    if kind == "listed":
        g, moved = L.shifted(rng, v, v["heard"], None)
        return g, g, moved
    two = [L.shifted(rng, v, v["heard"], None) for _ in range(2)]   # two streams at once, thinned to about one
    g, moved = (np.concatenate(x) for x in zip(*two))
    order = np.lexsort((g[:, 2], g[:, 1], g[:, 0]))
    return listed(rng, v, g[order], moved[order])


def trial(D, models, world, number, n):
    kind, share, how = WORLDS[world]
    how = dict(how)
    cell, dates = list(WORLDS).index(world), how.pop("dates", 0)
    rng = np.random.default_rng([CELL, cell, number])
    names, cap, donor, big = list(D), None, {}, L.BIG
    if dates:                                                       # new dates are imitated by present ones with 86 moments or more
        cap, pool = 90, [d for d in D if D[d]["cap"] >= 86]
        D = {f"{d}#{i}": D[d] for i, d in enumerate(rng.choice(pool, dates))}
        names, big = list(D), None
    mixed = dict(zip(names, rng.permutation(np.resize([1, -1], len(names)))))
    if kind == "never":                                             # no known shared wearer
        fold = lambda d: F.FOLD[D[d]["tag"][:6]]
        while True:
            donor = dict(zip(names, (names[i] for i in rng.permutation(len(names)))))
            if all(fold(a) != fold(b) for a, b in donor.items()):
                break
        big = next(d for d in names if donor[d] == L.BIG)
    if how.pop("half", False):
        shares = {d: share * (mixed[d] > 0) for d in names}
    else:
        shares = dict.fromkeys(names, share)
    signs = mixed if how.pop("sign", False) else dict.fromkeys(names, 1)
    streams, records = {}, {}
    for i, d in enumerate(names):
        v, rng = D[d], np.random.default_rng([CELL, cell, number, i])
        top = cap or (D[donor[d]] if donor else v)["cap"]
        for _ in range(40):
            full, g, moved = played(rng, v, kind, D.get(donor.get(d)))
            t = L.moments(v, g) if len(g) >= 3 else []
            if len(t) >= 16:
                break
        else:
            continue
        t = L.cutdown(rng, t, top)
        null = L.copies(rng, v, g, moved, n, top)
        if null is not None:
            streams[d] = [(g, t), *null]
            records[d] = react(rng, v, full, shares[d], sign=signs[d], **how) if shares[d] else v["rec"]
    res = L.compare(D, models, streams, records, big)
    return [world, number, n, len(streams), sum(len(s[0][1]) for s in streams.values()), *[res[k]["places"][p] for k in res for p in PLACES]]


PLACES = ("main", "control", "second", "second_control")
HEAD = ["world", "trial", "copies", "dates", "moments", *[f"{k}_{p}" for k in ("all", "without") for p in PLACES]]


def table(path):
    """Shares of trials. Lead = the rule of the plan: main place at most 5% with and without the big date and below the control place."""
    rows, small = list(csv.DictReader(open(path))), lambda r, k: 20 * int(r[k]) <= int(r["copies"]) + 1
    print(f"{'world':30s} {'copies':>6s} {'tries':>5s} {'A':>5s} {'B':>5s} {'K':>5s} {'lead':>5s} {'A,B but not below K':>20s} | second: {'A':>5s} {'B':>5s} {'lead':>5s}")
    for w, n in dict.fromkeys((r["world"], r["copies"]) for r in rows):
        q = [r for r in rows if (r["world"], r["copies"]) == (w, n)]
        new = w.startswith("new")
        share = lambda f: f"{100 * sum(map(f, q)) / len(q):5.1f}"
        both = lambda r, s: small(r, f"all_{s}") and (new or small(r, f"without_{s}"))
        below = lambda r, s, c: int(r[f"all_{s}"]) < int(r[f"all_{c}"])
        print(f"{w:30s} {n:>6s} {len(q):5d}", share(lambda r: small(r, "all_main")), "    -" if new else share(lambda r: small(r, "without_main")),
              share(lambda r: small(r, "all_control")), share(lambda r: both(r, "main") and below(r, "main", "control")),
              f"{share(lambda r: both(r, 'main') and not below(r, 'main', 'control')):>20s} |        ", share(lambda r: small(r, "all_second")),
              "    -" if new else share(lambda r: small(r, "without_second")), share(lambda r: both(r, "second") and below(r, "second", "second_control")))


def test(D, models, n=99, seed=1):
    """Six worlds, every coda listed: nothing planted, 1 coda in 3 answered, 1 in 5, and again."""
    for world in range(1, 7):
        share, streams, records = (0, 1 / 3, .2)[(world - 1) % 3], {}, {}
        for d, v in D.items():
            rng = L.generator(seed, d, world)
            for _ in range(40):
                g, _, moved = played(rng, v, "listed")
                t = L.moments(v, g)
                if len(t) >= 16:
                    break
            else:
                continue
            t = L.cutdown(rng, t, v["cap"])
            null = L.copies(rng, v, g, moved, n)
            if null is not None:
                streams[d] = [(g, t), *null]
                records[d] = react(rng, v, g, share) if share else v["rec"]
        print(json.dumps(dict(world=world, planted=round(share, 3), copies=n, dates=len(streams), codas=sum(len(s[0][0]) for s in streams.values()),
                              moments=sum(len(s[0][1]) for s in streams.values()), copy_moments=sum(len(t) for s in streams.values() for _, t in s[1:]),
                              **{k: dict(scores=[round(x, 4) for x in v["scores"]], places=v["places"]) for k, v in L.compare(D, models, streams, records).items()})), flush=True)


def past(D, models):
    """Replace every sensor row after t-5, then every row from one second earlier: which inputs of the main score change?"""
    for d, v in D.items():
        rng, raw, fs = np.random.default_rng(1), v["raw"], float(v["raw"]["fs"])
        g, _ = L.shifted(rng, v, v["heard"], None)
        t = L.moments(v, g)
        for t in t[[0, len(t) // 2, -1]][:, None]:
            seen, model = [], models[v["tag"][:6]]
            for back in (5, 6):
                a = round(fs * (int(t[0]) - back)) + (back == 5)    # the depth at t-5 is the last thing the forecast may use
                new = {k: raw[k].copy() for k in ("p", "pitch", "roll", "head", "a")}
                for k in new:
                    new[k][a:] = rng.normal(size=new[k][a:].shape)
                new = M.seconds(dict(raw, **new))
                rec = dict(v["rec"], **{k: new[k] for k in ("p", "level", "up", "rate", "odba", "jerk", "roll")})
                x = [np.column_stack([F.columns(r, t, model["adb"]), L.movement(v, r, t, model)[2]]) for r in (v["rec"], rec)]
                seen.append(int((x[0] != x[1]).sum()))
            print(d, "t", int(t[0]), "inputs", x[0].shape[1], "changed by rows after t-5:", seen[0], "by rows after t-6:", seen[1], flush=True)
            if seen[0]:
                sys.exit("the forecast sees the last 5 seconds")


def main(a):
    if a[:1] == ["table"] and len(a) == 2:
        return table(a[1])
    if len(a) != (8 if a[:1] == ["trials"] else 4) or a[0] not in ("test", "past", "trials"):
        sys.exit(__doc__)
    D, models = L.setup(*a[1:3]), L.load_models(a[3])
    for v in D.values():
        v["raw"] = dict(np.load(pathlib.Path(a[2]) / "raw" / f"{v['tag']}.npz"))
    if a[0] == "trials":
        out = csv.writer(sys.stdout, lineterminator="\n")
        for i in range(int(a[5]), int(a[6]) + 1):
            row = trial(D, models, a[4], i, int(a[7]))
            out.writerow(row + [""] * (len(HEAD) - len(row)))
            sys.stdout.flush()
    else:
        {"test": test, "past": past}[a[0]](D, models)


if __name__ == "__main__":
    main(sys.argv[1:])
