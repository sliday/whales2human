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
    "vertical-forecasts.csv": "2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003",
    "test-files.csv": "ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e",
}
MODELS = "HCFUM"
CONTRASTS = ("C", "H", "U", "C_diff", "U_diff")


def read(name):
    path = SOURCE / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(f"Check {name}")
    with path.open(newline="") as f:
        return list(csv.DictReader(f))


def forecast(i, b, j, a):
    d, v, u = (float(b[k]) for k in ("depth_m", "last_rate", "rate_before"))
    depth, w = float(a["depth_m"]), float(a["last_rate"])
    x, z = d/500, min(d, 300)/300
    h = .29 + .332*v + .189*u - .125*x - .087*z - .066*x*x
    c = .215 + .323*v + .187*u - .035*x - .069*z - .083*x*x + .01*w + .128*(depth-d)/500
    gap = d-depth
    go = int(gap*w > 0)
    return dict(day=b["station_day"][3:], file=b["recording"], sec=int(b["second"]),
                B=i, A=j, gap=gap, v=v, u=u, w=w, go=go, H=h, C=c,
                F=c+.25*w*go, U=c+.125*w, M=c+.25*w*(1-go))


def select(rows):
    by_file = defaultdict(list)
    for entry in read("test-files.csv"):
        by_file[Path(entry["file"]).name].append(entry["file"].split("/")[0])
    groups = defaultdict(dict)
    for i, b in enumerate(rows, 2):
        f = b["recording"]
        site, = by_file[f]
        assert b["station_day"] == site+f.split(".")[1][:8]
        key = f, int(b["second"])
        assert b["whale"] not in groups[key]
        groups[key][b["whale"]] = i
    own = {i: (r["depth_m"], r["last_rate"]) for i, r in enumerate(rows, 2)}
    near = {i: (r["neighbours_depth_m"], r["neighbours_rate"]) for i, r in enumerate(rows, 2)}
    lost = Counter()
    pairs = []
    for key, ids in sorted(groups.items()):
        peers = {i: [j for j in ids.values() if j != i and own[i] == near[j]
                     and near[i] == own[j]] for i in ids.values()}
        for i, matches in peers.items():
            if not matches:
                lost["no match"] += 1
            elif len(matches) != 1 or len(peers[matches[0]]) != 1:
                lost["ambiguous"] += 1
            elif i < matches[0]:
                j = matches[0]
                b, a = rows[i-2], rows[j-2]
                if not all(r[k] and math.isfinite(float(r[k])) for r in (b, a)
                           for k in ("depth_m", "last_rate", "rate_before")):
                    lost["history"] += 2
                elif own[i][0] == own[j][0]:
                    lost["tie"] += 2
                else:
                    pairs.append((forecast(i, b, j, a), forecast(j, a, i, b)))
    assert sum(lost.values()) + 2*len(pairs) == len(rows)
    return pairs, lost


def risks(pair):
    b, a = pair
    losses = {}
    for k in MODELS:
        e, r = b[k]-b["y"], a[k]-a["y"]
        losses[k] = (e*e+r*r)/2
        losses[k+"_diff"] = ((e-r)/2)**2
        losses[k+"_mean"] = ((e+r)/2)**2
        assert abs(losses[k]-losses[k+"_diff"]-losses[k+"_mean"]) < 1e-12
    return losses


def average(items):
    return {k: fmean(d[k] for d in items) for k in items[0]}


def savings(r):
    return [r[k]-r["F"+k[1:]] for k in CONTRASTS]


def numbers(xs):
    return " ".join(f"{n:.8f}" for n in xs)


