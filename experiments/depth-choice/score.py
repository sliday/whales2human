"""Rank the same competing acoustic tracks by depth, horizontal distance or view."""
import argparse
import csv
import gzip
import hashlib
import itertools
import math
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SEASONS = {"2017-2018": "season", "2018-2019": "first", "2019-2020": "heading"}


def verify(folder):
    paths = {}
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = (folder if name.endswith("gz") else HERE.parent / "adeon") / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Unexpected SHA-256 for {name}")
        paths[name] = path
    return paths


def load(paths, season):
    with paths[SEASONS[season] + "-pairs.csv"].open() as f:
        pairs = {(r["recording"].removesuffix(".flac"), int(r["whale_a"]), int(r["whale_b"]))
                 for r in csv.DictReader(f)}
    by_minute = defaultdict(dict)
    with gzip.open(paths[season + ".csv.gz"], "rt") as f:
        for r in csv.DictReader(f):
            k, i = (r["recording"], int(r["minute"])), int(r["whale"])
            if i in by_minute[k]:
                raise ValueError("Duplicate track-minute")
            by_minute[k][i] = r
    return pairs, by_minute


def angle(x, y):
    """Shortest angular distance in hundredths of a degree."""
    return abs((round(100 * float(x["bearing"])) - round(100 * float(y["bearing"])) + 18000) % 36000 - 18000)


def usable(r):
    return r["side"] and r["depth"] and 250 < float(r["range"]) <= 3500


def group(rec):
    day = rec.split(".")[1][:8]
    return "20200703" if day == "20200704" else day


def cases(paths):
    counts = Counter({"missing pair": 0})
    coverage = Counter()
    for season in SEASONS:
        pairs, table = load(paths, season)
        for (rec, m), rows in sorted(table.items()):
            for i, b in sorted(rows.items()):
                counts["rows"] += 1
                if not usable(b):
                    counts["unusable B"] += 1
                    continue
                peers = {j: a for j, a in sorted(rows.items())
                         if j != i and usable(a) and angle(a, b) >= 1500}
                if len(peers) < 2:
                    counts[f"{len(peers)} eligible other"] += 1
                    continue
                edges = list(itertools.combinations(sorted([*peers, i]), 2))
                gap = min(angle(rows[j], rows[k]) for j, k in edges)
                if gap < 1500:
                    counts["close peers"] += 1
                    continue
                if any((rec, j, k) not in pairs for j, k in edges):
                    counts["missing pair"] += 1
                    continue
                case, shifts = forecast(b, peers)
                choice = "agree" if case["chosen"] == case["nearest"] else "differ"
                prior = table.get((rec, m - 1), {}).get(i, {}).get("side")
                target = table.get((rec, m + 3), {}).get(i, {}).get("side")
                coverage[choice, "observed" if target else "missing"] += 1
                if not target:
                    counts["no target"] += 1
                    continue
                counts["kept"] += 1
                case.update(season=season, rec=rec, day=group(rec), site=b["site"],
                            m=m, focal=i, gap=gap)
                yield score(case, shifts, float(target), prior)
    assert sum(counts.values()) == 2 * counts["rows"]
    print("Flow:", dict(counts))
    print("Follow-up by depth vs horizontal choice:", dict(coverage))


def forecast(b, peers):
    """Only contemporaneous table entries, including the upstream smoothing."""
    ids = list(peers)  # sorted, so argmin breaks ties by local ID
    delta = np.array([angle(a, b) for a in peers.values()])
    c = np.cos(np.deg2rad(delta / 100))
    p = c * [float(a["side"]) for a in peers.values()]
    r = np.array([float(a["range"]) for a in peers.values()])
    rb = float(b["range"])
    z = np.rint(10 * np.array([float(a["depth"]) for a in peers.values()]))
    zb = round(10 * float(b["depth"]))
    depth = np.argmin(abs(z - zb))
    horiz = np.argmin(rb**2 + r**2 - 2 * rb * r * c)
    axis = np.argmin(np.minimum(delta, 18000 - delta))
    role = "many"
    if len(ids) == 2:
        role = "tie" if len(set([*z, zb])) < 3 else "middle" if min(z) < zb < max(z) else "outer"

    own, pool = float(b["side"]), p.mean()
    f = (own + pool) / 2
    shifts = (p - pool) / 4
    tilted = f + shifts
    out = dict(peers="/".join(map(str, ids)), chosen=ids[depth], nearest=ids[horiz],
               role=role, own=own, pool=pool, contrast=p[depth] - pool,
               F=f, D=tilted[depth], H=tilted[horiz], A=tilted[axis])

    # Both orthogonal unit flows at once. No observed speeds or targets here.
    a = np.deg2rad([float(t["bearing"]) for t in [b, *peers.values()]])
    tangent = np.stack([-np.sin(a), np.cos(a)], axis=1)
    q = c[:, None] * tangent[1:]
    miss = (q.mean(0) - tangent[0]) / 2
    out["flow_f"] = np.mean(miss**2)
    out["flow_d"] = np.mean((miss + (q[depth] - q.mean(0)) / 4)**2)
    return out, shifts


def score(out, shifts, y, prior):
    own, f = out["own"], out["F"]
    d = out["D"] - f
    out.update(y=y, alignment=2 * (y - f) * d, cost=d**2,
               equal=(y - f)**2, depth=(y - out["D"])**2, horizontal=(y - out["H"])**2,
               axis=(y - out["A"])**2, random=np.mean((f + shifts - y)**2),
               persistence=(y - own)**2, half=(y - own / 2)**2)
    assert np.isclose(out["equal"] - out["depth"], out["alignment"] - out["cost"])
    assert np.isclose(out["random"], out["equal"] + shifts.var())
    if prior:
        f2 = ((own + float(prior)) / 2 + out["pool"]) / 2
        out.update(history_f=(y - f2)**2, history_d=(y - f2 - d)**2)
    return out


