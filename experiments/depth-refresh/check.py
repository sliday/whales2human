"""Recount the two primary contrasts directly from T-1257's printed columns."""

import csv
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from random import Random
from statistics import mean


def table(name, digest):
    data = (Path(__file__).resolve().parents[1] / "adeon" / name).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(f"{name} differs from plan.md")
    return list(csv.reader(data.decode().splitlines()))[1:]


def forecasts(now, old):
    # Work in mm/s, absorbing the relative-depth term into B's linear term.
    v, u, d = map(Fraction, now[4:7])
    w, a = map(Fraction, now[9:11])
    w0, a0 = map(Fraction, old[9:11])
    x = d / 500
    capped = min(d, 300) / Fraction(100)
    history = 290 + 332 * v + 189 * u - 125 * x - 29 * capped - 66 * x * x
    focal = 215 + 323 * v + 187 * u - 163 * x - 23 * capped - 83 * x * x
    memory = focal + 10 * w0 + 128 * a0 / 500
    update = 10 * (w - w0) + 128 * (a - a0) / 500
    return (memory + update) / 1000, memory / 1000, history / 1000


def report(name, rows):
    groups = defaultdict(list)
    for day, _, gain in rows:
        groups[day].append(gain)
    daily = {day: mean(groups[day]) for day in sorted(groups)}
    print(name, "date, rows, saving, saving without date")
    total = sum(daily.values())
    n = len(daily)
    for day, value in daily.items():
        without = (total - value) / (n - 1)
        print(day, len(groups[day]), f"{float(value):+.10f} {float(without):+.10f}")
    for label, values in (("rows", [r[2] for r in rows]), ("dates", daily.values())):
        wins = sum(g > 0 for g in values)
        losses = sum(g < 0 for g in values)
        print(label, "W/T/L", wins, len(values) - wins - losses, losses)
    print("loss lines", *(line for _, line, gain in rows if gain < 0))
    rng = Random(1257)
    values = list(daily.values())
    draws = sorted(sum(rng.choices(values, k=n)) / n for _ in range(20_000))
    summary = total / n, draws[499], draws[19499]
    print(name, "mean, 95% limits", *(f"{float(g):+.10f}" for g in summary))


def main():
    files = table(
        "test-files.csv",
        "ded556189117beeab3ff98f26cf17642cf12a8e6b01e3721c34c1afbf33ffc1e",
    )
    stations = {Path(path).name: path.split("/")[0] for path, _, _ in files}
    assert len(stations) == len(files)
    rows = table(
        "vertical-forecasts.csv",
        "2d6aa0483b8fa67cb589ca22d5749c257625aab62b6c707c395ddd7530caa003",
    )
    tracks = defaultdict(dict)
    for line, row in enumerate(rows, 2):
        file, station_day, second, whale = row[:4]
        day = file.split(".")[1].split("T")[0]
        assert stations[file] + day == station_day
        # All six required measurements in this pinned export must be finite.
        for value in row[4:7] + row[8:11]:
            Fraction(value)
        t = int(second)
        track = tracks[file, whale]
        assert t >= 120 and t % 60 == 0 and t not in track
        track[t] = day, line, row

    memory, history, opposite = [], [], []
    for track in tracks.values():
        for t, (day, line, now) in track.items():
            if t - 120 not in track:
                continue
            old = track[t - 120][2]
            f, m, h = forecasts(now, old)
            y = Fraction(now[8])
            # Change both outcomes, keeping membership in the export fixed.
            masked = [r[:8] + ["unused"] + r[9:] for r in (now, old)]
            assert forecasts(*masked) == (f, m, h)
            for rival, results in ((m, memory), (h, history)):
                gain = (f - rival) * (2 * y - f - rival)
                assert gain == (rival - y) ** 2 - (f - y) ** 2
                results.append((day, line, gain))
            if f * m < 0:
                opposite.append((line, f * y > 0, m * y > 0))
    missed = len(rows) - len(memory)
    print(f"{len(rows)} rows, {len(memory)} matches, {missed} unmatched")
    print("opposite lines", *(line for line, _, _ in opposite))
    print("hits F/M", sum(f for _, f, _ in opposite), sum(m for _, _, m in opposite))
    report("memory", sorted(memory))
    report("history", sorted(history))


if __name__ == "__main__":
    main()
