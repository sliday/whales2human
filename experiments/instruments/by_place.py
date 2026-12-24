"""What if a reading of an instrument means another direction at another place? After the score, no vote.    python3 by_place.py HOURS.csv COURSE.csv

The program of the plan fits one answer for all seasons (planted_course.py shows what it misses). Here every place, or every season, gets its own answer.
First with a planted course that has a way of its own there, 0.4 as strong as whales an hour apart and 0.2, twenty runs each, then the real course once."""
import sys
from multiprocessing import Pool

import numpy as np

import forecast as f

H = f.read(sys.argv[1])


def split(F, season, how):
    """every feature once for each place or season, 0 elsewhere"""
    lab = np.array([s[:3] for s in season]) if how == "place" else season
    X = np.concatenate(list(F.values()), 1)
    return np.concatenate([X * (lab == u)[:, None] for u in np.unique(lab)], 1)


def weights(week):
    i = np.unique(week, return_inverse=True)[1]
    return 1 / np.sqrt(np.bincount(i))[i]


def planted(a):
    kind, j, share, how, seed = a
    rng, way = np.random.default_rng(seed), {}

    def make(F, d):
        s = d["season"][0]
        b = way.setdefault(s[:3] if how == "place" else s, rng.uniform(0, 2 * np.pi))
        x, r = F[kind][:, j], np.radians(d["bearing"])
        return np.sqrt(share) * np.sqrt(6) * x * (-np.sin(r) * np.cos(b) + np.cos(r) * np.sin(b)) + np.sqrt(1 - share) * rng.normal(size=len(x))
    T, F = f.table(sys.argv[2], H, "course", make)
    e = {"usual": T["y"], "all": f.foretell(T["y"], split(F, T["season"], how), T["week"], weights(T["week"]))}
    return f.against(e, "all", "usual", T["week"], 97.5)


if __name__ == "__main__":
    with Pool(4) as pool:
        for how in ("place", "season"):
            for n, k, j in (("strength near the bottom", "echosounder", 0), ("depth of the echo, three hours", "echosounder", 14), ("temperature", "thermometer", 0)):
                for share in (0.4, 0.2):
                    r = np.array(pool.map(planted, [(k, j, share, how, seed) for seed in range(20)]))
                    print(f"planted, own way for each {how:6s} {n:32s} share {share}   instruments {np.median(r[:, 0]):+.0%} ({r[:, 0].min():+.0%} to {r[:, 0].max():+.0%}), "
                          f"interval below 0 in {(r[:, 2] < 0).sum()} of 20", flush=True)
    T, F = f.table(sys.argv[2], H, "course")
    w = weights(T["week"])
    for how in ("place", "season"):
        X = split(F, T["season"], how)
        e = {"usual": T["y"], "all": f.foretell(T["y"], X, T["week"], w), "both": f.foretell(T["y"], np.c_[X, 30 * T["early"]], T["week"], w)}
        t = lambda a, b: "{:+.1%} ({:+.1%} to {:+.1%})".format(*f.against(e, a, b, T["week"], 97.5))
        print(f"REAL COURSE, own answer for each {how}: all instruments {t('all', 'usual')}, earlier whales beyond them {t('both', 'all')}. {len(T['y'])} whales, {len(np.unique(T['week']))} weeks")
