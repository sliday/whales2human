"""Second program, no shared code: is the first call of a file more often longer than a call of the same file taken at random? Usage: check.py S782M_codas.csv S02_pacific.csv"""
import csv
import math
import sys


def run(path, unit, order, clicks, day):
    with open(path, encoding="utf-8", errors="replace") as f:
        rows = list(csv.DictReader(f))
    u = {}
    for r in rows:
        try:
            u.setdefault(tuple(r[k] for k in unit), []).append((float(r[order]), int(float(r[clicks])), r[day]))
        except ValueError:
            pass
    got = want = var = 0
    days = {}
    for v in u.values():
        v.sort(key=lambda x: x[0])
        c = [x[1] for x in v]
        if len(c) < 6:
            continue
        # chance that a call drawn at random beats, or is beaten by, another call of the file
        win = lambda i: sum((c[i] > b) - (c[i] < b) for j, b in enumerate(c) if j != i) / (len(c) - 1)
        w = [win(i) for i in range(len(c))]
        got += w[0]
        var += sum(x * x for x in w) / len(w)
        want += 1
        days.setdefault(v[0][2], []).append(w[0])
    z = got / math.sqrt(var)
    m = [sum(x) / len(x) for x in days.values()]
    up, down = sum(x > 0 for x in m), sum(x < 0 for x in m)
    p = sum(math.comb(up + down, k) for k in range(up, up + down + 1)) / 2 ** (up + down)
    return f"{want} units, first call longer less shorter than another call of the unit {100 * got / want:+.1f} points, z {z:+.2f}; dates above zero {up}, below {down}, one-sided sign test p {p:.4f}"


print("Mediterranean:", run(sys.argv[1], ("grpvar", "date", "file"), "codanum", "nclicks", "date"))
print("Pacific:", run(sys.argv[2], ("grpvar", "date"), "coda_number", "nclicks", "date"))
