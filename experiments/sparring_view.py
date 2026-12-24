"""T02 #2548. Forecast a manual image coordinate at a later click."""
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean

# Session, then manual tracks in Ali, Daren order.
PAIRS = {3: (81356, 3, 4), 8: (85452, 8, 9), 4: (81356, 6, 5), 9: (85452, 11, 10)}


def read(root):
    optical, marks = defaultdict(list), defaultdict(list)
    for line in Path(__file__).with_name("sparring-view.sha256").read_text().splitlines():
        digest, file = line.split()
        path = root/file
        if sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Check {file}")
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
        print(file, len(rows))
        for n, r in enumerate(rows, 2):
            s = int(r["session_id"])
            if "T_H0_clust" in r:
                optical[s, F(r["T_H0_clust"])].append(r)
            elif r["track"]:
                marks[s, r["scene_id"], F(r["track"])].append((F(r["T_H0"]), n))

    data = {}
    for scene, (s, ali, daren) in PAIRS.items():
        for name, track in (("Ali", ali), ("Daren", daren)):
            series = []
            for t, _ in sorted(marks[s, f"scene{scene}", track]):
                matches = optical[s, t]
                x = None
                if len(matches) == 1:
                    r = matches[0]
                    if (r["scene_id"] == f"scene{scene}" and r["track"] and F(r["track"]) == track
                            and r["optical_subset"] == "1" and r["final_ID"] == name
                            and abs(F(r["T_H0_loc"])-t) <= F(1, 1000)):
                        u = F(r["ref_anat_x_fov"])
                        if abs(u) <= 59:
                            x = u
                series.append((t, x))
            data[scene, name] = series
    return data


def past(series, t, lo=250, hi=750):
    for k in range(len(series)-1, -1, -1):
        s, x = series[k]
        if x is not None and lo <= (t-s)*1000 <= hi:
            return k


def pace(series, j):
    if j < 6:
        return None
    t = [s for s, _ in series[j-6:j+1]]
    if all(50 <= (b-a)*1000 <= 600 for a, b in zip(t, t[1:])):
        q = 1-(t[6]-t[3])/(t[3]-t[0])
        return min(F(1, 4), max(-F(1, 4), q))


def forecast(a, b, j):
    t, x = b[j]
    if x is None:
        return "no B position"
    k = past(b, t)
    if k is None:
        return "no earlier B"
    i = past(a, t, 100, 600)
    if i is None:
        return "no A position"
    u, z = a[i]
    h = past(a, u)
    if h is None:
        return "no earlier A"
    r = pace(b, j)
    if r is None:
        return "B intervals"
    q = pace(a, i)
    if q is None:
        return "A intervals"
    vb = (x-b[k][1])/(t-b[k][0])
    va = (z-a[h][1])/(u-a[h][0])
    d = z+(t-u)*va-x
    m = x+vb/4
    return i, x, m, d, r, q


def errors(pred, target, shifts):
    _, x, m, d, r, q = pred
    c = m+d/8
    def error(p):
        return abs(target-p)
    base = [error(p) for p in (x, m, c, c+q*d/2, c-q*d/2, c+r*d/2)]
    return base+[mean(error(c+v*d/2) for v in shifts) if shifts else None]


def score(a, b):
    lost, missing, done = Counter(), Counter(), []
    intervening = 0
    for j, (t, _) in enumerate(b):
        p = forecast(a, b, j)
        assert p == forecast([row for row in a if row[0] <= t], b[:j+1], j)
        if isinstance(p, str):
            lost[p] += 1
            continue
        targets = [(abs(1000*(u-t)-500), h) for h, (u, y) in enumerate(b)
                   if y is not None and 350 <= (u-t)*1000 <= 650]
        if not targets:
            missing[(p[-1] > 0)-(p[-1] < 0)] += 1
            continue
        h = min(targets)[1]
        intervening += sum(t < u < b[h][0] for u, _ in b[j+1:h])
        done.append((j, h, p))
    assert len(done)+sum(lost.values())+sum(missing.values()) == len(b)
    print("marks", len(b), dict(lost), "missing by sign", dict(missing),
          "intervening marks", intervening)
    rows = []
    last = None
    for n, (j, h, p) in enumerate(done):
        i, x, m, d, _, q = p
        take = last is None or b[j][0] > last
        if take:
            last = b[h][0]
        shifts = [r[-1] for k, (_, _, r) in enumerate(done) if k != n]
        err = errors(p, b[h][1], shifts)
        rows.append((err, take, (m-x)*d <= 0, q, j+1, i+1, h+1))
    return rows


