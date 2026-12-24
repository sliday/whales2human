import argparse
import csv
import hashlib
import itertools
import math
import random
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import fmean

SOURCE = Path(__file__).resolve().parents[1] / "adeon"
PINS = {
    "season-dives": "eb491f956eee8dcbdaaa1a94429d2b60926bd0796557384926c95cad6ae99df8",
    "season-files": "45f06b655841253882d47c0efbb6ab65ad8ced90699f3ea620237b3ebb818cda",
    "season-pairs": "3cd95b5064347bed11f4fcf9c7438d0b5420ecd4bd12ed7f4a194430b5afb1f0",
    "vertical-forecasts": "2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003",
    "test-files": "ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e",
    "heading-pairs": "3f813fd2ca99ec8a6b8b51ea6d26f0ac3798aaf2a638c1e89e55c101c33c205d",
}
MODELS = "HCFPD"


def read(key):
    path = SOURCE / (key + ".csv")
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[key]:
        raise ValueError(f"Check {path.name}")
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def groups(rows, key):
    result = defaultdict(list)
    for row in rows:
        result[key(row)].append(row)
    return result


def verify_files(rows, manifest, early):
    names = Counter((r["file"].split("/")[0], Path(r["file"]).name) for r in manifest)
    for row in rows.values():
        f = row["recording"]
        station = row["station_day"][:3]
        recorder, stamp, ext = f.split(".")
        assert row["station_day"] == station+stamp[:8]
        expected = [f"{recorder}.{n}.{stamp}.{ext}" for n in range(1, 5)] if early else [f]
        assert all(names[station, name] == 1 for name in expected)


def find_pairs(rows, early):
    pairs, lost = [], Counter()
    for ids in groups(rows, lambda i: rows[i]["recording"]).values():
        old = Counter(rows[i]["older_depth_m"] for i in ids) if early else None
        edges = defaultdict(list)
        for i, j in itertools.combinations(ids, 2):
            a, b = rows[i], rows[j]
            if a["depth_m"] == b["neighbours_depth_m"] and b["depth_m"] == a["neighbours_depth_m"]:
                edges[i].append(j)
                edges[j].append(i)
        for i in ids:
            if not edges[i]:
                lost["no match"] += 1
                continue
            j = edges[i][0]
            a, b = rows[i], rows[j]
            if len(edges[i]) != 1 or len(edges[j]) != 1:
                lost["ambiguous"] += 1
            elif abs(i-j) != 1 or a["depth_m"] == b["depth_m"]:
                lost["order or tie"] += 1
            elif early and (a["older_depth_m"] != b["older_depth_m"] or old[a["older_depth_m"]] != 2):
                lost["reference"] += 1
            elif not all(r[k] and math.isfinite(float(r[k])) for r in (a, b)
                         for k in ("depth_m", "last_rate", "rate_before")):
                lost["history"] += 1
            elif i < j:
                pairs.append((i, j))
    assert 2*len(pairs)+sum(lost.values()) == len(rows)
    return pairs, lost


def known_pairs(rows, links):
    def index(r):
        return r["recording"], r["second"], r["depth_m"], r["last_rate"]

    by_key = groups(rows, lambda i: index(rows[i]))
    certified = {(r["recording"], frozenset((r["whale_a"], r["whale_b"]))) for r in links}
    found = set()
    for i, r in rows.items():
        key = r["recording"], r["second"], r["neighbours_depth_m"], r["neighbours_rate"]
        for j in by_key[key]:
            q = rows[j]
            if (i < j and r["whale"] != q["whale"] and r["depth_m"] != q["depth_m"]
                    and q["neighbours_depth_m"] == r["depth_m"] and q["neighbours_rate"] == r["last_rate"]):
                assert (r["recording"], frozenset((r["whale"], q["whale"]))) in certified
                found.add((i, j))
    return found


