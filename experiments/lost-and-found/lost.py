"""Do tagged sperm whales that lost each other meet again more often than by accident?

  python3 -I lost.py counts  swss.csv GPS.csv ARGOS.csv   structure only, the answer stays hidden
  python3 -I lost.py test                                   made-up whales, no data needed
  python3 -I lost.py score   swss.csv GPS.csv ARGOS.csv   the score

Rules and constants are explained in plan.md. Standard library only.
"""
import bisect, collections, csv, datetime, itertools, math, random, sys

NEAR = 16.0         # km, within earshot of hunting clicks (Madsen et al. 2002)
FAR = 40.0          # km, beyond that range and beyond most position errors
JOINT = 2.5 / 24    # days, two positions count as one moment (same paper)
FOLLOW = 60.0       # days a lost pair is watched
GAP = 30.0          # days without a joint position: start afresh
STRICT = (4, 14.0)  # four joint days in a row beyond FAR over two weeks: errors of position seldom last that long
STEP, STEPS = 12, 7  # days: each whale's clock is moved by 0, 12, ... 72 days. 12 suits 3- and 4-day tag cycles


def day(text):
    text = text[:19].replace("T", " ")
    return datetime.datetime.strptime(text, "%Y-%m-%d %H:%M:%S").replace(
        tzinfo=datetime.timezone.utc).timestamp() / 86400


def load(swss, gps, argos):
    """{season: {whale: sorted [(day, lat, lon)]}}"""
    w = collections.defaultdict(set)
    for r in csv.DictReader(open(swss)):
        w[r["whale"]].add((day(r["time"]), float(r["lat"]), float(r["lon"])))
    for path in (gps, argos):
        for r in csv.DictReader(open(path)):
            if r["visible"] != "true" or r["manually-marked-outlier"] == "true" or not r["location-lat"]:
                continue
            if r["sensor-type"] == "argos-doppler-shift" and r["argos:lc"] not in ("1", "2", "3", "0"):
                continue
            w[r["individual-local-identifier"] + " " + r["timestamp"][:4]].add(
                (day(r["timestamp"]), float(r["location-lat"]), float(r["location-long"])))
    out = collections.defaultdict(dict)
    for k, v in w.items():
        v = sorted(v)
        out[datetime.datetime.fromtimestamp(v[0][0] * 86400, datetime.timezone.utc).year][k] = v
    return out


def km(a, b):
    p = math.pi / 180
    return 6371 * math.hypot((a[2] - b[2]) * p * math.cos((a[1] + b[1]) / 2 * p), (a[1] - b[1]) * p)


def joint(A, B, tb, s=0.0):
    """One distance per day: the two positions closest in time, at most 2.5 h apart. B's clock moved by s."""
    best = {}
    for a in A:
        t = a[0] - s
        i = bisect.bisect_left(tb, t - JOINT)
        while i < len(tb) and tb[i] <= t + JOINT:
            d = abs(tb[i] - t)
            k = math.floor(a[0])
            if k not in best or d < best[k][0]:
                best[k] = (d, a[0], km(a, B[i]))
            i += 1
    return [best[k][1:] for k in sorted(best)]


def story(obs, need=2, span=0.0):
    """A pair is lost after `need` joint days in a row beyond FAR that stretch over `span` days at least.
    Losses, meetings after a loss, joint days watched while lost, and (loss day, meeting day) list."""
    state, last, n_loss, n_meet, watched, log, t_loss = "new", None, 0, 0, 0, [], None
    far = []
    for t, d in obs:
        if last is not None and t - last > GAP:
            state, far = "new", []
        last = t
        if state == "lost":
            if t - t_loss > FOLLOW:
                state, far = "new", []
            else:
                watched += 1
                if d <= NEAR:
                    n_meet += 1
                    log.append((t_loss, t))
        if d <= NEAR:
            state, far = "together", []
        elif state == "together":
            far = far + [t] if d > FAR else []
            if len(far) >= need and t - far[0] >= span:
                state, t_loss = "lost", t
                n_loss += 1
    return n_loss, n_meet, watched, log


