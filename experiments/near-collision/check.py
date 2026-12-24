"""Second count of the frozen score, written from plan.md with its own code (same agent as score.py, so not independent).

python3 -I check.py clall.txt
Reads the file, clocks and filters anew. Shares no code with score.py or next_click.py. Prints totals only.
"""
import sys

import numpy as np

SKIP_AT = 16346.25
PAIRS = [("sw14_119a", "sw14_119b", 1870.17), ("sw15_061b", "sw15_061c", 3833.84), ("sw15_078a", "sw15_078b", 1224.22),
         ("sw15_078a", "early", 2466.84), ("sw15_078b", "early", 1242.62), ("late", "sw15_078d", 586.55),
         ("sw15_090a", "sw15_090b", 1449.72), ("sw15_091a", "sw15_091b", 2011.47), ("sw18_140a", "sw18_140b", 2093.46),
         ("sw19_241a", "sw19_241b", 4230.11), ("sw21_215a", "sw21_215b", 13570.05)]


def read(path):
    raw = {}
    for line in open(path).readlines()[1:]:
        _, t, tag, _ = line.split(" ")
        raw.setdefault(tag[1:-1], set()).add(float(t))
    trains = {}
    for tag, s in raw.items():
        if not any(tag in p for p in PAIRS) and tag != "sw15_078c":
            continue
        t = sorted(s)
        trains[tag] = np.array([x for i, x in enumerate(t)
                                if (i == 0 or x - t[i - 1] > .2) and (i == len(t) - 1 or t[i + 1] - x > .2)])
    c = trains.pop("sw15_078c")
    trains["early"], trains["late"] = c[c <= SKIP_AT], c[c > SKIP_AT]
    return trains


def shared(x, y):
    """Clicks of x in five whose four gaps y repeats to 2 ms, starting within 2.5 s."""
    out = set()
    for i in range(len(x) - 4):
        for j in range(np.searchsorted(y, x[i] - 2.5, "right"), np.searchsorted(y, x[i] + 2.5)):
            if j + 4 < len(y) and all(abs((x[i + q + 1] - x[i + q]) - (y[j + q + 1] - y[j + q])) < .002 for q in range(4)):
                out.update(x[i:i + 5])
    return out


def clear(t, bad):
    bad = np.array(sorted(bad))
    if not len(bad):
        return np.ones(len(t), bool)
    return np.array([np.abs(bad - x).min() >= 30 for x in t])


def heard(t, ok):
    rows = []
    for i in range(3, len(t) - 1):
        last = [t[i] - t[i - 1], t[i - 1] - t[i - 2], t[i - 2] - t[i - 3]]
        mid, nxt = sorted(last)[1], t[i + 1] - t[i]
        if .25 < mid < 1.5 and all(abs(g / mid - 1) < .3 for g in last) and nxt < 1.5 * mid and ok[i]:
            step, skip = nxt - last[0], (t[i + 1] - t[i - 1]) - (t[i - 1] - t[i - 3])
            rows.append((t[i], min(max(step, -.05), .05), min(max(skip, -.05), .05)))
    return np.array(rows)


def value(rows, sent, shift):
    """Minute by minute, a table of clicks by 10 ms delays, then neighbours joined."""
    top, own = np.zeros(2), np.zeros(2)
    minute = np.floor(rows[:, 0] / 60)
    for m in np.unique(minute):
        r = rows[minute == m]
        e = r[:, 1:] - r[:, 1:].mean(0)
        u = r[:, 0] - shift
        near = sent[(sent > u[0] - 3.1) & (sent < u[-1] + 1.1)]
        d = np.subtract.outer(u, near)
        i, j = np.nonzero((d > -1) & (d < 3))
        if not len(i):
            continue
        k = np.floor((d[i, j] + 1) / .01).astype(int).clip(0, 399)
        table = np.zeros((400, 2))
        square = np.zeros((400, 2))
        np.add.at(table, k, e[i])
        np.add.at(square, k, e[i] ** 2)
        a, b = table[1:] + table[:-1], square[1:] + square[:-1]
        top += (a ** 2 - b).sum(0)
        own += b.sum(0) ** 2
    return top / np.sqrt(own)


def main(path):
    trains = read(path)
    bad = {k: set() for k in trains}
    for a, b, o in PAIRS:
        for x, y, s in (a, b, o), (b, a, -o):
            hit = shared(trains[x], trains[y] + s)
            bad[x] |= hit
            bad[y] |= {h - s for h in hit}
    ok = {k: clear(t, bad[k]) for k, t in trains.items()}
    rows = {k: heard(t, ok[k]) for k, t in trains.items()}
    clocks = [0.] + [s * k for k in range(120, 1200, 10) for s in (1, -1)]
    days = {}
    for a, b, o in PAIRS:
        for x, y, s in (a, b, o), (b, a, -o):
            v = np.array([value(rows[x], trains[y][ok[y]], s + c) for c in clocks])
            z = (v - v[1:].mean(0)) / v[1:].std(0)
            days.setdefault(next(q for q in (a, b) if q.startswith("sw"))[:8], []).append(z)
    day = {k: np.mean(z, 0) for k, z in days.items()}
    for n, name in enumerate(("step", "skip")):
        s = np.mean([z[:, n] for z in day.values()], 0)
        print(f"{name}: score {s[0]:+.3f}, p {(1 + (s[1:] >= s[0]).sum()) / 217:.4f}; by date "
              + ", ".join(f"{k} {z[0, n]:+.2f}" for k, z in sorted(day.items())))


if __name__ == "__main__":
    main(sys.argv[1])
