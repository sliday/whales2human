"""Second count of the main number from the text of plan.md. Standard library only, shares no code with front_rear.py.

    python3 -I experiments/front-rear/check.py"""
import csv
import itertools
import math
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "adeon"
DEEP = {"ble": 868, "sav": 790, "wil": 460, "chb": 401}


def rows(name):
    with open(HERE / (name + ".csv"), newline="") as f:
        yield from csv.DictReader(f)


def normal(track):
    """Mean normal equations of one whale: m11, m12, m22, b1, b2."""
    s = [0.0] * 5
    for w in track:
        weight = 1 / (w["err"] ** 2 + 0.49)
        x, y = -math.sin(w["a"]), math.cos(w["a"])
        for n, value in enumerate((x * x, x * y, y * y, x * w["v"], y * w["v"])):
            s[n] += weight * value / len(track)
    return s


by_day, count, pairs_seen, recordings = {}, 0, set(), set()
for windows, minutes, pairs, seconds in (("heading-windows", "vertical-minutes", "heading-pairs", 30), ("season-windows", "season-minutes", "season-pairs", 60)):
    tracks, depth, day = {}, {}, {}
    for r in rows(windows):
        rec, site = r["recording"], r["station_day"][:3]
        day[rec] = r["station_day"]
        listed = float(r["range"])
        real = math.sqrt(listed ** 2 + (DEEP[site] - float(r["depth"])) ** 2)
        tracks.setdefault(rec, {}).setdefault(r["whale"], []).append(
            dict(end=seconds * (int(r["window"]) + 1), v=float(r["speed"]) * real / listed, err=float(r["error"]) * real / listed, a=float(r["bearing"]), R=real))
    for r in rows(minutes):
        depth[r["recording"], r["whale"], int(r["minute"])] = float(r["depth"])
    when = {rec: datetime.strptime(rec.split(".")[-2].rstrip("Z"), "%Y%m%dT%H%M%S") for rec in tracks}
    for r in rows(pairs):
        rec, one, two = r["recording"], r["whale_a"], r["whale_b"]
        if rec not in tracks:
            continue
        for k in range(3, 40):
            try:
                rate = {w: ((depth[rec, w, k - 1] - depth[rec, w, k - 3]) / 120, (depth[rec, w, k + 2] - depth[rec, w, k]) / 120) for w in (one, two)}
            except KeyError:
                continue
            now = {w: [x for x in t if x["end"] <= 60 * k - 60] for w, t in tracks[rec].items()}
            if not now.get(one) or not now.get(two):
                continue
            sums = [1.0, 0.0, 1.0, 0.0, 0.0]
            crowd = [t for t in now.values() if len(t) > 1]
            for other in tracks:
                if day[other][:3] == day[rec][:3] and timedelta(0) < when[rec] - when[other] <= timedelta(hours=1.5):
                    crowd += [t for t in tracks[other].values() if len(t) > 1]
            for t in crowd:
                sums = [a + b for a, b in zip(sums, normal(t))]
            a, b, d, e, f = sums
            det = a * d - b * b
            ux, uy = (d * e - b * f) / det, (a * f - b * e) / det
            size = math.hypot(ux, uy)
            p, q = (max(now[w], key=lambda x: x["end"]) for w in (one, two))
            dx, dy = q["R"] * math.cos(q["a"]) - p["R"] * math.cos(p["a"]), q["R"] * math.sin(q["a"]) - p["R"] * math.sin(p["a"])
            if size < 0.3:
                continue
            along = (dx * ux + dy * uy) / size
            if abs(along) < 200 or abs(along) < math.hypot(dx, dy) / 2:
                continue
            front, rear = (two, one) if along > 0 else (one, two)
            top = rate[rear][1] * rate[front][0] - rate[front][1] * rate[rear][0]
            low = (rate[rear][0] ** 2 + rate[front][0] ** 2) / 2
            old = by_day.get(day[rec], (0.0, 0.0))
            by_day[day[rec]] = old[0] + top, old[1] + low
            count += 1
            pairs_seen.add((rec, one, two))
            recordings.add(rec)

tops, lows = zip(*by_day.values())
index = sum(tops) / sum(lows)
sets = list(itertools.product((1, -1), repeat=len(tops)))


def chance(value):
    rest = [t - value * d for t, d in zip(tops, lows)]
    seen = abs(sum(rest)) - 1e-9
    return sum(abs(sum(s * x for s, x in zip(turn, rest))) >= seen for turn in sets) / len(sets)


low = next(x for x in itertools.count(-200) if chance(x / 100) > 0.05)
high = next(x for x in itertools.count(200, -1) if chance(x / 100) > 0.05)
print(f"{count} pair-minutes, {len(pairs_seen)} pairs, {len(recordings)} recordings, {len(by_day)} station-days")
print(f"index {index:+.6f} ({low / 100:+.2f} to {high / 100:+.2f}), p {chance(0):.4f}")
