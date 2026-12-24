"""T-1789. Forecast the next vertical rate with new or remembered neighbours."""

import csv
import hashlib
import random
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from fractions import Fraction as Q
from pathlib import Path
from statistics import fmean

DATA = Path(__file__).resolve().parents[1] / "adeon"


def read(name, digest):
    path = DATA / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Unexpected version of {name}")
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def load():
    files = read(
        "test-files.csv",
        "ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e",
    )
    stations = {Path(r["file"]).name: r["file"].split("/")[0] for r in files}
    rows = read(
        "vertical-forecasts.csv",
        "2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003",
    )
    if len(stations) != len(files) or len(rows) != 629:
        raise ValueError("Check file names and table length")
    for line, row in enumerate(rows, 2):
        row["line"] = line
        file = row["recording"]
        stamp = file.split(".")[1][:8]
        if row["station_day"] != stations[file] + stamp:
            raise ValueError(f"Station/date mismatch at line {line}")
    return rows


def predict(now, old, lag):
    """Use only the focal history at t and the two neighbour summaries."""
    v, u, d = (Q(now[k]) for k in ("last_rate", "rate_before", "depth_m"))
    a, w = Q(now["neighbours_depth_m"]), Q(now["neighbours_rate"])
    a0, w0 = Q(old["neighbours_depth_m"]), Q(old["neighbours_rate"])
    x, z = d / 500, min(d, 300) / Q(300)
    history = (290 + 332 * v + 189 * u - 125 * x - 87 * z - 66 * x * x) / 1000

    def neighbour(depth, speed):
        return (
            215
            + 323 * v
            + 187 * u
            - 35 * x
            - 69 * z
            - 83 * x * x
            + 10 * speed
            + 128 * (depth - d) / 500
        ) / 1000

    fresh, memory = neighbour(a, w), neighbour(a0, w0)
    return {
        "H": history,
        "M": memory,
        "F": fresh,
        "projected": neighbour(a0 + lag * w0, w0),
        "depth": neighbour(a, w0),
        "reverse": 2 * memory - fresh,
    }


def score(rows, lag):
    lookup = {(r["recording"], r["whale"], int(r["second"])): r for r in rows}
    if len(lookup) != len(rows):
        raise ValueError("Repeated focal key")
    cases, excluded = [], Counter()
    for (file, b, t), row in sorted(lookup.items()):
        old = lookup.get((file, b, t - lag))
        if old is None:
            excluded["no earlier row"] += 1
            continue
        try:
            p = predict(row, old, lag)
        except ValueError:
            excluded["missing predictor"] += 1
            continue
        try:
            y = Q(row["next_rate"])
        except ValueError:
            excluded["missing outcome"] += 1
            continue
        delta = p["F"] - p["M"]
        cases.append(
            {
                "file": file,
                "track": (file, b),
                "day": row["station_day"][3:],
                "line": row["line"],
                "old": old["line"],
                "y": y,
                "p": p,
                "before": Q(row["rate_before"]) * delta,
                "during": Q(row["last_rate"]) * delta,
                "loss": {k: (v - y) ** 2 for k, v in p.items()},
            }
        )
    print("lag", lag, "excluded", dict(excluded))
    return cases


def groups(rows, key):
    out = defaultdict(list)
    for row in rows:
        out[row[key]].append(row)
    return dict(sorted(out.items()))


def mse(rows, model):
    return fmean(r["loss"][model] for r in rows)


def savings(rows, rival, model="F"):
    return fmean(r["loss"][rival] - r["loss"][model] for r in rows)


def interval(values):
    rng = random.Random(1257)
    draws = sorted(fmean(rng.choices(values, k=len(values))) for _ in range(20000))
    return draws[499], draws[19499]


def wins(rows, rival, model="F"):
    diffs = [r["loss"][rival] - r["loss"][model] for r in rows]
    return (
        sum(d > 0 for d in diffs),
        sum(d == 0 for d in diffs),
        sum(d < 0 for d in diffs),
    )


def report(rows):
    days = groups(rows, "day")
    print("date n files tracks M-F H-F wins/ties/losses vs M, H")
    for date, part in days.items():
        print(
            date,
            len(part),
            len(groups(part, "file")),
            len(groups(part, "track")),
            f"{savings(part, 'M'):+.8f}",
            f"{savings(part, 'H'):+.8f}",
            wins(part, "M"),
            wins(part, "H"),
        )
    print(
        "date-weighted MSE",
        {k: round(fmean(mse(d, k) for d in days.values()), 9) for k in rows[0]["p"]},
    )
    for rival, model in [
        ("M", "F"),
        ("H", "F"),
        ("projected", "F"),
        ("M", "depth"),
        ("reverse", "F"),
    ]:
        values = [savings(d, rival, model) for d in days.values()]
        loo = [fmean(values[:i] + values[i + 1 :]) for i in range(len(values))]
        print(
            rival,
            "-",
            model,
            wins(rows, rival, model),
            fmean(values),
            "95%",
            interval(values),
            "drop one",
            min(loo),
            max(loo),
        )
    for rival in ("M", "H"):
        misses = [r for r in rows if r["loss"][rival] < r["loss"]["F"]]
        print("misses vs", rival, sorted(r["line"] for r in misses))
        if misses:
            worst = max(misses, key=lambda r: r["loss"]["F"] - r["loss"][rival])
            print(
                "largest miss",
                worst["old"],
                worst["line"],
                float(worst["y"]),
                {k: float(v) for k, v in worst["p"].items()},
            )
    opposite = [r for r in rows if r["p"]["F"] * r["p"]["M"] < 0]
    print(
        "opposite F/M",
        len(opposite),
        [(r["line"], float(r["y"])) for r in opposite],
        "correct F/M",
        [sum(r["p"][k] * r["y"] > 0 for r in opposite) for k in ("F", "M")],
    )


def sensitivity(label, rows):
    days = groups(rows, "day")
    print(
        label,
        len(rows),
        len(groups(rows, "file")),
        len(groups(rows, "track")),
        len(days),
        *[round(fmean(savings(d, k) for d in days.values()), 9) for k in ("M", "H")],
    )


def checks(rows):
    print("check n files tracks days M-F H-F")
    sensitivity("primary", rows)
    for key in ("before", "during"):
        sensitivity(key, [r for r in rows if r[key] <= 0])
    sensitivity("first", [g[0] for g in groups(rows, "track").values()])
    sensitivity("BLE", [r for r in rows if r["file"].startswith("AMAR705.")])
    days = groups(rows, "day")
    blocks = []
    previous = None
    for date, part in days.items():
        current = datetime.strptime(date, "%Y%m%d")
        if previous is None or current - previous != timedelta(days=1):
            blocks.append([])
        blocks[-1].append(part)
        previous = current
    for k in ("M", "H"):
        by_file = [
            fmean(savings(f, k) for f in groups(d, "file").values())
            for d in days.values()
        ]
        by_run = [fmean(savings(d, k) for d in block) for block in blocks]
        print(
            k,
            "pooled",
            savings(rows, k),
            "file",
            fmean(by_file),
            "blocks",
            len(blocks),
            fmean(by_run),
        )


if __name__ == "__main__":
    data = load()
    print(
        "source rows, files, dates",
        len(data),
        len(groups(data, "recording")),
        len(groups(data, "station_day")),
    )
    primary = score(data, 120)
    report(primary)
    checks(primary)
    sensitivity("longer", score(data, 180))
