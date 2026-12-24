"""Is the lasting course shared in a season we had not scored? The ratio of plan.md on 2018-2019.

    python3 experiments/unseen-turns/season.py write WORK           T-1254's speeds and pairs from the tracks of rebuild.py
    python3 -I experiments/unseen-turns/season.py turns             one whale at a time
    python3 -I experiments/unseen-turns/season.py calibrate [N]     made-up whales with a known shared part
    python3 -I experiments/unseen-turns/season.py share             the planned score

Every rule is in plan.md, part 2, and plan-3.md. The arithmetic is that of score.py, unchanged."""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(HERE), str(HERE.parent / "adeon")]
import numpy as np  # noqa: E402

import score  # noqa: E402

NAME = "2018-2019"


def write(work):
    import heading
    from heading_tables import bearings_apart
    w, p = (csv.writer(open(HERE / f"course-{k}.csv", "w", newline=""), lineterminator="\n") for k in ("windows", "pairs"))
    w.writerow("recording station_day windows whale window speed error bearing range".split())
    p.writerow("recording whale_a whale_b degrees_apart".split())
    for recorder in ("ble_amar384", "sav_amar509", "wil_amar504"):
        for f in heading.read(work / recorder / "tracks.pkl"):
            if not f["apart"].any():
                continue
            for i, j in np.argwhere(np.triu(f["apart"])):
                p.writerow([f["name"], i, j, f"{bearings_apart(f['whales'][i], f['whales'][j]):.1f}"])
            for j in np.flatnonzero(f["apart"].any(1)):
                v = f["v"][j]
                for k in np.flatnonzero(np.isfinite(v[:, 0])):
                    w.writerow([f["name"], f["day"], len(v), j, k, f"{v[k, 0]:.3f}", f"{v[k, 1]:.3f}", f"{v[k, 2]:.4f}", round(v[k, 3])])


def season(degrees=0.0):
    score.ADEON = HERE
    score.SEASONS[NAME] = ("course", 30)
    score.LAGS[NAME] = score.LAGS["2019-2020"]
    score.SHARED[NAME] = 0.0                                                # not used here: every shared part is set by hand
    return score.load(NAME, degrees)


def share():
    files = season()
    speeds, z, unit = [f["v"][0] for f in files], score.triples(files), score.encounters(files)
    score.show("2018-2019 (the planned score)", score.share(speeds, z, unit))
    s = [score.stranger_ratio(files, speeds, z, np.random.default_rng(k)) for k in range(200)]
    real = score.share(speeds, z, unit, reps=2)[0][2]
    print(f"whales of other encounters instead: ratio {np.mean(s):+.2f} on average, 95% of 200 draws {np.percentile(s, 2.5):+.2f} to {np.percentile(s, 97.5):+.2f}, "
          f"{np.mean(np.array(s) >= real):.1%} as high as the real one")
    print("planned attempts to break it")
    score.show("  at least 15 degrees apart", score.share(speeds, score.triples(season(15.0)), unit))
    of = unit[z[:, 0].astype(int)]
    names, i = np.unique(of, return_inverse=True)
    heavy = names[np.argsort(-np.bincount(i, z[:, 7]))]
    for q in (1, 2):
        score.show(f"  without {', '.join(heavy[:q])}", score.share(speeds, z, unit, ~np.isin(of, heavy[:q])))
    score.show("  whale and neighbour within 2.5 km range", score.share(speeds, z, unit, score.near_recorder(files, z, 2500.0)))
    score.show("  days as units", score.share(speeds, z, np.array([f["day"] for f in files])))
    print("described, not judged: all three seasons")
    all_ = [f for s in ("2017-2018", "2019-2020") for f in old(s)] + files
    score.show("  2017 to 2020", score.share([f["v"][0] for f in all_], score.triples(all_), score.encounters(all_)))


def old(name):
    score.ADEON = HERE.parent / "adeon"
    return score.load(name)


if __name__ == "__main__":
    what, n = (sys.argv + ["share"])[1], int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[1] != "write" else 200
    if what == "write":
        write(Path(sys.argv[2]))
    elif what == "turns":
        lags, c, m, (steady, turn), top = score.memory(season())
        print("  lag, s     " + " ".join(f"{x:5d}" for x in lags) + "\n  covariance " + " ".join(f"{x:5.2f}" for x in c))
        print(f"  lasting course {steady:.3f}, slow turning {turn:.3f} (upper 95% limit {top:.3f}), scatter {c[0] - steady - turn:.3f}")
    elif what == "calibrate":
        score.calibrate({NAME: season()}, n)
    else:
        share()