def pairs(data):
    for y in sorted(data):
        for a, b in itertools.combinations(sorted(data[y]), 2):
            yield y, a, b


def tables(data, need=2, span=0.0):
    """For every pair of one season and every clock difference: losses, meetings, joint days watched, log."""
    tb = {(y, k): [x[0] for x in v] for y in data for k, v in data[y].items()}
    return {(y, a, b): {d: story(joint(data[y][a], data[y][b], tb[y, b], d * STEP), need, span)
                        for d in range(1 - STEPS, STEPS)} for y, a, b in pairs(data)}


def total(rows):
    rows = list(rows)
    return tuple(sum(r[i] for r in rows) for i in range(3))


def draw(t, rng):
    """One chance: every whale gets its own clock. Pairs that keep the true difference are left out."""
    clock = {}
    for y, a, b in t:
        for k in ((y, a), (y, b)):
            if k not in clock:
                clock[k] = rng.randrange(STEPS)
    return total(r[clock[k[0], k[1]] - clock[k[0], k[2]]] for k, r in t.items()
                 if clock[k[0], k[1]] != clock[k[0], k[2]])


def verdict(data, draws=999, seed=1, keep=None, t=None):
    """Meetings per joint day watched, true clocks against moved clocks."""
    t = t or tables(data)
    if keep:
        t = {k: v for k, v in t.items() if keep(k)}
    rng = random.Random(seed)
    n, m, w = total(r[0] for r in t.values())
    rate = m / w if w else 0.0
    moved = [draw(t, rng) for _ in range(draws)]
    rates = sorted(b / c if c else 0.0 for _, b, c in moved)
    mean = sum(b for _, b, _ in moved) / max(1, sum(c for _, _, c in moved))
    p = (1 + sum(r >= rate for r in rates)) / (1 + draws)
    low = (1 + sum(r <= rate for r in rates)) / (1 + draws)
    return dict(loss=n, meet=m, watched=w, rate=rate, chance=mean, expected=mean * w,
                span=(rates[draws // 40] * w, rates[-1 - draws // 40] * w),
                ratio=rate / mean if mean else float("inf"), p=p, low=low, t=t)


def word(v, strict):
    """YES needs both: the main count and the count of losses that lasted two weeks or more."""
    if v["p"] <= .025:
        return "YES" if strict["p"] <= .05 else "YES, BUT ONLY SHORT LOSSES"
    if v["ratio"] <= 1.25 and v["expected"] >= 10:
        return "NO"
    return "UNDECIDED"


# ---------------------------------------------------------------- made-up whales

GROUP, SPREAD = 6, 60   # whales in a group, km between the homes of groups: set to resemble the archive

def made_up(rng, times, finds=0.0, jump=0.0, season=0.0, stays=False):
    """Whales on a 1,000 km slope. Groups of up to GROUP start together, and each whale leaves after about 12 days.
    finds: chance per day that a lost whale turns back and swims to its group.
    jump: share of positions thrown off by about 50 km. season: km of a shared yearly drift.
    stays: whales never leave (then every loss is an error of position)."""
    data = {}
    for y, whales in times.items():
        names = sorted(whales)
        rng.shuffle(names)
        out = {}
        for g in range(0, len(names), GROUP):
            grp = names[g:g + GROUP]
            t0 = min(whales[k][0] for k in grp)
            t1 = max(whales[k][-1] for k in grp)
            n = int(t1 - t0) + 3
            home = [rng.gauss(0, SPREAD), rng.gauss(0, 20)]

            def walk(start, vel=None):
                x = list(start); v = [rng.gauss(0, 18), rng.gauss(0, 6)]; path = []
                for i in range(n):
                    path.append(tuple(x))
                    v[0] = .7 * v[0] + rng.gauss(0, 13) - .03 * (x[0] - home[0])
                    v[1] = .7 * v[1] + rng.gauss(0, 5) - .15 * (x[1] - home[1])
                    x[0] += v[0]; x[1] += v[1]
                return path
            lead = walk(home)
            for k in grp:
                pos, mode, x, v = [], "with", None, [0.0, 0.0]
                for i in range(n):
                    if mode == "with":
                        x = [lead[i][0] + rng.gauss(0, 1.5), lead[i][1] + rng.gauss(0, 1.5)]
                        if not stays and rng.random() < 1 / 12:
                            mode, v = "alone", [rng.gauss(0, 18), rng.gauss(0, 6)]
                    elif mode == "alone":
                        v[0] = .7 * v[0] + rng.gauss(0, 13) - .03 * (x[0] - home[0])
                        v[1] = .7 * v[1] + rng.gauss(0, 5) - .15 * (x[1] - home[1])
                        x = [x[0] + v[0], x[1] + v[1]]
                        if rng.random() < finds and math.dist(x, lead[i]) > FAR:
                            mode = "back"
                    else:
                        d = math.dist(x, lead[i])
                        f = min(1.0, 70 / d) if d else 1.0
                        x = [x[0] + f * (lead[i][0] - x[0]), x[1] + f * (lead[i][1] - x[1])]
                        if f == 1.0:
                            mode = "with"
                    pos.append(tuple(x))
                fixes = []
                for t in whales[k]:
                    u = t - t0; i = int(u); f = u - i
                    e, s2 = pos[i][0] * (1 - f) + pos[i + 1][0] * f, pos[i][1] * (1 - f) + pos[i + 1][1] * f
                    e += season * math.sin(2 * math.pi * (t % 365) / 365)
                    far = rng.random() < jump
                    sd = 50 if far else 1.5
                    fixes.append((t, 28 + (s2 + rng.gauss(0, sd)) / 111.2,
                                  -90 + (e + rng.gauss(0, sd)) / 98.2))
                out[k] = fixes
        data[y] = out
    return data


def fake_times(rng):
    """Positions as in the archive: 51 whales with one or two every fourth day, 17 whales many times a day."""
    out = {}
    for y, n, life, step in ((2002, 18, 150, 4), (2003, 15, 170, 4), (2004, 6, 60, 4), (2005, 12, 110, 4),
                             (2011, 11, 30, 1), (2013, 6, 15, 1)):
        base = (y - 1970) * 365.25 // 1 + 180
        whales = {}
        for i in range(n):
            t, end, v = base + rng.random() * 8, 0, []
            end = t + max(10, rng.expovariate(1 / life))
            phase = rng.choice((0, 0, 0, 1, 2)) if step == 4 else 0
            c = math.floor(t)
            v.append(t)
            while c < end:
                if step == 1 or (c - base) % 4 == phase:
                    for h in (3.5, 6.2, 14.5, 17.3):
                        if rng.random() < (.45 if step == 4 else .8):
                            v.append(c + h / 24 + rng.gauss(0, .02))
                c += 1
            whales["w%02d" % i] = sorted(v)
        out[y] = whales
    return out


def bench(name, n, seed, **kw):
    rng = random.Random(seed)
    only = 0
    c = collections.Counter(); ratios = []; loss = []; meet = []; watch = []; exp = []
    for _ in range(n):
        data = made_up(rng, fake_times(rng), **kw)
        v, st = verdict(data, 199), verdict(data, 199, t=tables(data, *STRICT))
        c[word(v, st)] += 1; only += st["p"] <= .05; ratios.append(v["ratio"]); loss.append(v["loss"]); meet.append(v["meet"])
        watch.append(v["watched"]); exp.append(v["expected"])
    q = sorted(ratios)
    print(f"{name:58s} yes {c['YES']/n:4.0%}  no {c['NO']/n:4.0%}  undecided {c['UNDECIDED']/n:4.0%}  short only {c['YES, BUT ONLY SHORT LOSSES']/n:4.0%}  strict alone {only/n:4.0%}  "
          f"losses {sorted(loss)[n//2]:4d}  days {sorted(watch)[n//2]:4d}  by accident {sorted(exp)[n//2]:4.1f}  meetings {sorted(meet)[n//2]:3d}  ratio {q[n//2]:.2f} ({q[n//20]:.2f} to {q[-1-n//20]:.2f})",
          flush=True)


CASES = [("whales that lost each other meet by accident only", {}),
         ("1 in 50 days a lost whale turns back to its group", dict(finds=.02)),
         ("1 in 20 days", dict(finds=.05)),
         ("1 in 10 days", dict(finds=.1)),
         ("artefact: 5% of positions wrong by 50 km, groups break", dict(jump=.05)),
         ("artefact: the same, but groups never break", dict(jump=.05, stays=True)),
         ("artefact: 15% of positions wrong, groups never break", dict(jump=.15, stays=True)),
         ("artefact: all share a yearly drift of 200 km", dict(season=200))]

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "test":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 100
        for i, (name, kw) in enumerate(CASES):
            if len(sys.argv) < 4 or i in map(int, sys.argv[3].split(",")):
                bench(name, n, 100 + i, **kw)
        sys.exit()
    data = load(*sys.argv[2:5])
    t = tables(data)
    if mode == "counts":
        for y in sorted(data):
            print(y, "whales", len(data[y]), "positions", sum(map(len, data[y].values())),
                  "pairs with a loss", sum(k[0] == y and r[0][0] > 0 for k, r in t.items()))
        rng = random.Random(1)
        moved = [draw(t, rng) for _ in range(999)]
        print("moved clocks, mean of 999: losses %.1f, meetings %.1f, joint days watched %.1f" % tuple(
            sum(m[i] for m in moved) / len(moved) for i in range(3)))
    if mode == "score":
        v = verdict(data, t=t)
        print(f"losses {v['loss']}  meetings {v['meet']}  joint days watched {v['watched']}")
        print("expected by accident %.1f (%.1f to %.1f)" % (v["expected"], *v["span"]),
              f" ratio {v['ratio']:.2f}  p more {v['p']:.3f}  p fewer {v['low']:.3f}")
        st = verdict(data, t=tables(data, *STRICT))
        print(f"lasting losses {st['loss']}  meetings {st['meet']}  watched {st['watched']}",
              "expected by accident %.1f (%.1f to %.1f)" % (st["expected"], *st["span"]), f" p more {st['p']:.3f}")
        print("VERDICT", word(v, st))
        print("\nplanned variants, none decides")

        def line(name, x):
            print(f"{name:44s} losses {x['loss']:3d}  watched {x['watched']:4d}  meetings {x['meet']:3d}  "
                  "by accident %5.1f (%.1f to %.1f)" % (x["expected"], *x["span"]), f" p more {x['p']:.3f}")
        for y in sorted(data):
            line(f"season {y}", verdict(data, t=t, keep=lambda k: k[0] == y))
        for name, value in (("NEAR", 8.3), ("FAR", 60.0), ("FAR", 80.0), ("JOINT", 4 / 24), ("FOLLOW", 30.0), ("FOLLOW", 120.0)):
            old = globals()[name]
            globals()[name] = value
            line(f"{name} {value * 24 if name == 'JOINT' else value:g} instead of {old * 24 if name == 'JOINT' else old:g}", verdict(data))
            globals()[name] = old
        print("\nevery pair with a loss; days from loss to meeting")
        for k, r in t.items():
            r = r[0]
            if r[0]:
                print(*k, "losses", r[0], "meetings", r[1], "watched", r[2],
                      " ".join(f"{b - a:.0f}d" for a, b in r[3]))
