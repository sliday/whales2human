import argparse
import csv
import hashlib
import math
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import combinations, product
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1] / "adeon"
PINS = {
    "vertical-forecasts": "2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003",
    "test-files": "ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e",
    "heading-pairs": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
    "heading-windows": "e9d147c5c6b8e99d53247976b3c9cad66540e035f504f61ec2f83acab3ee814f",
    "vertical-minutes": "329478cc4f76296885aff414c4cf6d55b6eb172a6563cec455a87f876c177d93",
}
FOCUS = {"20200503", "20200607"}


def source(name):
    path = ROOT / (name + ".csv")
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(name)
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def fmt(*values):
    return " ".join(f"{v:.8f}" for v in values)


def direction(row):
    d, a, v, u, w, y = map(D, (row[k] for k in (
        "depth_m", "neighbours_depth_m", "last_rate", "rate_before", "neighbours_rate", "next_rate")))
    gap = d - a
    x, z = d/500, min(d, D(300))/300
    h = (290 + 332*v + 189*u - 125*x - 87*z - 66*x*x)/1000
    base = (215 + 323*v + 187*u - 35*x - 69*z - 83*x*x - 128*gap/500)/1000
    c = base + w/100
    outward = abs(w)/8 if gap > 0 else -abs(w)/8
    f = c + w/8 + outward
    return dict(v=v, u=u, gap=gap, w=w, go=int(gap*w > 0), y=y, error=y-c,
                H=h, C=c, F=f, U=c+w/8, M=c+w/8-outward, D=base+outward,
                Q=c+w/4, gain=(f-c)*(2*y-f-c))


def reconstruct(rows):
    sites = Counter((Path(r["file"]).name, r["file"].split("/")[0]) for r in source("test-files"))
    groups = defaultdict(list)
    own, near = {}, {}
    for i, r in rows.items():
        f = r["recording"]
        assert sites[f, r["station_day"][:3]] == 1 and f[8:16] == r["station_day"][3:]
        groups[f, int(r["second"])].append(i)
        own[i] = D(r["depth_m"]), D(r["last_rate"])
        near[i] = D(r["neighbours_depth_m"]), D(r["neighbours_rate"])
    edges = [(i, j) for group in groups.values() for i, j in combinations(group, 2)
             if own[i] == near[j] and own[j] == near[i] and rows[i]["whale"] != rows[j]["whale"]]
    degree = Counter(i for edge in edges for i in edge)
    return [(i, j) for i, j in edges if degree[i] == degree[j] == 1 and own[i][0] != own[j][0]]


def verify(path, rows, pairs, values):
    expected = {(i, j) for a, b in pairs for i, j in ((a, b), (b, a))}
    largest = D(0)
    with path.open(newline="") as f:
        for record in csv.DictReader(f):
            i, j = int(record["B"]), int(record["A"])
            expected.remove((i, j))
            r = rows[i]
            assert (record["day"], record["file"], record["sec"]) == (
                r["station_day"][3:], r["recording"], r["second"])
            for k in "v u gap w go y error H C F U M gain".split():
                largest = max(largest, abs(D(record[k])-values[i][k]))
    assert not expected and largest < D("1e-12")
    print("verified directions, max discrepancy", 2*len(pairs), largest)


def average_days(items):
    days = defaultdict(list)
    for date, value in items:
        days[date].append(value)
    return mean(mean(v) for v in days.values())


def losses(a, b):
    result = {}
    for k in "HCFUMDQ":
        common = (a[k]+b[k]-a["y"]-b["y"])/2
        diff = (a[k]-b[k]-a["y"]+b["y"])/2
        total = ((a[k]-a["y"])**2+(b[k]-b["y"])**2)/2
        assert abs(common**2+diff**2-total) < D("1e-22")
        result[k], result[k+"_rel"] = total, diff**2
    return result


