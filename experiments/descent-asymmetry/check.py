import argparse
import csv
import hashlib
from collections import defaultdict
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path
from statistics import mean

BASE = Path(__file__).resolve().parents[1] / "adeon"
PINS = {
    "season-dives": "eb491f956eee8dcbdaaa1a94429d2b60926bd0796557384926c95cad6ae99df8",
    "vertical-forecasts": "2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003",
}


def numbers(*values):
    return " ".join(f"{v:.8f}" for v in values)


def read(name):
    path = BASE / (name + ".csv")
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(name)
    with path.open(newline="") as f:
        return dict(enumerate(csv.DictReader(f), 2))


def recover(name, rows):
    early = name == "season-dives"
    blocks = defaultdict(list)
    for i, r in rows.items():
        key = r["older_depth_m"] if early else r["second"]
        blocks[r["recording"], D(key)].append(i)
    for ids in blocks.values():
        if early and len(ids) != 2:
            continue
        for i, j in combinations(ids, 2):
            a, b = rows[i], rows[j]
            if D(a["depth_m"]) == D(b["depth_m"]):
                continue
            if any(D(x["depth_m"]) != D(y["neighbours_depth_m"]) for x, y in ((a, b), (b, a))):
                continue
            if not early and (a["whale"] == b["whale"] or any(
                    D(x["last_rate"]) != D(y["neighbours_rate"]) for x, y in ((a, b), (b, a)))):
                continue
            assert j == i+1
            yield sorted((i, j), key=lambda k: D(rows[k]["depth_m"]), reverse=True)


def rebuild(b, a, sign):
    d, v, u, y = [D(b[k]) for k in ("depth_m", "last_rate", "rate_before", "next_rate")]
    w, gap = D(a["last_rate"]), d-D(a["depth_m"])
    x, z = d/500, min(d, D(300))/300
    h = (290+332*v+189*u-125*x-87*z-66*x*x)/1000
    c = (215+323*v+187*u-35*x-69*z-83*x*x+10*w-128*gap/500)/1000
    f = c+(w+sign*abs(w))/8
    p = c+(v+sign*abs(v))/8
    return dict(gap=gap, v=v, u=u, w=w, s=sign, H=h, C=c, F=f, P=p, D=c+sign*abs(w)/8,
                y=y, gain=(f-c)*(2*y-c-f))


def average(pairs, fn, equal_pairs=False):
    data = defaultdict(list)
    for day, low, high in pairs:
        data[None if equal_pairs else day].append(fn(low, high))
    return mean(mean(g) for g in data.values())


def verify(rows, name, saved):
    pairs, errors = [], []
    for i, j in recover(name, rows):
        day = rows[i]["station_day"][3:]
        pair = []
        for b, a, s in ((i, j, 1), (j, i, -1)):
            record = saved.pop((day, b, a))
            assert record["file"] == rows[b]["recording"]
            r = rebuild(rows[b], rows[a], s)
            errors.extend(abs(D(record[k])-v) for k, v in r.items())
            pair.append(r)
        pairs.append((day, *pair))
    assert max(errors) < D("1e-12")
    print(name, len(pairs), "max discrepancy", max(errors))
    for k in "CHPD":
        gain = average(pairs, lambda b, a: (b[k]-b["F"])*(b[k]+b["F"]-2*b["y"]))
        print(k, numbers(gain))
    print("excess", numbers(average(pairs, lambda b, a: b["gain"]-a["gain"])))
    return pairs


def bounds(pairs, equal_pairs=False):
    def avg(fn):
        return average(pairs, lambda b, a: fn(b), equal_pairs)
    linear = 2*avg(lambda r: max(0, r["w"])*(r["y"]-r["C"]))
    square = avg(lambda r: max(0, r["w"])**2)
    k = max(0, min(1, linear/(2*square))) if square else D(0)
    saving = k*(linear-k*square)
    gap = avg(lambda r: (r["P"]-r["C"])*(r["P"]+r["C"]-2*r["y"]))
    print("linear square k max vs C, max vs P", numbers(linear, square, k, saving, saving+gap))


def directions(pairs):
    mutual = [(d, b, a) for d, b, a in pairs if a["v"] > 0 and b["v"] < 0]
    down = [(d, b, a) for d, b, a in pairs if a["v"] > 0 and b["v"] > 0]
    print("zero prior rates", sum(b["v"] == 0 or a["v"] == 0 for d, b, a in pairs))
    for label, subset in (("approaching", mutual), ("both down", down)):
        low = average(subset, lambda b, a: b["gain"])
        high = average(subset, lambda b, a: a["gain"])
        print(label, len(subset), len({d for d, b, a in subset}), numbers(low, high, low-high))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path, required=True)
    args = parser.parse_args()
    saved = {}
    with args.rows.open(newline="") as f:
        for record in csv.DictReader(f):
            key = record["day"], int(record["B"]), int(record["A"])
            assert key not in saved
            saved[key] = record
    for name in ("vertical-forecasts", "season-dives"):
        pairs = verify(read(name), name, saved)
        if name == "season-dives":
            directions(pairs)
            bounds(pairs)
            bounds([p for p in pairs if p[0] != "20180710"])
            bounds(pairs, True)
    assert not saved


if __name__ == "__main__":
    main()
