"""Second program for the decision cells, written from plan.md without code from plays.py. Plan quiet, one tag, coda against noise.
python3 -I check.py CODAS.csv DIR...   Whole numbers of days instead of steps. One play at a time, plain loops."""
import collections
import csv
import datetime
import math
import random
import statistics
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import s06  # noqa: E402

ON = {"sw106a": 9925, "sw114a": 3050, "sw119a": 697, "sw078b": 642, "sw091b": 5373}
RUNS, STUDIES = 150, 1500


def read(table, folders):
    rows = collections.defaultdict(list)
    for r in csv.DictReader(open(table, encoding="utf-8")):
        if r["Focal"] != "":
            rows[r["Tag"]].append(r)
    days = collections.defaultdict(list)
    for tag, rs in rows.items():
        path = next(f for d in folders for f in Path(d).glob(f"sw??_{tag[2:]}prh*.mat"))
        m = s06.loadmat(str(path), variable_names=["p", "pitch", "head", "fs"])
        fs = float(np.ravel(m["fs"])[0])
        at = np.arange(int(np.size(m["p"]) / fs) * 5) * fs / 5            # five values a second, then their mean
        take = np.minimum(at.astype(int), np.size(m["p"]) - 1)
        p, a, h = (np.nan_to_num(np.ravel(m[k]).astype(float))[take].reshape(-1, 5) for k in ("p", "pitch", "head"))
        depth = p.mean(1)
        way = np.stack([(np.cos(a) * np.cos(h)).mean(1), (np.cos(a) * np.sin(h)).mean(1), np.sin(a).mean(1)], 1)
        hms = rs[0]["TagOnTime"] or "10:00:00"
        t = datetime.datetime.strptime(hms, "%H:%M:%S")
        # stays, read backwards from the first deep second after them
        stay, end, was_deep_after = np.zeros(len(depth), int) - 1, {}, None
        s, n = 0, len(depth)
        while s < n:
            if depth[s] <= 10:
                first = last = s
                while s < n and depth[s] < 50:
                    if depth[s] <= 10:
                        last = s
                    s += 1
                stay[first:last + 1] = first
                end[first] = last if s < n else 10**9
            else:
                s += 1
        day = rs[0]["Date"].split("-")
        key = day[2], {"מרץ": 3, "מאי": 5}.get(day[1]) or int(day[1]), day[0]
        days[key].append(dict(tag=tag, zero=t.hour * 3600 + t.minute * 60 + t.second, depth=depth, way=way, stay=stay, end=end, on=ON.get(tag, 0),
                              own=sorted(float(r["TsTo"]) for r in rs if float(r["Focal"]) == 1 and float(r["TsTo"]) < n), all=sorted(float(r["TsTo"]) for r in rs)))
    return days


def between(v, a, b):
    return any(a < x <= b for x in v)


def turn(w, s, extra=0.):
    a, b = w["way"][s - 15:s].mean(0), w["way"][s + 10:s + 25].mean(0)
    c, d = math.cos(extra), math.sin(extra)
    b = np.array([c * b[0] - d * b[1], d * b[0] + c * b[1], b[2]])
    return math.degrees(math.acos(max(-1, min(1, float(a @ b) / max(1e-9, float(np.linalg.norm(a) * np.linalg.norm(b)))))))


def one_day(w, answer, share, noise, cap, rnd):
    """One day with one tagged whale: the difference of the two means, or None"""
    n = len(w["depth"])
    s, stop = w["on"] + 3600, min(n - 180, int(17.5 * 3600 - w["zero"]))
    got, box, away, count = {"coda": [], "noise": []}, [], 0, 0

    def fits(s):
        return s < stop and w["depth"][s] <= 10 and w["stay"][s] >= 0 and s - w["stay"][s] >= 120 and not between(w["all"], s - 180, s)
    while s < stop and count < cap:
        if not fits(s):
            s += 1
            continue
        s += rnd.randint(0, 30)
        if not fits(s):
            continue
        if not box:
            box = ["coda", "noise"]
            rnd.shuffle(box)
        kind = box.pop()
        if away:
            away -= 1
            s += 600
            continue
        yes = rnd.random() < (share if kind == "coda" else noise)
        if answer == "call":
            y = between(w["own"], s, s + 30) or (yes and rnd.lognormvariate(math.log(4), .6) <= 30)
        elif answer == "turn":
            y = turn(w, s, math.radians(60) * rnd.choice([-1, 1]) if yes else 0.)
        else:
            left = yes and rnd.lognormvariate(math.log(40), .6) <= 120
            y = left or w["end"][w["stay"][s]] - s <= 120
            away = 4 if left else 0
        got[kind].append(float(y))
        count += 1
        s += 600
    return statistics.mean(got["coda"]) - statistics.mean(got["noise"]) if got["coda"] and got["noise"] else None


def found(pool, n, gen, both=False):
    x = pool[gen.integers(0, len(pool), (STUDIES, n))]
    flips = gen.integers(0, 2, (799, n)) * 2 - 1
    p = (1 + (abs(x @ flips.T) >= abs(x.sum(1))[:, None] - 1e-9).sum(1)) / 800
    return float(np.mean((p <= .05) & (True if both else x.sum(1) > 0)))


def main():
    days = read(sys.argv[1], sys.argv[2:])
    rnd, gen = random.Random(4), np.random.default_rng(4)
    print(len(days), "dates,", sum(map(len, days.values())), "tags")
    print("answer, limit | false yes at 14 days: nobody, any sound 33% | days needed 33%, 50%")
    for answer in ("call", "turn", "dive"):
        for cap in (6, 8):
            pool = lambda a, b: np.array([one_day(rnd.choice(ws), answer, a, b, cap, rnd) or 0. for ws in days.values() for _ in range(RUNS)])
            false = [found(pool(q, q), 14, gen, True) for q in (0, .33)]
            need = []
            for q in (.33, .5):
                x = pool(q, 0)
                need.append(next((n for n in range(6, 61) if min(found(x, k, gen) for k in (n, n + 1)) >= .8), "over 60"))
            print(f"{answer}, {cap} | {100 * false[0]:.1f}, {100 * false[1]:.1f} | {need[0]}, {need[1]}", flush=True)


main()