def report(name, rows):
    if not rows:
        print(name, 0)
        return
    averages = [None if None in col else mean(col) for col in zip(*(r[0] for r in rows))]
    print(name, len(rows), [None if v is None else round(float(v), 6) for v in averages])
    return averages


def influence(parts):
    rows = [(s, b, r) for (s, b), records in parts.items() for r in records]
    report("pooled", [r for _, _, r in rows])
    balanced = [([mean(col) for col in zip(*(r[0] for r in group))],) for group in parts.values()]
    report("equal recipients", balanced)
    for role in ("A", "target"):
        marks = [(s, b, r[6]) if role == "target" else
                 (s, "Daren" if b == "Ali" else "Ali", r[5]) for s, b, r in rows]
        freq = Counter(marks)
        changes = []
        for mark in freq:
            by_scene = [[r[0] for key, (s, _, r) in zip(marks, rows) if key != mark and s == scene]
                        for scene in (3, 8)]
            if all(by_scene):
                context, hold = [mean(mean(v[k]-v[3] for v in group) for group in by_scene)
                                 for k in (2, 0)]
                changes.append((context, mark, hold))
        if len(changes) < len(freq):
            print(role, "inconclusive")
            continue
        print(role, "distinct max uses", len(freq), max(freq.values()), "worst", min(changes)[1])
        for k in (0, 2):
            values = [float(v[k]) for v in changes]
            print("context" if k == 0 else "hold", min(values), max(values))


def main(data):
    print("MAE degrees, hold motion context with-A reverse with-B rotation")
    cases, scores, support, parts = [], {}, {}, {}
    for scene in PAIRS:
        rows, sizes = [], []
        for name, other in (("Ali", "Daren"), ("Daren", "Ali")):
            part = score(data[scene, other], data[scene, name])
            report((scene, name), part)
            sizes.append(len(part))
            rows.extend(part)
            if scene in (3, 8):
                parts[scene, name] = part
                cases.extend((r[0][2]-r[0][3], scene, name, r[4:], r[0][2:4]) for r in part)
        signs = Counter((q > 0)-(q < 0) for _, _, _, q, *_ in rows)
        print("A signs", dict(signs))
        support[scene] = len(rows) >= 10 and min(sizes) >= 2 and signs[-1] and signs[1]
        scores[scene] = [report(scene, rows), report("disjoint", [r for r in rows if r[1]]),
                         report("not approaching", [r for r in rows if r[2]])]
    if cases:
        _, s, name, ranks, err = min(cases)
        print("worst scene recipient B-A-target ranks C and with-A", s, name, ranks, *map(float, err))
    for left, right in ((3, 8), (4, 9)):
        for k, label in enumerate(("all", "disjoint", "not approaching")):
            pair = [scores[s][k] for s in (left, right)]
            if None in pair:
                print(left, right, label, "inconclusive")
            else:
                report((left, right, label, "equal scenes"), [(v,) for v in pair])
    a, b = scores[3], scores[8]
    if not (support[3] and support[8]):
        return "inconclusive"
    influence(parts)
    values = [mean(col) for col in zip(a[0], b[0])]
    if (min(values[:3])-values[3] < F(1, 4) or values[3] >= min(values[4:])
            or any(r[0][3] >= r[0][2] for r in (a, b))):
        return "failed"
    if None in a or None in b or any(a[k][3]+b[k][3] >= a[k][2]+b[k][2] for k in (1, 2)):
        return "withhold"
    return "held here"


if __name__ == "__main__":
    print("primary", main(read(Path(sys.argv[1]))))