def compare(rows, pairs, values):
    day = {i: r["station_day"][3:] for i, r in rows.items()}
    daily = defaultdict(list)
    for i, j in pairs:
        daily[day[i]].append(losses(values[i], values[j]))
    scores = {d: {k: mean(v[k] for v in group) for k in group[0]} for d, group in daily.items()}
    for suffix in ("", "_rel"):
        print("loss"+suffix, "HCFUMDQ", fmt(*(mean(v[k+suffix] for v in scores.values()) for k in "HCFUMDQ")))
    choices = [(s["F"], s["M"]) for s in scores.values()]
    target = mean(s["F"] for s in scores.values())
    print("swap tail", sum(mean(c) <= target+D("1e-12") for c in product(*choices)))
    drops = {drop: mean(v["C"]-v["F"] for d, v in scores.items() if d not in drop)
             for drop in combinations(sorted(scores), 2)}
    print("delete two", len(drops), sum(v <= 0 for v in drops.values()), min(drops, key=drops.get),
          fmt(min(drops.values()), max(drops.values())))
    selected = {i for p in pairs for i in p}
    rest = [i for i in rows if i not in selected and i in values]
    print("other rows, dates, gain", len(rest), len({day[i] for i in rest}),
          fmt(average_days((day[i], values[i]["gain"]) for i in rest)))
    print("equal pairs", fmt(mean(values[i]["gain"] for i in selected)))
    for omitted in (set(), FOCUS):
        ids = sorted(i for i in selected if day[i] not in omitted)
        def avg(fn):
            return average_days((day[i], fn(values[i])) for i in ids)
        a = avg(lambda r: 2*r["error"]*r["w"]*r["go"])
        b = avg(lambda r: r["w"]**2*r["go"])
        step = min(1, max(0, a/(2*b)))
        print("pairs, C F, linear square optimum maximum", len(ids)//2,
              fmt(avg(lambda r: r["error"]**2), avg(lambda r: (r["y"]-r["F"])**2),
                  a, b, step, a*step-b*step**2))
        print("C H U C_rel U_rel vs F", fmt(*(mean(v[k]-v["F"+k[1:]]
              for d, v in scores.items() if d not in omitted) for k in ("C", "H", "U", "C_rel", "U_rel"))))


def index(table, key):
    rows = source(table)
    result = {(r["recording"], r["whale"], int(r[key])): r for r in rows}
    assert len(result) == len(rows)
    return result


def alternative(rows, pairs, values):
    certified = {(r["recording"], frozenset((r["whale_a"], r["whale_b"]))) for r in source("heading-pairs")}
    windows = index("heading-windows", "window")
    minutes = index("vertical-minutes", "minute")
    for table, size, jump in ((minutes, 60, 1), (windows, 30, 3)):
        checks = []
        for i, j in pairs:
            f, t = rows[i]["recording"], int(rows[i]["second"])
            day = rows[i]["station_day"][3:]
            ids = [rows[k]["whale"] for k in (i, j)]
            assert (f, frozenset(ids)) in certified
            if day in FOCUS and size == 30:
                prior = [windows.get((f, w, t//30-1)) for w in ids]
                if all(prior):
                    r, s = [float(p["range"]) for p in prior]
                    angle = float(prior[0]["bearing"])-float(prior[1]["bearing"])
                    print("horizontal metres", i, j, round(math.sqrt(r*r+s*s-2*r*s*math.cos(angle))))
                else:
                    print("no horizontal estimate", i, j)
            endpoints = [(f, w, t//size+offset) for w in ids for offset in (0, jump)]
            if not all(key in table for key in endpoints):
                if day in FOCUS:
                    print("missing", size, i, j)
                continue
            depths = [D(table[key]["depth"]) for key in endpoints]
            rates = [(depths[k+1]-depths[k])/(size*jump) for k in (0, 2)]
            old = mean(values[k]["gain"] for k in (i, j))
            new = mean((values[k]["C"]-y)**2-(values[k]["F"]-y)**2 for k, y in zip((i, j), rates))
            checks.append((day, old, new))
            if day in FOCUS:
                print("seconds, lines, rates, gains", size, i, j, fmt(*rates, old, new))
        print("seconds, pairs, dates, original, alternate", size, len(checks), len({c[0] for c in checks}),
              fmt(*(average_days((c[0], c[k]) for c in checks) for k in (1, 2))))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    rows = dict(enumerate(source("vertical-forecasts"), 2))
    pairs = reconstruct(rows)
    values = {i: direction(r) for i, r in rows.items() if D(r["depth_m"]) != D(r["neighbours_depth_m"])}
    verify(args.rows, rows, pairs, values)
    compare(rows, pairs, values)
    alternative(rows, pairs, values)


if __name__ == "__main__":
    main()
