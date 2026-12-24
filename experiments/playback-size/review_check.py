"""Reviewer's program for T-2663, written from plan.md, not from plays.py or check.py. It shares only tools/s06.py with them.
python3 -I review_check.py S19A.csv S120.csv S06_FOLDER...      About half a minute. Needs NumPy and SciPy."""
import csv
import itertools
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import s06  # noqa: E402

RUNS, STUDIES = 200, 2000
ON = {"106a": 9925, "114a": 3050, "119a": 697, "078b": 642, "091b": 5373}
rng = np.random.default_rng(2663)


def read(table, folders):
    tags = {}
    for r in csv.DictReader(open(table, encoding="utf-8")):
        if r["Focal"] == "":
            continue
        k = int(float(r["nClicks"]))
        tags.setdefault(r["Tag"][2:], []).append((float(r["TsTo"]), float(r["Focal"]) == 1, [float(r[f"ICI{i}"] or 0) for i in range(1, min(k, 40))],
                                                  r["Date"], r["TagOnTime"], r["Unit"]))
    days = {}
    for tag, rows in sorted(tags.items()):
        file = [f for d in folders for f in Path(d).glob(f"*_{tag}prh1*.mat")][0]
        m = s06.loadmat(str(file), variable_names=["p", "pitch", "head", "fs"])
        fs = int(round(float(np.ravel(m["fs"])[0])))
        n = np.size(m["p"]) // fs
        sec = lambda v: v[:n * fs].reshape(n, fs).mean(1)
        p, a, h = (np.nan_to_num(np.ravel(m[k]).astype(float)) for k in ("p", "pitch", "head"))
        depth = sec(p)
        xyz = np.c_[sec(np.cos(a) * np.cos(h)), sec(np.cos(a) * np.sin(h)), sec(np.sin(a))]
        # label every second by the number of times 50 m was reached before it: a stay is what is shallow under one label
        label = np.cumsum(depth >= 50)
        stay = []
        for v in np.unique(label[depth <= 10]):
            i = np.flatnonzero((label == v) & (depth <= 10))
            stay.append((i[0], i[-1], (depth[i[-1]:] >= 50).any()))
        hh = rows[0][4] or "10:00:00"
        zero = sum(int(x) * y for x, y in zip(hh.split(":"), (3600, 60, 1)))
        w = dict(tag=tag, zero=float(zero), n=n, depth=depth, xyz=np.vstack([np.zeros(3), np.cumsum(xyz, 0)]), stay=stay, on=ON.get(tag, 0), rows=rows,
                 own=np.array(sorted(r[0] for r in rows if r[1] and r[0] < n)), all=np.array(sorted(r[0] for r in rows)), family={"U": "F", "N": "F"}.get(rows[0][5], rows[0][5]))
        dd, mm, yy = rows[0][3].split("-")                     # the table writes some months in Hebrew
        mates = days.setdefault((yy, {"מרץ": 3, "מאי": 5}.get(mm) or int(mm), int(dd)), [])
        for b in mates:                                         # common clock from shared codas
            d = [x[0] - y[0] for x in b["rows"] for y in rows if len(x[2]) == len(y[2]) >= 3 and max(abs(u - v) for u, v in zip(x[2], y[2])) < .002]
            if len(d) >= 20:
                w["zero"] = b["zero"] + float(np.median(d))
        mates.append(w)
    return days


def plays(w, plan, heard):
    """Every play of one day: (what the whale does anyway: call, turn, dive; the turn with 60 degrees planted; early call?, slot)"""
    fits = np.zeros(w["n"], bool)
    leave = np.full(w["n"], 10 ** 9)
    for a, b, seen in w["stay"]:
        i = np.arange(a, b + 1)
        i = i[w["depth"][i] <= 10]
        fits[i] = i >= a + (0 if plan == "clock" else 120)
        leave[a:b + 1] = b if seen else 10 ** 9
    s = np.arange(w["n"])
    fits &= (s >= w["on"] + 3600) & (s < w["n"] - 180) & (s + w["zero"] < 17.5 * 3600)
    if plan == "quiet" and len(heard):
        j = np.searchsorted(heard, s, "right") - 1
        fits &= (j < 0) | (s - heard[np.maximum(j, 0)] >= 180)
    out, t = [], int(rng.integers(600)) if plan == "clock" else 0
    while len(out) < 16:
        if plan == "clock":                                     # every ten minutes, whale or no whale
            while t < w["n"] and not fits[t]:
                t += 600
            if t >= w["n"]:
                break
        go = np.flatnonzero(fits[t:])
        if not len(go):
            break
        t += go[0]
        u = t + (0 if plan == "clock" else int(rng.integers(0, 31)))
        if u >= w["n"] or not fits[u]:
            t = max(u, t + 1)
            continue
        m = lambda a, b: (w["xyz"][b] - w["xyz"][a]) / max(1e-9, np.linalg.norm(w["xyz"][b] - w["xyz"][a]))
        ang = lambda a, b: float(np.degrees(np.arccos(np.clip(a @ b, -1, 1))))
        before, after = m(u - 15, u), m(u + 10, u + 25)
        q = np.radians(60) * rng.choice([-1, 1]) * np.clip((17.5 - rng.uniform(2, 8)) / 5, 0, 1)
        turned = np.array([after[0] * np.cos(q) - after[1] * np.sin(q), after[0] * np.sin(q) + after[1] * np.cos(q), after[2]])
        out.append((float(((w["own"] > u) & (w["own"] <= u + 30)).any()), ang(before, after), float(leave[u] - u <= 120), ang(before, turned),
                    rng.lognormal(np.log(4), .6) <= 30, rng.lognormal(np.log(40), .6) <= 120))
        t = u + 600
    return out


