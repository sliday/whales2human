"""Usage: python3 -s -E experiments/adeon_trains_quality.py                       # the numbers of the data card, from the tables
       python3 -s -E experiments/adeon_trains_quality.py --run CLICKS_DIR [--procs P]       # plants and shifts again
       python3 -s -E experiments/adeon_trains_quality.py --pictures CLICKS_DIR OUT_DIR      # the 60 pictures of the blind look

How many trains does adeon_trains.py miss, and how many does it invent? CLICKS_DIR comes from adeon_trains.py --build.

planted: one train of a loud whale is cut out of one recording, click by click, and laid at five levels into a recording
         of the same recorder from another encounter. What the program returns is compared with what was laid.
shifted: channels 2 to 4 are delayed by about 1, 2 and 3 s, so that no real sound arrives as a plane wave. Trains that
         still appear come from clicks that fit together by accident.
"""

import argparse
import csv
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import adeon_trains as at
import numpy as np
from adeon_clicks import FS, angle, clicks, encounters

LEVELS = (12, 15, 18, 22, 26)  # dB over the noise of the host, median of the laid clicks
LOUD, LONG = 27.0, 60  # donors: dB, clicks
HOSTS, SHIFTED = 150, 100  # recordings
CUT, FADE = (0.006, 0.020), 0.002  # s kept before and after a click
DELAY = (0, 16592, 34768, 54704)  # samples, from T-1152
FIELDS = "host donor donor_train level_db laid found_clicks host_trains nearest_deg pieces share purity echo start_off_s end_off_s interval_off_s direction_off_deg".split()  # fmt: skip


