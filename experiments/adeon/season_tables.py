"""The first-season scores from small tables, without the audio.

    python3 season_tables.py replay                              read the tables and score again
    python3 season_tables.py write tracks.pkl [tracks.pkl ...]   make them from the tracks of scan.py
    python3 season_tables.py later tracks.pkl [tracks.pkl ...]   later-forecasts.csv, from the tracks of 2018-2020

season-windows.csv    one row per whale and minute: sideways speed (m/s), its error, bearing (rad), range and depth (m)
season-pairs.csv      whales of one recording that count as a pair, with the difference of their bearings
season-minutes.csv    one row per whale and minute: depth and the whale's median range (m), a different fit than in season-windows.csv
season-forecasts.csv  test A: own last, own mean, older course, next two minutes, pooled course, neighbours' velocity (x, y), axis of the whale (x, y)
later-forecasts.csv   the same columns for 2018-2019 and 2019-2020, for the comparison over three seasons
season-dives.csv      test B: last rate, rate before, depth, older depth, next rate, neighbours' depth"""
import argparse
import csv

import numpy as np

import season                                                              # sets the 60 s windows, keep it first
import heading_tables as course
import season_checks
import vertical_tables as deep
from earlier import partial
from heading import between_files, line, pair_windows
from season import vertical
from strict import swap

HERE = course.HERE
course.WINDOWS, course.PAIRS, course.FORECASTS = (HERE / f"season-{x}.csv" for x in ("windows", "pairs", "forecasts"))
LATER = HERE / "later-forecasts.csv"
deep.MINUTES, deep.PAIRS, DIVES = HERE / "season-minutes.csv", course.PAIRS, HERE / "season-dives.csv"
A = "own_last,own_mean,older,next,pooled,neighbours_x,neighbours_y,axis_x,axis_y"
B = "last_rate,rate_before,depth_m,older_depth_m,next_rate,neighbours_depth_m"


def forecasts(files, path):
    short = [f["name"].split("/")[-1] for f in files]
    day, z = season.rows(files)
    where, pooled = season_checks.table(files)[1:3]
    assert (where[:, 0] == z[:, 0]).all() and np.allclose(pooled[:, 1], np.clip(z[:, 2], -2.5, 2.5))
    with open(path, "w") as g:
        g.write(f"recording,station_day,second,{A}\n")
        for d, r, t, p in zip(day, z, where[:, 1], pooled[:, 3]):
            g.write(f"{short[int(r[0])]},{d},{t}," + ",".join(f"{x:.5f}" for x in (*r[1:5], p, *r[5:9])) + "\n")


def write(files):
    course.write(files)                                                    # its forecasts belong to another test and are replaced below
    deep.write(files)
    short = [f["name"].split("/")[-1] for f in files]
    forecasts(files, course.FORECASTS)
    day, z = season.dives(files)
    with open(DIVES, "w") as g:
        g.write(f"recording,station_day,{B}\n")
        for d, r in zip(day, z):
            g.write(f"{short[int(r[0])]},{d},{r[2]:.5f},{r[3]:.5f},{500 * r[4]:.2f},{500 * (r[7] + r[4]):.2f},{r[8]:.5f},{500 * r[9]:.2f}\n")


def read(path):
    r = list(csv.DictReader(open(path)))
    rec = np.unique([x["recording"] for x in r], return_inverse=True)[1]
    return np.array([x["station_day"] for x in r]), rec, {k: np.array([float(x[k]) for x in r]) for k in r[0] if k not in ("recording", "station_day")}


def clip(v):
    return np.clip(v, -2.5, 2.5)


def three_seasons():
    """What the neighbours add to own movement, to the older whales and to one course pooled from both. Made after scoring."""
    for title, paths in (("2017-2018", [course.FORECASTS]), ("2018-2020", [LATER]), ("all three seasons", [course.FORECASTS, LATER])):
        parts = [read(x) for x in paths]
        day, v = np.concatenate([x[0] for x in parts]), {k: np.concatenate([x[2][k] for x in parts]) for k in parts[0][2]}
        now = clip(v["neighbours_x"] * v["axis_x"] + v["neighbours_y"] * v["axis_y"])
        own = clip(np.c_[v["own_last"], v["own_mean"]])
        print(f"D neighbours' movement and the next two minutes, {title}, partial r")
        for name, x in (("own movement", own), ("the older course", np.c_[own, clip(v["older"])]), ("the pooled course", np.c_[own, clip(v["pooled"])])):
            partial("given " + name, day, x, clip(v["next"]), now)


def replay():
    print("A neighbours' course and the next two minutes, partial r")
    day, rec, v = read(course.FORECASTS)
    near, q = np.c_[v["neighbours_x"], v["neighbours_y"]], np.c_[v["axis_x"], v["axis_y"]]
    now, y = clip((near * q).sum(1)), clip(v["next"])
    own = clip(np.c_[v["own_last"], v["own_mean"]])
    older = np.c_[own, clip(v["older"])]
    partial("given own movement", day, own, y, now)
    partial("given the older course", day, older, y, now)
    swap(day, rec, older, y, now, lambda new: clip((near[new] * q).sum(1)))
    partial("given the pooled course", day, np.c_[own, clip(v["pooled"])], y, now)

    print("B neighbours' depth and the next two minutes, partial r")
    day, rec, v = read(DIVES)
    d, near = v["depth_m"] / 500, v["neighbours_depth_m"] / 500
    x = np.c_[np.ones(len(d)), v["last_rate"], v["rate_before"], d, np.minimum(500 * d, 300) / 300, d ** 2, v["older_depth_m"] / 500 - d]
    partial("given the older depth", day, x, v["next_rate"], near - d)
    swap(day, rec, x, v["next_rate"], near - d, lambda new: near[new] - d)

    print("C shared course and shared depth")
    files = course.load()
    day, z = pair_windows(files)
    season_checks.split("common velocity", day, z[:, 2] * z[:, 0] * z[:, 1], z[:, 2] * z[:, 0] ** 2)
    m = z[:, 0] < -0.5
    line("  product, opposite sides", day[m], (z[:, 2] * z[:, 1])[m], z[m, 2])
    course.course("  15 degrees apart", *pair_windows(course.load(15)))
    d, b = between_files(files)
    for lo, hi in ((0, 1.5), (1.5, 4), (4, 12), (12, 24), (24, 48)):
        m = (b[:, 0] >= lo) & (b[:, 0] < hi)
        line(f"  {lo}-{hi} h apart", d[m], b[m, 1], b[m, 2])
    files = deep.load()
    day, z = vertical.together(files, vertical.standard(files))
    season_checks.split("depth, same minute", day, z[:, 0], np.ones(len(z)))
    deep.shared("  range removed", vertical.without_range(files))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=("replay", "write", "later"))
    p.add_argument("tracks", nargs="*")
    a = p.parse_args()
    if a.what == "write":
        write(vertical.load(a.tracks))
    if a.what == "later":
        forecasts(vertical.load(a.tracks), LATER)
    replay()
    three_seasons()


if __name__ == "__main__":
    main()