def summarize(pairs):
    days, files, spaced, blocks = defaultdict(list), defaultdict(list), defaultdict(list), defaultdict(list)
    last = {}
    for pair in pairs:
        b, _ = pair
        day, f, t = b["day"], b["file"], b["sec"]
        loss = risks(pair)
        days[day].append(loss)
        files[day, f].append(loss)
        if f not in last or t == last[f] or t >= last[f]+120:
            spaced[day].append(loss)
            last[f] = t
    dates = sorted(days)
    means = [average(days[d]) for d in dates]
    prev = -1
    print("day pairs | total C-F H-F U-F | difference C-F U-F")
    for day, r in zip(dates, means):
        print(day, len(days[day]), numbers(savings(r)))
        index = datetime.strptime(day, "%Y%m%d").toordinal()
        if index != prev+1:
            block = index
        blocks[block].append(r)
        prev = index
    overall = average(means)
    for suffix in ("", "_diff", "_mean"):
        print("loss"+suffix, MODELS, numbers(overall[k+suffix] for k in MODELS))
    print("savings", numbers(savings(overall)))
    per_day = [savings(r) for r in means]
    n = len(dates)
    rng = random.Random(1332)
    draws = [tuple(map(fmean, zip(*rng.choices(per_day, k=n)))) for _ in range(20000)]
    for k, sims, vals in zip(CONTRASTS, zip(*draws), zip(*per_day)):
        sims = sorted(sims)
        omitted = [(sum(vals)-x)/(n-1) for x in vals]
        print(k, "interval, deletion range", numbers([sims[499], sims[19499], min(omitted), max(omitted)]))
    choices = [(0., r["M"]-r["F"]) for r in means]
    tail = sum(fmean(x) <= 1e-12 for x in itertools.product(*choices))
    print("exchange", tail, "/", 2**n)
    equal = [average([average(v) for (d, f), v in files.items() if d == day]) for day in dates]
    print("equal files", len(files), numbers(savings(average(equal))))
    for label, groups in (("spaced", spaced), ("blocks", blocks)):
        print(label, len(groups), sum(map(len, groups.values())),
              numbers(savings(average([average(v) for v in groups.values()]))))


def challenge(directions):
    def by_day(rows, fn):
        values = defaultdict(list)
        for r in rows:
            values[r["day"]].append(fn(r))
        return fmean(fmean(v) for v in values.values())

    for s in (-30, 30, 36):
        def gate(r):
            return (r["gap"]+s*(r["v"]-r["w"]))*r["w"] > 0
        change = sum(gate(r) != r["go"] for r in directions)
        gain = by_day(directions, lambda r: r["error"]**2-(r["error"]-.25*gate(r)*r["w"])**2)
        print("projection", s, "changed", change, "saving", gain)
    for k in ("u", "v"):
        subset = [r for r in directions if r["gap"]*r[k] <= 0]
        print("not already leaving", k, len(subset), len({r["day"] for r in subset}),
              by_day(subset, lambda r: r["gain"]))
    a = by_day(directions, lambda r: 2*r["error"]*r["go"]*r["w"])
    b = by_day(directions, lambda r: r["go"]*r["w"]**2)
    k = max(0, min(1, a/(2*b))) if b else 0
    print("linear square multiplier max", a, b, k, k*a-k*k*b)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=Path)
    args = parser.parse_args()
    rows = read("vertical-forecasts.csv")
    pairs, lost = select(rows)
    assert select([dict(r, next_rate="") for r in rows]) == (pairs, lost)
    scored = []
    for pair in pairs:
        if any(not rows[r["B"]-2]["next_rate"] for r in pair):
            lost["follow-up"] += 2
            continue
        for r in pair:
            r["y"] = float(rows[r["B"]-2]["next_rate"])
            assert math.isfinite(r["y"])
            r["error"] = r["y"]-r["C"]
            r["gain"] = r["error"]**2-(r["y"]-r["F"])**2
        scored.append(pair)
    directions = list(itertools.chain.from_iterable(scored))
    print("parent", len(rows), "lost directions", dict(lost), "pairs", len(scored))
    print("approach / win, tie or loss", Counter((r["go"], int(r["gain"] > 0)-int(r["gain"] < 0))
                                                for r in directions))
    print("support", len(scored) >= 60 and len({r["day"] for r in directions}) >= 8
          and min(sum(r["go"] == flag for r in directions) for flag in (0, 1)) >= 25)
    summarize(scored)
    challenge(directions)
    for fn in (min, max):
        print(fn(directions, key=lambda r: r["gain"]))
    if args.rows:
        with args.rows.open("x", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(directions[0]))
            writer.writeheader()
            writer.writerows(directions)


if __name__ == "__main__":
    main()