def floor(x):
    """Noise of channel 1 as the detector measures it, median over the recording."""
    from scipy.signal import butter, sosfilt

    h = np.abs(sosfilt(butter(3, [1900, 7400], fs=FS, btype="bandpass", output="sos"), x[:, 0]))
    return np.median(np.median(h[: len(h) // 4000 * 4000].reshape(-1, 4000), 1))


def date(name):
    d = name.split(".")[1]
    return f"{d[:4]}-{d[4:6]}-{d[6:8]}"


def unit(row):
    e, z = np.radians(float(row["elevation_deg"])), np.radians(float(row["azimuth_deg"]))
    return np.array([np.cos(e) * np.cos(z), np.cos(e) * np.sin(z), np.sin(e)])


def is_row(m, row):
    """Do these clicks make this row of the table?"""
    t = at.bp.Train(0, m[:, 0], np.zeros(len(m))).t
    same = (f"{t[0]:.3f}", f"{t[-1]:.3f}", str(len(t))) == (row["start_s"], row["end_s"], row["clicks"])
    return same and np.median(m[:, 2]) >= at.SPERM and angle(unit(row), at.middle(m[:, 4:])) < 0.2


def members(folder, row):
    """The clicks of one train of the table: rows of the click table."""
    c = np.load(folder / f"{row['file']}.npy")
    for i in at.follow(c[:, 0], c[:, 4:]):
        if is_row(c[i], row):
            return c[i]
    raise ValueError(f"no train {row['train']} in {row['file']}")


def laid(job, levels):
    """The times laid, their direction, and for each level the clicks found, which are laid ones, and the trains of them."""
    folder, host, donor, row = job
    y, x, m = at.sound(host), at.sound(donor), members(folder, row)
    p = np.rint(m[:, 0] * FS).astype(int)
    a, b, fade = int(CUT[0] * FS), int(CUT[1] * FS), int(FADE * FS)
    p = p[(p > a + 5 * FS) & (p < min(len(x), len(y)) - b - FS)]
    if len(p) < LONG:
        return
    w = np.ones(a + b)
    w[:fade], w[-fade:] = np.linspace(0, 1, fade), np.linspace(1, 0, fade)
    t, way = p / FS, at.middle(m[:, 4:])
    scale = floor(y) / floor(x)
    for level in levels:
        z, gain = y.copy(), scale * 10 ** ((level - float(row["level_db"])) / 20)
        for q in p:
            z[q - a : q + b] += (gain * x[q - a : q + b] * w[:, None]).astype("f4")
        c = clicks(z).astype("f8")
        near = np.searchsorted(t, c[:, 0]).clip(1, len(t) - 1)
        mine = (np.minimum(abs(c[:, 0] - t[near - 1]), abs(c[:, 0] - t[near])) < 0.002) & (angle(c[:, 4:], way) < 25)
        best = [i for i in at.follow(c[:, 0], c[:, 4:]) if np.median(c[i, 2]) >= at.SPERM and mine[i].mean() >= 0.7]
        yield level, t, way, c, mine, best, z


def planted(job):
    folder, host, donor, row = job
    name = Path(host["path"]).stem
    pace = lambda s: np.median(q.x[q.ok]) if (q := at.bp.Train(0, s, np.zeros(len(s)))).ok.any() else np.nan  # noqa: E731
    before = at.trains(np.load(folder / f"{name}.npy"), host["recorder"], name)
    out = []
    for level, t, way, c, mine, best, _ in laid(job, LEVELS):
        beside = [angle(way, unit(r)) for r in before if float(r["start_s"]) < t[-1] and float(r["end_s"]) > t[0]]
        r = dict(host=name, donor=row["file"], donor_train=row["train"], level_db=level, laid=len(t), found_clicks=int(mine.sum()),
                 host_trains=len(beside), nearest_deg=f"{min(beside, default=np.nan):.1f}", pieces=len(best))  # fmt: skip
        if best:
            i = max(best, key=len)
            table = at.trains(c, host["recorder"], name)
            me = next(q for q in table if is_row(c[i], q))
            r |= dict(
                share=f"{sum(mine[j].sum() for j in best) / len(t):.3f}", purity=f"{mine[i].mean():.3f}",
                echo=me["echo"],
                start_off_s=f"{min(c[j[0], 0] for j in best) - t[0]:.2f}", end_off_s=f"{max(c[j[-1], 0] for j in best) - t[-1]:.2f}",
                interval_off_s=f"{float(me['interval_s'] or 'nan') - pace(t):.4f}", direction_off_deg=f"{angle(unit(me), way):.2f}",
            )  # fmt: skip
        out.append(r)
    return out


def shifted(row):
    x = at.sound(row)
    for j, k in enumerate(DELAY):
        if k:
            x[k:, j] = x[:-k, j].copy()
            x[:k, j] = 0
    c = clicks(x).astype("f8")
    got = at.trains(c, row["recorder"], Path(row["path"]).stem)
    return dict(file=Path(row["path"]).stem, seconds=row["seconds"], clicks=row["clicks"], trains=row["trains"],
                shifted_clicks=len(c), shifted_trains=len(got), shifted_steady=sum(r["echo"] == "no" for r in got))  # fmt: skip


def pairs_of(folder, rng, many):
    """Random hosts, each with a loud train of the same recorder from another encounter."""
    files, table = at.read("files.csv"), at.read("trains.csv")
    by = {Path(r["path"]).stem: r for r in files}
    met = {k: encounters({date(n) for n, r in by.items() if r["recorder"][:3] == k}) for k in ("BLE", "SAV")}
    place = lambda n: (by[n]["recorder"], met[by[n]["recorder"][:3]][date(n)])  # noqa: E731
    donors = [r for r in table if r["echo"] == "no" and float(r["level_db"]) >= LOUD and int(r["clicks"]) >= LONG]
    jobs = []
    for i in rng.permutation(len(files)):
        host = files[i]
        n = Path(host["path"]).stem
        able = [r for r in donors if r["recorder"] == host["recorder"] and place(r["file"]) != place(n)
                and int(by[r["file"]]["seconds"][:-4]) <= int(host["seconds"][:-4]) + 5]  # fmt: skip
        if able and len(jobs) < many:
            r = able[rng.integers(len(able))]
            jobs.append((folder, host, by[r["file"]], r))
    return jobs


def run(folder, procs):
    rng, files = np.random.default_rng(20261222), at.read("files.csv")
    jobs, some = pairs_of(folder, rng, HOSTS), [files[i] for i in rng.permutation(len(files))[:SHIFTED]]
    with at.pool(procs) as p:
        got = p.map(planted, jobs, chunksize=1)
        at.write("planted.csv", FIELDS, [r for g in got for r in g])
        got = p.map(shifted, some, chunksize=1)
        at.write("shifted.csv", list(got[0]), got)


def interval(rows, f, by="donor"):
    """Median of f with a 95% range drawn by donor recording."""
    group = defaultdict(list)
    for r in rows:
        group[r[by]].append(r)
    g, rng = list(group.values()), np.random.default_rng(0)
    draw = [f([r for k in rng.integers(len(g), size=len(g)) for r in g[k]]) for _ in range(999)]
    return "{:.2f} ({:.2f} to {:.2f})".format(f(rows), *np.nanquantile(draw, (0.025, 0.975)))


def table():
    """The counts of the data card, from the table itself."""
    files, rows, days = at.read("files.csv"), at.read("trains.csv"), at.read("dates.csv")
    hours, size = sum(float(r["seconds"]) for r in files) / 3600, sum(int(r["bytes"]) for r in files) / 1e9
    print(f"{len(rows)} trains, {len(files)} recordings, {hours:.1f} h, {size:.1f} GB, {sum(r['trains'] == '0' for r in files)} without a train, "
          f"{sum(r['recorder'][:3] == 'BLE' for r in files)} from BLE")  # fmt: skip
    met = {s: encounters({r["date"] for r in days if r["site"] == s}) for s in ("BLE", "SAV")}
    place = lambda r: (r["recorder"][:3], met[r["recorder"][:3]][date(r["file"])])  # noqa: E731
    for kind in ("no", "yes", "untested"):
        some = [r for r in rows if r["echo"] == kind]
        where = [place(r) for r in some]
        most = max(set(where), key=where.count)
        print(f"echo {kind}: {len(some)}, median {np.median([int(r['clicks']) for r in some]):.0f} clicks and {np.median([float(r['level_db']) for r in some]):.0f} dB, "
              f"{len(set(where))} encounters, {where.count(most) / len(some):.0%} in that of {most[0]} {most[1]}")  # fmt: skip
    print(f"{sum(int(r['clicks']) < at.bp.LEAST for r in rows)} rows under {at.bp.LEAST} clicks, {np.mean([r['near_15'] == '1' for r in rows]):.0%} within 15 deg of another train")
    own = {(r["recorder"][:3], date(r["file"])) for r in rows} | {(r["recorder"][:3], date(Path(r["path"]).stem)) for r in files}
    shut = [(r["site"], r["date"]) for r in days if r["part"] == "held"]
    apart = min(abs((datetime.fromisoformat(d) - datetime.fromisoformat(e)).days) for s, d in own for t, e in shut if s == t)
    print(f"{len(own)} dates and sites in {len({(s, met[s][d]) for s, d in own})} encounters; {len(shut)} reserved ones, the nearest {apart} days away, "
          f"in an encounter with a reserved one: {len({(s, met[s][d]) for s, d in own} & {(s, met[s][d]) for s, d in shut})}\n")  # fmt: skip


def report():
    table()
    rows = at.read("planted.csv")
    number = lambda k: lambda rs: np.median([float(r[k]) for r in rs if r[k] not in ("", "nan")] or [np.nan])  # noqa: E731
    print(f"planted: {len(rows) // len(LEVELS)} plantings of {len({(r['donor'], r['donor_train']) for r in rows})} different trains")
    for level in LEVELS:
        some = [r for r in rows if r["level_db"] == str(level)]
        got = [r for r in some if r["pieces"] != "0"]
        print(f"{level} dB: back as a train {interval(some, lambda rs: np.mean([r['pieces'] != '0' for r in rs]))}, "
              f"clicks in it {interval(some, lambda rs: np.mean([float(r['share'] or 0) for r in rs]))}, "
              f"in two or more pieces {np.mean([int(r['pieces']) > 1 for r in got]):.2f}, of its clicks laid {number('purity')(got):.2f}, "
              f"wrongly an echo {np.mean([r['echo'] == 'yes' for r in got]):.2f}, too unsteady to test {np.mean([r['echo'] == 'untested' for r in got]):.2f}")  # fmt: skip
    got = [r for r in rows if r["pieces"] != "0"]
    for k in ("start_off_s", "end_off_s", "interval_off_s", "direction_off_deg"):
        v = np.array([float(r[k]) for r in got])
        print(k, "5, 25, 50, 75, 95%:", *np.round(np.nanquantile(v, (0.05, 0.25, 0.5, 0.75, 0.95)), 4))
    for label, f in (("alone", lambda n, d: n == 0), ("others, none within 15 deg", lambda n, d: n > 0 and d >= 15), ("one within 15 deg", lambda n, d: d < 15)):
        some = [r for r in rows if f(int(r["host_trains"]), float(r["nearest_deg"]))]
        print(f"{label}: {len(some) // len(LEVELS)} laid, back {np.mean([r['pieces'] != '0' for r in some]):.2f}, clicks in it {np.mean([float(r['share'] or 0) for r in some]):.2f}")  # fmt: skip
    look = at.read("look.csv")
    for kind in ("no", "untested", "laid", "mixed", "random"):
        some = [r for r in look if r["kind"] == kind]
        print(f"blind look, {kind}: {sum(r['one'] == 'one' for r in some)} of {len(some)} one regular source, "
              f"{sum(r['source'] == 'sperm' for r in some)} sperm whale clicks")  # fmt: skip
    s = at.read("shifted.csv")
    total = lambda k: sum(float(r[k]) for r in s)  # noqa: E731
    print(f"shifted channels, {len(s)} recordings, {total('seconds') / 3600:.1f} h: {total('shifted_trains'):.0f} trains against {total('trains'):.0f}, "
          f"{total('shifted_clicks'):.0f} clicks against {total('clicks'):.0f}; steady and no echo {total('shifted_steady'):.0f}")  # fmt: skip


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", type=Path, metavar="CLICKS_DIR")
    ap.add_argument("--pictures", type=Path, nargs=2, metavar=("CLICKS_DIR", "OUT_DIR"))
    ap.add_argument("--procs", type=int, default=1)
    a = ap.parse_args()
    if a.pictures:
        import adeon_trains_pictures as pictures

        return pictures.draw(*a.pictures, a.procs)
    if a.run:
        run(a.run, a.procs)
    report()


if __name__ == "__main__":
    main()
