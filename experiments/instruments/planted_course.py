"""Would the instruments have been found for the course? Asked for in review, after the score.    python3 planted_course.py HOURS.csv COURSE.csv

planted.txt lets the PACE follow an instrument. Here the common course follows it: with the rank of the reading from low to high it turns once around
('turns'), or runs one way when high and the other way when low ('there and back'). A share of the drift of every whale goes with that course, the rest
is chance. The program fits one answer for all four seasons. So the common course first points the same way in all of them ('one way'), then
each season gets a direction of its own ('own way'). 0.4 is as strong as whales an hour apart resemble each other, 0.2 is half of it. Twenty runs each, scored by the program of the plan."""
import sys
from multiprocessing import Pool

import numpy as np

import forecast as f

H = f.read(sys.argv[1])


def follows(kind, j, share, back, own):
    same = rng.uniform(0, 2 * np.pi)

    def make(F, d):
        x = F[kind][:, j]                                                          # rank, -1 to 1
        a = (rng.uniform(0, 2 * np.pi) if own else same) + (np.pi * x if not back else 0)
        size = np.sqrt(2) * (np.sqrt(3) * x if back else 1)
        r = np.radians(d["bearing"])
        y = size * (-np.sin(r) * np.cos(a) + np.cos(r) * np.sin(a))                # sideways part of the course at this bearing
        return np.sqrt(share) * y + np.sqrt(1 - share) * rng.normal(size=len(x))
    return make


def run(a):
    global rng
    kind, j, back, share, own, seed = a
    rng = np.random.default_rng(seed)
    T, F = f.table(sys.argv[2], H, "course", follows(kind, j, share, back, own))
    week = T["week"]
    w = 1 / np.sqrt(np.unique(week, return_inverse=True, return_counts=True)[2])[np.unique(week, return_inverse=True)[1]]
    e = {"usual": T["y"], "all": f.foretell(T["y"], np.concatenate(list(F.values()), 1), week, w)}      # as errors() does for all instruments
    return f.against(e, "all", "usual", week, 97.5)


if __name__ == "__main__":
    cases = [(n, k, j, back, share, own) for own in (False, True) for n, k, j in (("strength near the bottom", "echosounder", 0), ("depth of the echo, three hours", "echosounder", 14), ("temperature", "thermometer", 0))
             for back in (False, True) for share in (0.4, 0.2)]
    with Pool(4) as pool:
        for n, k, j, back, share, own in cases:
            r = np.array(pool.map(run, [(k, j, back, share, own, seed) for seed in range(20)]))
            print(f"{n:32s} {'there and back' if back else 'turns':15s} {'own way' if own else 'one way'}  share {share}   instruments {np.median(r[:, 0]):+.0%} ({r[:, 0].min():+.0%} to {r[:, 0].max():+.0%}), "
                  f"interval below 0 in {(r[:, 2] < 0).sum()} of 20", flush=True)
