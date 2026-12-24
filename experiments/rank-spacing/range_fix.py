"""The same test with the right distances. Written after the score, when the fault was found.

  range_fix.py TABLES            three readings of the range, a minute
  range_fix.py TABLES --power    what the interval leaves out now, two minutes on ten cores
TABLES holds heading-windows.csv and season-windows.csv of experiments/adeon/corrected (#2272).

The column `range` is the horizontal range. The plan (3.1) took it for the straight path and turned it into a horizontal range again.
The tables had the same fault once more inside them: range and speed were too small. score.py stays as frozen, only its reader is replaced here.
"""
import csv, hashlib, math, os, sys
from pathlib import Path

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np
import power, score as s

PIN = {"heading-windows.csv": "e27b557b5d8a9e1a8f9698ca66ad5d2ea6bf81600e83a1adbaffa6476a41426e", "season-windows.csv": "3bf9c4681d8b36cad83f408a183c20fc38db1edcb81a79a0c5d183a96817ac44"}
ADEON = HERE.parent / "adeon"
TWICE = s.load_season_tables


def once(windows, pairs, label):
    """Places of the whales from the range as it stands in the table."""
    tracks, meta, apart = TWICE(windows, pairs, label)
    for r in csv.DictReader(open(windows)):
        track, k, h, b = tracks[r["recording"]][int(r["whale"])], int(r["window"]), float(r["range"]), float(r["bearing"])
        track[k] = (h * math.cos(b), h * math.sin(b), h, *track[k][3:])
    return tracks, meta, apart


def seasons(load, folder):
    a = load(folder / "heading-windows.csv", ADEON / "heading-pairs.csv", "ADEON4_2019_2020")
    b = load(folder / "season-windows.csv", ADEON / "season-pairs.csv", "ADEON2_2017_2018")
    return a, b, tuple({**x, **y} for x, y in zip(a, b))


def own_baseline(rows, rec2):
    """s_near with a baseline for each season, and its p."""
    two = np.array([r["rec"] in rec2 for r in rows])
    e = np.zeros(len(rows))
    for v in (False, True):
        i = np.flatnonzero(two == v)
        e[i] = s.weighted_lodo_fit([rows[j] for j in i], ["v_b_last", "v_b_mean", "v_grp_all"])[0]
    get = lambda k: np.array([r[k] for r in rows])
    return s.cluster_slope_stats(get("day"), e, get("alpha"), get("w_prec"), get("d0") < s.D_NEAR_M)


def tell(name, load, folder):
    a, b, both = seasons(load, folder)
    rows, out = s.extract_forecasts(*both)
    R = [s.evaluate_cohort(rows, out, "pooled")] + [s.evaluate_cohort(*s.extract_forecasts(*x), "season") for x in (a, b)]
    line = lambda x: f"{x['est']:+.4f} ({x['ci95'][0]:+.3f} to {x['ci95'][1]:+.3f}), p {x['p_flip']:.3f}, {x['n']} near on {x['n_days']} days"
    push = s.run_injection_audit(*both, R[0]["s_near"]["est"])
    print(f"\n{name}\n  {R[0]['n_total']} forecasts. Near neighbour: {line(R[0]['s_near'])}\n  2019-2020 {line(R[1]['s_near'])}\n  2017-2018 {line(R[2]['s_near'])}")
    print(f"  a baseline for each season {line(own_baseline(rows, b[0]))}\n  wide {line(R[0]['s_wide'])}\n  less strangers {R[0]['stranger_near']['delta']:+.3f}")
    for text, kw in (("15 degrees apart", dict(min_deg=15.0)), ("two minutes ahead", dict(step_k=4, fut_len=4, min_fut=2)), ("no outer edge", dict(h_max_focal=3500.0))):
        print(f"  {text} {line(s.evaluate_cohort(*s.extract_forecasts(*both, **kw), text, run_strangers=False)['s_near'])}")
    print("  " + s.decide_verdict(*R, push)[0])


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    for name, pin in PIN.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == pin, f"{name}: another version"
    if "--power" in sys.argv:
        power.tracks = lambda: seasons(once, folder)[2]
        power.TESTS = [("no push", 0.0), ("reactive", -0.15), ("reactive", -0.20), ("reactive", -0.25), ("persistent", -0.30), ("persistent", -0.40), ("persistent", -0.50)]
        power.main()
    else:
        tell("As published: the range turned twice, in the table and here", TWICE, ADEON)
        tell("The old table, its range taken as it is", once, ADEON)
        tell("THE RIGHT ONE: the corrected table, its range taken as it is", once, folder)