def predict(rows, i, j):
    b, a = rows[i], rows[j]
    d, v, u = (float(b[k]) for k in ("depth_m", "last_rate", "rate_before"))
    depth, w = float(a["depth_m"]), float(a["last_rate"])
    s = 1 if d > depth else -1
    x, z = d/500, min(d, 300)/300
    h = .29+.332*v+.189*u-.125*x-.087*z-.066*x*x
    c = .215+.323*v+.187*u-.035*x-.069*z-.083*x*x+.01*w+.128*(depth-d)/500
    return dict(day=b["station_day"][3:], file=b["recording"], B=i, A=j, s=s,
                gap=d-depth, v=v, u=u, w=w, H=h, C=c, F=c+s*max(0, s*w)/4,
                P=c+s*max(0, s*v)/4, D=c+s*abs(w)/8)


def forecasts(rows, early):
    pairs, lost = find_pairs(rows, early)
    return {(i, j): [predict(rows, i, j), predict(rows, j, i)] for i, j in pairs}, lost


def score(early, manifest):
    source = "season-dives" if early else "vertical-forecasts"
    rows = dict(enumerate(read(source), 2))
    verify_files(rows, manifest, early)
    history = {i: {k: v for k, v in r.items() if k not in ("next_rate", "whale", "second", "neighbours_rate")}
               for i, r in rows.items()}
    paired, lost = forecasts(history, early)
    changed = {i: dict(r, next_rate="999", at_cutoff="999") for i, r in history.items()}
    assert forecasts(changed, early) == (paired, lost)
    if not early:
        known = known_pairs(rows, read("heading-pairs"))
        print("masked, known, discrepancies", len(paired), len(known), len(set(paired)^known))
        assert set(paired) == known and len(known) == 90
    else:
        links = Counter(r["recording"] for r in read("season-pairs"))
        counts = [links[rows[i]["recording"]] for i, j in paired]
        print("separated pairs per file min max, singletons", min(counts), max(counts), counts.count(1))
    out = []
    for ids, pair in paired.items():
        if not all(rows[i]["next_rate"] for i in ids):
            for r in pair:
                lost["outcome, step" if r["s"]*r["w"] > 0 else "outcome, no step"] += 1
            continue
        for r in pair:
            r["y"] = float(rows[r["B"]]["next_rate"])
            assert math.isfinite(r["y"])
            r["gain"] = (r["C"]-r["y"])**2 - (r["F"]-r["y"])**2
            out.append(r)
    print(source, len(rows), dict(lost), len(out)//2, "pairs in", len({r["file"] for r in out}), "files")
    return out


def fmt(values):
    return " ".join(f"{x:.8f}" for x in values)


def daily(rows, fn):
    return fmean(fmean(fn(r) for r in group) for group in groups(rows, lambda r: r["day"]).values())


def loss(rows, model):
    return fmean((r[model]-r["y"])**2 for r in rows)


def contrasts(group):
    deep = [r for r in group if r["s"] == 1]
    high = [r for r in group if r["s"] == -1]
    return [loss(deep, k)-loss(deep, "F") for k in "CHPD"] + [loss(high, "F")-loss(high, "C")
                                                              +loss(deep, "C")-loss(deep, "F")]


def summary(rows, early):
    dates = groups(rows, lambda r: r["day"])
    print("day pairs, deep C H P D vs F, excess, shallow C vs F")
    by_date = []
    for d, group in sorted(dates.items()):
        gains = contrasts(group)
        by_date.append(gains)
        print(d, len(group)//2, fmt(gains+[gains[0]-gains[-1]]))
    steps = []
    for s in (1, -1):
        part = [r for r in rows if r["s"] == s]
        print("role", s, MODELS, fmt(daily(part, lambda r: (r[k]-r["y"])**2) for k in MODELS))
        print("win miss tie", *(sum(test(r["gain"]) for r in part) for test in
                                (lambda g: g > 0, lambda g: g < 0, lambda g: g == 0)))
        steps.append(sum(r["s"]*r["w"] > 0 for r in part))
        for moving in (True, False):
            sub = [r for r in part if s*r["w"] > 0 and (s*r["v"] > 0) == moving]
            print("already outward", moving, len(sub), len({r["day"] for r in sub}),
                  fmt([daily(part, lambda r: r["gain"] if (s*r["v"] > 0) == moving else 0),
                       daily(sub, lambda r: r["gain"])]))
        for fn in (min, max):
            r = fn(part, key=lambda x: x["gain"])
            print("example B A", r["B"], r["A"], fmt(r[k] for k in ("v", "w", "C", "F", "y", "gain")))
    means = list(map(fmean, zip(*by_date)))
    print("averages", fmt(means))
    if early:
        n = len(dates)
        rng = random.Random(2035)
        sims = [list(map(fmean, zip(*rng.choices(by_date, k=n)))) for _ in range(20000)]
        robust = True
        for name, draws, vals in zip(("C", "H", "P", "D", "excess"), zip(*sims), zip(*by_date)):
            draws = sorted(draws)
            drops = [(sum(vals)-x)/(n-1) for x in vals]
            print(name, "interval, drop one", fmt([draws[499], draws[19499], min(drops), max(drops)]))
            robust &= min(drops) > 0 and draws[499] > 0
        if n < 8 or len(rows) < 120 or min(steps) < 25:
            print("inconclusive")
        elif means[0] < .001 or min(means[1:]) <= 0:
            print("retire")
        else:
            print("candidate" if robust else "inconclusive")


def stress(deep):
    def gain(r):
        return r["gain"]

    def show(label, subset):
        print(label, len(subset), len({r["day"] for r in subset}), fmt([daily(subset, gain)]))

    files = groups(deep, lambda r: r["file"])
    dates = groups(deep, lambda r: r["day"])
    equal = [dict(day=g[0]["day"], gain=fmean(map(gain, g))) for g in files.values()]
    show("file means", equal)
    print("all pairs equal", fmt([fmean(map(gain, deep))]))
    show("first in file", [g[0] for g in files.values()])
    for name, subset in groups(deep, lambda r: r["file"].split(".")[0]).items():
        show(name, subset)
    show("without July 10", [r for r in deep if r["day"] != "20180710"])
    blocks = defaultdict(list)
    previous = -1
    for d in sorted(dates):
        today = datetime.strptime(d, "%Y%m%d").toordinal()
        if today != previous+1:
            block = today
        blocks[block].append(fmean(map(gain, dates[d])))
        previous = today
    print("consecutive blocks", len(blocks), fmt([fmean(map(fmean, blocks.values()))]))
    drops = {p: daily([r for r in deep if r["day"] not in p], gain)
             for p in itertools.combinations(sorted(dates), 2)}
    for fn in (min, max):
        key = fn(drops, key=drops.get)
        print("drop", key, fmt([drops[key]]))
    repeated = [r for r in deep if len(files[r["file"]]) > 1]
    def decoy(r):
        return fmean((r["C"]+q["F"]-q["C"]-r["y"])**2 for q in files[r["file"]] if q is not r)
    print("repeat pairs, dates, real, decoy", len(repeated), len({r["day"] for r in repeated}),
          fmt([daily(repeated, lambda r: (r["F"]-r["y"])**2), daily(repeated, decoy)]))
    def projected(r):
        return r["gap"]+36*(r["v"]-r["w"])
    print("ties, reversed", sum(projected(r) == 0 for r in deep), sum(projected(r) < 0 for r in deep))
    show("stable", [r for r in deep if projected(r) > 0])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    early, late = read("season-files"), read("test-files")
    assert not {r["sha256"] for r in early} & {r["sha256"] for r in late}
    old = score(False, late)
    summary(old, False)
    test = score(True, early)
    summary(test, True)
    stress([r for r in test if r["s"] == 1])
    with args.rows.open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(old[0]))
        writer.writeheader()
        writer.writerows(old+test)


if __name__ == "__main__":
    main()
