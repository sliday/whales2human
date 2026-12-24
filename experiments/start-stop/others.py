"""One whale falls silent, another starts: the lead of start_stop.py tested on recorders it did not come from

    python3 others.py events NAME WORK [NAME WORK ...]     from the clicks of every recorder to others.csv.gz
    python3 others.py supply                               how many starts and stops there are, no times between them
    python3 others.py score                                the rules of others-plan.md
    python3 others.py plant                                the same score with added starts that follow a stop"""
import csv
import gzip
import json
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import start_stop as T

APART, STEEP = 30, 45           # degrees between two whales, and above the horizon: a whale passing overhead changes its direction fast
TESTS = (("stop", "start", APART), ("start", "stop", APART), ("start", "start", 0), ("stop", "stop", 0))


def recording(a):
    """The events of start_stop.py, each with the height of its whale above the horizon"""
    name, steps, n, out = T.recording(a)
    if n < 2 or not out:
        return name, steps, n, []
    d, u = T.lander.directions(np.load(a[0])["d"], a[1], 11.8)
    az, el = T.lander.azel(u, a[1]["up"])
    t = d[:, 0]
    return name, steps, n, [(i, c, kind, k, np.median(el[(abs(T.turn(az - c)) < 6) & (abs(t - k * T.BIN) < 60)])) for i, c, kind, k in out]


def events(args):
    arrays = json.loads((T.HERE / "others-array.json").read_text())
    with gzip.open(T.HERE / "others.csv.gz", "wt") as f, Pool(4) as p:
        f.write("recorder,recording,steps_of_5s,whales,events\n")
        for name, work in zip(args[::2], args[1::2]):
            cal = {k: np.array(v) for k, v in arrays[name].items()}
            for rec, steps, n, out in p.map(recording, [(q, cal) for q in sorted(Path(work).glob("clicks/*.npz"))], chunksize=20):
                if n > 1 and out:
                    f.write(f"{name},{rec},{steps},{n},{' '.join(f'{i}:{c:.0f}:{kind}:{k}:{h:.0f}' for i, c, kind, k, h in out)}\n")


def read():
    """Clusters are weeks at one place. Chance is worked out among recordings of one recorder and one length"""
    R = {}
    for r in csv.DictReader(gzip.open(T.HERE / "others.csv.gz", "rt")):
        d = re.search(r"(\d{4})(\d\d)(\d\d)T", r["recording"]).groups()
        week = r["recorder"][:3] + str(int(np.datetime64("-".join(d)).astype(int)) // 7)
        e = [(int(i), k, int(s), float(c)) for i, c, k, s, h in (x.split(":") for x in r["events"].split()) if float(h) < STEEP]
        R.setdefault((r["recorder"], round(int(r["steps_of_5s"]) / 10)), []).append((week, int(r["steps_of_5s"]), e))
    return R


def rows(R, a, b, apart):
    out, names = [], []
    for (name, _), Q in R.items():
        P = np.sort([p for _, _, e in Q for _, k, p, _ in e if k == b])
        if len(P) < 50:
            continue
        for week, _, e in Q:
            n = seen = chance = 0
            for i, k, p, g in e:
                if k == a:
                    n += 1
                    for j, l, q, h in e:
                        if l == b and i != j and abs(T.turn(g - h)) >= apart:
                            seen += (0 < q - p < T.MINUTE) + (0.5 if a == b else 1) * (q == p)
                            chance += (np.searchsorted(P, p + T.MINUTE) - np.searchsorted(P, p)) / len(P)
                            if a == b:
                                chance -= 0.5 * (np.searchsorted(P, p + 1) - np.searchsorted(P, p)) / len(P)
            out.append((seen, chance, n))
            names.append((name, week))
    return np.array(out), np.array(names)


def line(x, week, reps=4000):
    k = np.unique(week, return_inverse=True)[1]
    A, B, N = (np.bincount(k, x[:, c]) for c in range(3))
    g = np.random.default_rng(0).integers(0, len(A), (reps, len(A)))
    f = 100 * (A - B)[g].sum(1) / N[g].sum(1)
    return 100 * (A - B).sum() / N.sum(), np.percentile(f, [2.5, 97.5]), A.sum(), B.sum(), int(N.sum()), len(A)


def score():
    R = read()
    for v, (a, b, apart) in enumerate(TESTS):
        x, names = rows(R, a, b, apart)
        s, c, seen, chance, n, w = line(x, names[:, 1])
        print(f"{a}, then another whale's {b}{f', more than {apart} degrees apart' if apart else ''}: {s:+.1f} in 100  95% [{c[0]:+.1f}, {c[1]:+.1f}]  {seen:.0f} pairs, {chance:.0f} by chance, {n} {a}s, {w} weeks")
        if v == 0:
            print("    ->", "THE LEAD HOLDS" if c[0] > 0 else "NOT CONFIRMED")
            for name in dict.fromkeys(names[:, 0]):
                m = names[:, 0] == name
                if x[m, 1].sum() >= 20:
                    s, c, seen, chance, n, w = line(x[m], names[m, 1])
                    print(f"        {name:10s} {s:+.1f} [{c[0]:+.1f}, {c[1]:+.1f}]  {seen:.0f} pairs, {chance:.0f} by chance")
        elif v > 1:
            print("    ->", "INDEPENDENT, fewer than 3 in 100" if c[0] > -3 and c[1] < 3 else "open")


def supply():
    R, total = read(), {}
    for (name, _), Q in R.items():
        t = total.setdefault(name, [0, 0, 0])
        t[0] += len(Q)
        t[1] += sum(k == "start" for _, _, e in Q for _, k, _, _ in e)
        t[2] += sum(k == "stop" for _, _, e in Q for _, k, _, _ in e)
    for name, t in total.items():
        print(f"  {name:10s} {t[0]:5d} recordings with two whales or more, {t[1]:5d} starts, {t[2]:5d} stops")
    print("  all       ", *np.sum(list(total.values()), 0))


def plant():
    R = read()
    for share in (0.0, 0.01, 0.02, 0.03):
        r = []
        for seed in range(40):
            g, Q = np.random.default_rng(seed), {}
            for key, L in R.items():
                Q[key] = []
                for week, steps, e in L:
                    s = [k for _, k, _, _ in e]                                          # the starts are first thrown to other recordings' places
                    new = [x for x in e if x[1] == "stop"]
                    Q[key].append([week, steps, e, new])
                P = [p for _, _, e in L for _, k, p, _ in e if k == "start"]
                for q in Q[key]:
                    q[3] += [(i, k, int(g.choice(P)), c) for i, k, p, c in q[2] if k == "start"]
                    for i, k, p, c in q[2]:
                        t = p + int(g.integers(0, T.MINUTE))
                        if k == "stop" and g.random() < share and t < q[1] - T.MINUTE:
                            q[3].append((-1 - i, "start", t, c + 180))
                Q[key] = [(w, s, n) for w, s, _, n in Q[key]]
            x, names = rows(Q, "stop", "start", APART)
            s, c, *_ = line(x, names[:, 1], 1000)
            r.append((s, c[0] > 0))
        r = np.array(r)
        print(f"  {share:.0%} of the stops are followed by a start: {r[:, 0].mean():+.1f} in 100, found in {r[:, 1].mean():.0%} of trials")


if __name__ == "__main__":
    if sys.argv[1] == "events":
        events(sys.argv[2:])
    else:
        {"supply": supply, "score": score, "plant": plant}[sys.argv[1]]()