def table(days, plan, anytag):
    """RUNS runs of each date"""
    got = []
    for d, ws in days.items():
        for _ in range(RUNS):
            w = ws[rng.integers(len(ws))]
            heard = np.sort(np.concatenate([x["all"] + x["zero"] - w["zero"] for x in ws])) if anytag else w["all"]
            got.append(plays(w, plan, heard))
    return got


def score(runs, answer, coda=0., noise=0., cap=8, tire=1., extra=0., listed=1., over=None, count=False):
    """Difference of the means of each day. listed: share of the whale's own codas, answers too, that end up in the table. over: a turn counts if above this."""
    D, N = np.zeros(len(runs)), np.zeros(len(runs))
    for r, day in enumerate(runs):
        side, away, done, heard, more = ([], []), 0, 0, 0, (2 * extra if rng.random() < .5 else 0)
        box = []
        for c, turn, dive, turned, ontime, ontime2 in day:
            box = box or [int(x) for x in rng.permutation(2)]
            kind = box.pop()
            if away:
                away -= 1
                continue
            if done == cap:
                break
            share = (coda, noise)[kind]
            yes = rng.random() < share * tire ** heard
            heard += share > 0
            if answer == "call":
                y = float(c or (yes and ontime and rng.random() < listed) or rng.random() < more)
            elif answer == "turn":
                y = turned if yes else turn
                y = y if over is None else float(y > over)
            else:
                y = float(dive or (yes and ontime2))
                away = 4 if yes and ontime2 else 0
            side[kind].append(y)
            done += 1
        D[r] = np.mean(side[0]) - np.mean(side[1]) if side[0] and side[1] else 0
        N[r] = done
    return (D, N.mean()) if count else D


SIGNS = {n: np.array(list(itertools.product((-1, 1), repeat=n))) for n in range(4, 10)}


def yes(x):
    n = x.shape[1]
    s = SIGNS[n] if n < 10 else np.vstack([np.ones(n), rng.choice([-1, 1], (999, n))])
    p = (np.abs(x @ s.T) >= np.abs(x.sum(1))[:, None] - 1e-9).mean(1)
    return np.where(p <= .05, np.sign(x.sum(1)), 0)


def found(D, n):
    return float((yes(D[rng.integers(0, len(D), (STUDIES, n))]) == 1).mean())


def false(D, n):
    return float((yes(D[rng.integers(0, len(D), (STUDIES, n))]) != 0).mean())


def need(D):
    good = 0
    for n in range(4, 81):
        good = good + 1 if found(D, n) >= .8 else 0
        if good == 2:
            return n - 1
    return ">80"