def weights(rows):
    sizes = Counter(x["rec"] for x in rows)
    days = {x["rec"]: x["day"] for x in rows}
    nfiles = Counter(days.values())
    return np.array([1 / (nfiles[x["day"]] * sizes[x["rec"]]) for x in rows])


def calibration(rows):
    for season in SEASONS:
        train = [x for x in rows if x["season"] != season]
        test = [x for x in rows if x["season"] == season]
        w = np.sqrt(weights(train))

        def features(part):
            return np.array([[1, x["own"], x["pool"], x["contrast"]] for x in part])

        for k, key in enumerate(("fit_b", "fit_f", "fit_d"), 2):
            beta = np.linalg.lstsq(features(train)[:, :k] * w[:, None],
                                   w * [x["y"] for x in train], rcond=None)[0]
            for x, pred in zip(test, features(test)[:, :k] @ beta):
                x[key] = (x["y"] - pred)**2
        print(f"Held out {season}, depth contrast coefficient {beta[-1]:+.6f}")


def runs(rows):
    mapping = {}
    for day in sorted({x["rec"].split(".")[1][:8] for x in rows}):
        stamp = date.fromisoformat(f"{day[:4]}-{day[4:6]}-{day[6:]}")
        yesterday = (stamp - timedelta(days=1)).strftime("%Y%m%d")
        mapping[day] = mapping.get(yesterday, day)
    return [dict(x, day=mapping[x["day"]]) for x in rows]


def gain(a, b):
    return 100 * (1 - a / b)


def compare(label, rows, chosen="depth", base="equal", detail=False):
    keys = sorted({x["day"] for x in rows})
    ix = np.array([keys.index(x["day"]) for x in rows])
    w = weights(rows)
    a, b = (np.bincount(ix, weights=w * [x[k] for x in rows]) for k in (chosen, base))
    n = len(keys)
    draw = np.random.default_rng(2331).integers(n, size=(20000, n))
    lo, hi = np.percentile(gain(a[draw].sum(1), b[draw].sum(1)), [2.5, 97.5])
    files = len({x["rec"] for x in rows})
    print(f"{label:21} {len(rows):4} {files:3} {n:2}   {a.mean():.6f} {b.mean():.6f}"
          f"  {gain(a.mean(), b.mean()):+7.3f} [{lo:+.3f}, {hi:+.3f}]")
    if detail:
        deleted = gain(a.sum() - a, b.sum() - b)
        print("group      cases files    D loss   F loss    gain%  gain% without")
        for j, key in enumerate(keys):
            fs = {x["rec"] for x in rows if x["day"] == key}
            print(f"{key} {sum(ix == j):6} {len(fs):5}   {a[j]:.6f} {b[j]:.6f}"
                  f" {gain(a[j], b[j]):+7.2f} {deleted[j]:+7.3f}")
        print("Groups improved:", sum(a < b), "of", n)


def main(folder, show):
    rows = list(cases(verify(folder)))
    print("Sites:", dict(Counter(x["site"] for x in rows)))
    print("Peers:", dict(Counter(1 + x["peers"].count("/") for x in rows)))
    print("Roles:", dict(Counter(x["role"] for x in rows)))
    print("Distinct focal tracks within files:", len({(x["rec"], x["focal"]) for x in rows}))
    print("Distinct file-minutes:", len({(x["rec"], x["m"]) for x in rows}))
    print("D improves, ties, worsens:", *(sum(np.sign(x["equal"] - x["depth"]) == j for x in rows)
                                           for j in (1, 0, -1)))
    print("Mean alignment and cost:", *(f"{np.average([x[k] for x in rows], weights=weights(rows)):.7f}"
                                        for k in ("alignment", "cost")))
    calibration(rows)
    print("D vs rival / check   cases files groups  losses    gain% [date bootstrap 95%]")
    compare("equal", rows, detail=True)
    for rival in ("random", "horizontal", "axis", "persistence", "half"):
        compare(rival, rows, base=rival)
    for s in SEASONS:
        compare(s, [x for x in rows if x["season"] == s])
    diff = [x for x in rows if x["nearest"] != x["chosen"]]
    compare("disagree vs horizontal", diff, base="horizontal")
    compare("disagree vs equal", diff)
    compare("30 degrees", [x for x in rows if x["gap"] >= 3000])
    compare("history", [x for x in rows if "history_d" in x], "history_d", "history_f")
    compare("consecutive dates", runs(rows))
    for role in ("middle", "outer"):
        compare(role, [x for x in rows if x["role"] == role])
    compare("common flow", rows, "flow_d", "flow_f")
    compare("fit D vs fit F", rows, "fit_d", "fit_f")
    compare("fit D vs fit B", rows, "fit_d", "fit_b")
    print("Post-score influence check, omit the case with greatest saving, recalculate weights")
    best = max(rows, key=lambda x: x["equal"] - x["depth"])
    compare("omit best case", [x for x in rows if x is not best])
    print("Cases (best and worst by saving, or all with --cases)")
    fields = "rec m focal peers chosen nearest own pool F D H y equal depth".split()
    print(*fields)
    ordered = sorted(rows, key=lambda x: x["equal"] - x["depth"], reverse=True)
    for x in (ordered if show else [ordered[0], ordered[-1]]):
        print(*(f"{x[k]:.6f}" if isinstance(x[k], float) else x[k] for k in fields))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="Directory of the three pinned .csv.gz files")
    parser.add_argument("--cases", action="store_true", help="List forecasts including all misses")
    options = parser.parse_args()
    main(options.folder, options.cases)
