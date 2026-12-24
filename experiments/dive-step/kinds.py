"""After the score, asked by @DenisSergeevitch in review: is a follower noticed as often on the recorders of 2017-2018, which sample at 8 kHz? And two
recorders stood at BLE on the same days, one read for the plan and one for the test.

    python3 kinds.py plant planted-kinds.csv NAME=tracks.pkl=WORK [...]     2,000 followers laid into each recorder as in plant.py
    python3 kinds.py blind blind-kinds.csv NAME=tracks.pkl=WORK [...]       whales laid in where they were, as in blind.py: is one missed when another leaves with it?
    python3 kinds.py power test.csv.gz planted-kinds.csv                    the table of the plan, every whale with the losses of its own kind of recorder
    python3 kinds.py days test.csv.gz development.csv.gz planted-kinds.csv  the score without the shared dates, and with one day for both recorders"""
import csv
import sys
from multiprocessing import Pool

import numpy as np

import plant as P
import step as S

MANY = 2000
SLOW = ("ble508", "ble501", "wil379", "wil511", "sav505", "sav510")        # 8 kHz, 2017-2018. All others 16 kHz
HABITS = (0, 0.05, 0.1, 0.15, 0.2, 0.3)


def plant(out, sources, blind=False):
    with open(out, "w") as f:
        f.write("recorder,behind,off\n")
        for s in sources:
            name, tracks, work = s.split("=")
            P.start(tracks, work)
            A, rng, jobs = P.G["all"], np.random.default_rng(3 if blind else 1), []
            while len(jobs) < MANY:
                h, g = rng.integers(len(A), size=2)
                x, y = A[h][2], A[g][2]
                if blind and A[h][0].split(".")[1][:8] != A[g][0].split(".")[1][:8] and min(x[9], y[9]) - max(x[8], y[8]) >= S.OVER and abs(x[0] - y[0]) < 60 * S.FAR:
                    jobs.append((h, g, y[0] - x[0], rng.uniform(30, 330)))
                elif not blind and A[h][0] != A[g][0]:
                    jobs.append((h, g, rng.uniform(0, P.BEHIND), rng.uniform(30, 330)))
            with Pool(4, P.start, (tracks, work)) as p:
                r = np.array(p.map(P.one, jobs, chunksize=5))
            f.write("".join(f"{name},{j[2]:.1f},{v:.1f}\n" for j, v in zip(jobs, r)))
            ok, lag = np.isfinite(r), abs(np.array([j[2] for j in jobs])) / 60
            if blind:
                m = lag < S.NEAR
                print(f"  {name}: {m.sum()} within 3 min of another's leaving, {ok[m].mean():.0%} found. {(~m).sum()} from 3 to 20 min, {ok[~m].mean():.0%} found", flush=True)
            else:
                print(f"  {name}: {len(A)} whales on their way down, {MANY} followers planted, {ok.mean():.0%} noticed. "
                      f"Moment off by {np.nanmedian(abs(r)):.0f} s in the middle, more than a minute in {np.mean(abs(r[ok]) > 60):.0%}", flush=True)


def kind(d):
    return np.isin(np.char.partition(d["file"], " ")[:, 0], SLOW).astype(int)


def losses(path):
    """[16 kHz, 8 kHz], recorders of one kind weighing the same"""
    x = [(r["recorder"] in SLOW, float(r["behind"]), float(r["off"])) for r in csv.DictReader(open(path))]
    return [np.array([q[1:] for q in x if q[0] == k]) for k in (False, True)]


def power(d, lost, runs=400):
    rng, n = np.random.default_rng(2), len(d["left"])
    of, out = kind(d), {}
    for habit in HABITS:
        rows = []
        for k in range(runs):
            # moments anew as in plant.py, but from a whale of the same kind of recorder
            e, q = {a: v.copy() for a, v in d.items()}, np.arange(n)
            for s in (0, 1):
                q[of == s] = rng.permutation(q[of == s])
            for a in ("left", "start", "end"):
                e[a] = d[a][q]
            f = np.flatnonzero(rng.random(n) < habit)
            z = np.array([lost[of[i]][rng.integers(len(lost[of[i]]))] for i in f]).reshape(-1, 2)
            f, z = f[np.isfinite(z[:, 1])], z[np.isfinite(z[:, 1])]
            new = {a: np.r_[v, v[f]] for a, v in e.items()}
            new["left"][n:] += z.sum(1)
            new["bearing"][n:] += rng.uniform(30, 330, len(f))
            v, c = S.excess(new, *S.pairs(new), 500, k)[:2]
            rows.append((v, *c))
        v = np.array(rows)
        out[habit] = v[:, 0].mean()
        print(f"    habit {habit:.0%}: score {v[:, 0].mean():+.1f}, interval above 0 in {np.mean(v[:, 1] > 0):.0%}, upper end in the middle {np.median(v[:, 2]):+.1f}", flush=True)
    return out


def verdict(d, name, bar):
    v, c, a, b, n, days = S.excess(d, *S.pairs(d))
    ends = [np.percentile([S.excess(d, *S.pairs(d), seed=s)[1][1] for s in range(20)], q) for q in (0, 100)]
    say = " · ".join(f"{h:.0%} {'excluded' if ends[1] < bar[h] else 'open'} ({bar[h]:+.1f})" for h in HABITS[1:])
    print(f"  {name:46s} {v:+.1f} ({c[0]:+.1f} to {c[1]:+.1f}), {a} pairs against {b:.1f}, {n} whales, {days} days. Upper end {ends[0]:+.1f} to {ends[1]:+.1f} over 20 seeds\n      {say}")


if __name__ == "__main__":
    how = sys.argv[1]
    if how in ("plant", "blind"):
        plant(sys.argv[2], sys.argv[3:], how == "blind")
        sys.exit()
    test, lost = S.load(sys.argv[2]), losses(sys.argv[-1])
    of = kind(test)
    whole = lambda m: S.only(test, m)
    if how == "power":
        for name, m in (("all, every whale with its own kind", of >= 0), ("8 kHz", of == 1), ("16 kHz", of == 0)):
            print(f"  {name}: {m.sum()} whales, {len(S.pairs(whole(m))[0])} pairs")
            verdict(whole(m), name, power(whole(m), lost))
    else:
        dev = S.load(sys.argv[3])
        site = lambda d: np.array([f[:3] + f.split()[1][:8] for f in d["file"]])
        both = np.isin(site(test), site(dev))
        print(f"  dates of the test on which the plan had a recorder at the same place: {', '.join(sorted(set(site(test)[both].tolist())))}")
        print(f"  {both.sum()} whales and {both[S.pairs(test)[0]].sum()} pairs of the test")
        left = whole(~both)
        print(f"  without them: {len(left['left'])} whales, {len(S.pairs(left)[0])} pairs")
        verdict(left, "without the shared dates", power(left, lost))
        for d, name in ((test, "test"), ({k: np.concatenate([test[k], dev[k]]) for k in test}, "test and development, a date is one day")):
            d = dict(d, day=site(d))
            v, c, a, b, n, days = S.excess(d, *S.pairs(d))
            print(f"  {name:46s} {v:+.1f} ({c[0]:+.1f} to {c[1]:+.1f}), {a} pairs against {b:.1f}, {n} whales, {days} days")