def main():
    days = read(sys.argv[1], sys.argv[3:])
    print(len(days), "dates", sum(map(len, days.values())), "tags", len({ws[0]["family"] for ws in days.values()}), "families")
    T = {(p, a): table(days, p, a) for p, a in (("quiet", False), ("quiet", True), ("soon", False), ("clock", False))}
    print("\nA. Without any sound: plays a day, own call in 30 s, turn over 45, leaves in 120 s")
    for (p, a), runs in T.items():
        v = np.array([x for d in runs for x in d])
        print(f"  {p}{', codas on every tag of the day' if a else ''}: {len(v) / len(runs):.1f}, {v[:, 0].mean():.1%}, {(v[:, 1] > 45).mean():.0%}, {v[:, 2].mean():.1%}")
    Q, Q2 = T["quiet", False], T["quiet", True]
    print("\nB. Days for 80%, one coda in three, no noise, every whole number of days tried: up to 8 plays, up to 6 plays; half of the codas, up to 6")
    for name, R in (("quiet, codas on the played tag only (as programmed)", Q), ("quiet, codas on any tag of the day (as the plan says)", Q2), ("soon", T["soon", False]), ("clock", T["clock", False])):
        print("  " + name + ":", "; ".join(f"{a} {need(score(R, a, .33))}, {need(score(R, a, .33, cap=6))}, {need(score(R, a, .5, cap=6))}" for a in ("call", "turn", "dive")))
    print("  quiet, five fresh tables, one in three:", "; ".join(f"{a} up to 8: {' '.join(str(need(score(R, a, .33))) for R in five)}, up to 6: {' '.join(str(need(score(R, a, .33, cap=6))) for R in five)}"
          for five in [[table(days, "quiet", False) for _ in range(5)]] for a in ("call", "turn", "dive")))
    print("\nC. False yes in 100 at 14 days, quiet, up to 6 plays: nobody, any sound 33%")
    for a in ("call", "turn", "dive"):
        print(f"  {a}: {100 * false(score(Q, a, cap=6), 14):.1f}, {100 * false(score(Q, a, .33, .33, cap=6), 14):.1f}")
    print("\nD. The recommended design (call, quiet, up to 6 plays, 14 days): found in 100 when one coda in three is answered on average, and days for 80%")
    zero = score(Q, "call", cap=6)
    base = score(Q, "call", .33, cap=6)
    print(f"  every family alike, all answers noticed (the page): {100 * found(base, 14):.0f}, {need(base)}")

    def mixed(A, B, n):
        x = np.where(rng.random((STUDIES, n)) < .5, A[rng.integers(0, len(A), (STUDIES, n))], B[rng.integers(0, len(B), (STUDIES, n))])
        return yes(x)
    A = score(Q, "call", .66, cap=6)
    ns = next(n for n in range(4, 81) if min((mixed(A, zero, k) == 1).mean() for k in (n, n + 1)) >= .8)
    print(f"  half of the families answer two in three, half never: {100 * (mixed(A, zero, 14) == 1).mean():.0f}, {ns}")
    for name, k in (("each sound cuts the next answer by 30%", dict(tire=.7)), ("own calls after 10% more plays", dict(extra=.1)), ("own calls after 20% more plays", dict(extra=.2)),
                    ("only 35% of answers get into a table like this one (share at 0 to 2 m, T-1653)", dict(listed=.35)), ("noise answered one in six", dict(noise=.165))):
        D = score(Q, "call", .33, cap=6, **k)
        print(f"  {name}: {100 * found(D, 14):.0f}, {need(D)}")
    print("\nE. Turns scored yes or no instead of by the mean angle, quiet, up to 6 plays: days at 33%, at 50%, false yes at 14 days")
    for cut in (None, 20, 30, 45):
        z = [score(Q, "turn", s, cap=6, over=cut) for s in (.33, .5, 0)]
        print(f"  {'mean angle (the plan)' if cut is None else f'over {cut} degrees'}: {need(z[0])}, {need(z[1])}, {100 * false(z[2], 14):.1f}")
    print("\nF. Different families met off Dominica in any three neighbouring years of the log")
    met = {}
    for r in csv.DictReader(open(sys.argv[2], encoding="utf-8")):
        met.setdefault(int(r["Date"][:4]), []).append({"F&U" if k in ("F", "U") else k for k, v in r.items() if k and k not in ("Date", "Male", "UNK", "NoUnit") and v not in ("", "0", "0.0")})
    f = {y: set().union(*v) for y, v in met.items()}
    three = {y: len(f[y] | f[y + 1] | f[y + 2]) for y in f if y + 1 in f and y + 2 in f}
    print("  ", three, "middle", np.median(list(three.values())))
    print("   one year with 14 or more:", [y for y in f if len(f[y]) >= 14])
    print("\nG. 14 days shared among fewer families. False yes about families in general when half prefer codas and half noises (33%), day as the case;")
    print("   and found in 100 if all families answer one coda in three alike, days of a family averaged first")
    P, M = base, score(Q, "call", 0, .33, cap=6)
    for F in (5, 7, 8, 10, 14):
        fam = np.arange(14) % F
        side = (rng.random((STUDIES, F)) < .5)[:, fam]
        i = rng.integers(0, len(P), (STUDIES, 14))
        x = np.where(side, P[i], M[i])
        y = np.stack([P[i][:, fam == g].mean(1) for g in range(F)], 1)
        print(f"   {F} families: {100 * (yes(x) != 0).mean():.1f}; {100 * (yes(y) == 1).mean():.0f}")


main()
