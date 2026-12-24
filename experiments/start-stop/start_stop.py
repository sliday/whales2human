"""Do hunting sperm whales start and stop clicking together?

    python3 start_stop.py clicks recordings.csv WORK      from the audio: clicks with directions, one file for each recording, the sound is not kept
    python3 start_stop.py events WORK YEAR                starts and stops of every whale, written to YEAR-events.csv and YEAR-recordings.csv
    python3 start_stop.py score YEAR [YEAR ...]           the rules of plan.md
    python3 start_stop.py plant YEAR [YEAR ...]           the same score with added starts that follow another whale's
    python3 start_stop.py figure OUT.png YEAR [YEAR ...]

A start: at least 25 s of clicking in the next minute after a minute without clicks. A stop is the reverse."""
import csv
import json
import re
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "adeon"))
import lander

BIN, MINUTE = 5, 12                  # s, steps
MARGIN = 0.03                        # added starts for every start
FOLDER = dict(AMAR511="aeon1/aeon_aeon1_amar511", AMAR700="aeon1-nec/aeon_aeon1-nec_amar700", AMAR370="aeon1-nec/aeon_aeon1-nec_amar370")
KINDS = (("start", "start", "a start and another whale's start"), ("stop", "stop", "a stop and another whale's stop"), ("stop", "start", "a stop, then another whale's start"))
turn = lambda x: (x + 180) % 360 - 180


def whales(t, az):
    """Click times of every direction with hunting clicks, 13 degrees apart or more"""
    g, out = np.arange(-180, 180, 1.0), []
    n = (abs(turn(az[:, None] - g)) < 6).sum(0)
    while n.max() >= 30:
        c = g[n.argmax()]
        x = np.sort(t[abs(turn(az - c)) < 6])
        d = np.diff(x)
        if ((d > 0.25) & (d < 1.6)).sum() >= 20:
            out.append((c, x))
        n[abs(turn(g - c)) < 13] = 0
    return out


def recording(a):
    path, cal = a
    z = np.load(path)
    d, noise = z["d"], z["noise"]
    steps = len(noise) // BIN
    noise = np.median(noise[:steps * BIN].reshape(steps, BIN), 1) if steps else noise
    if len(d):
        d, u = lander.directions(d, cal, 11.8)
    if len(d) < 40 or steps < 2 * MINUTE + 1:
        return path.stem, steps, 0, []
    W, out = whales(d[:, 0].astype(float), lander.azel(u, cal["up"])[0]), []
    for i, (c, x) in enumerate(W):
        n = np.histogram(x, np.arange(steps + 1) * BIN)[0] >= 2
        for k in range(MINUTE, steps - MINUTE):
            a, b = slice(k - MINUTE, k), slice(k, k + MINUTE)
            if n[k] and not n[a].any() and n[b].sum() >= 5 and noise[a].mean() < noise[b].mean() + 0.7:      # the silence is no louder than the clicking
                out.append((i, c, "start", k))
            if n[k - 1] and not n[b].any() and n[a].sum() >= 5 and noise[b].mean() < noise[a].mean() + 0.7:
                out.append((i, c, "stop", k))
    return path.stem, steps, len(W), out


def events(work, year):
    cal = {k: np.array(v) for k, v in json.loads((HERE / "array.json").read_text())[year].items()}
    with Pool(4) as p:
        rows = p.map(recording, [(f, cal) for f in sorted(Path(work).glob("clicks/*.npz"))], chunksize=20)
    with open(HERE / f"{year}-recordings.csv", "w") as f, open(HERE / f"{year}-events.csv", "w") as g:
        f.write("recording,steps_of_5s,whales\n")
        g.write("recording,whale,bearing,kind,step\n")
        for name, steps, n, out in rows:
            f.write(f"{name},{steps},{n}\n")
            g.writelines(f"{name},{i},{c:.0f},{kind},{k}\n" for i, c, kind, k in out)
    print(year, len(rows), "recordings,", sum(r[2] > 1 for r in rows), "with two whales or more,", sum(len(r[3]) for r in rows), "starts and stops")


# ------------------------------------------------------------------ the score
def read(years):
    out = []
    for y in years:
        E = {}
        for r in csv.DictReader(open(HERE / f"{y}-events.csv")):
            E.setdefault(r["recording"], []).append((int(r["whale"]), r["kind"], int(r["step"])))
        for r in csv.DictReader(open(HERE / f"{y}-recordings.csv")):
            if int(r["whales"]) > 1 and r["recording"] in E:
                d = re.search(r"(\d{4})(\d\d)(\d\d)T", r["recording"]).groups()
                out.append((int(np.datetime64("-".join(d)).astype(int)) // 7, int(r["steps_of_5s"]), E[r["recording"]]))
    return out


def lags(R, first, second):
    """Every event of the first kind with every event of the second kind of another whale: week, steps between them, and the chance that a moment
    drawn at random in the part of the recording where events can be seen falls into each of 12 steps around the first"""
    out = []
    for week, steps, e in R:
        lo, hi = MINUTE, steps - MINUTE
        for i, a, p in e:
            for j, b, q in e:
                if a == first and b == second and i != j:
                    out.append((week, q - p, p, lo, hi))
    return np.array(out)


def excess(R, first, second, window=MINUTE):
    """Pairs within a minute beyond chance, for every event of the first kind. For two events of one kind a pair counts once, for the earlier one."""
    x = lags(R, first, second)
    near = (x[:, 1] >= 0) & (x[:, 1] < window)
    chance = (np.minimum(x[:, 4], x[:, 2] + window) - x[:, 2]) / (x[:, 4] - x[:, 3])
    if first == second:                                                       # both at one step appear twice
        near = near * np.where(x[:, 1] == 0, 0.5, 1)
        chance = chance - 0.5 / (x[:, 4] - x[:, 3])
    own = np.array([(w, sum(k == first for _, k, _ in e)) for w, _, e in R])
    weeks = np.unique(own[:, 0])
    f = lambda w, v: np.bincount(np.searchsorted(weeks, w), v, len(weeks))
    A, B, N = f(x[:, 0], near), f(x[:, 0], chance), f(own[:, 0], own[:, 1])
    k = np.random.default_rng(0).integers(0, len(weeks), (4000, len(weeks)))
    c = np.percentile((A - B)[k].sum(1) / N[k].sum(1), [2.5, 97.5])
    return (A - B).sum() / N.sum(), c, A.sum(), B.sum(), int(N.sum()), len(weeks)


def score(years):
    R = read(years)
    print(f"{', '.join(years)}: {len(R)} recordings with two whales or more and a start or stop")
    for a, b, name in KINDS:
        s, c, seen, chance, n, w = excess(R, a, b)
        print(f"  {name:38s} {100 * s:+.1f} in 100  95% [{100 * c[0]:+.1f}, {100 * c[1]:+.1f}]  {seen:.0f} pairs within a minute, {chance:.0f} by chance, {n} {a}s, {w} weeks")
        print("    ->", "INDEPENDENT, fewer than 3 in 100" if c[0] > -MARGIN and c[1] < MARGIN else "TOGETHER" if c[0] > 0 else "APART" if c[1] < 0 else "open")
    print("Without a vote")
    for window, t in ((3, "15 s"), (6, "30 s"), (24, "2 minutes")):
        print(f"  within {t:10s}", "  ".join(f"{a}-{b} {100 * s:+.1f} ({100 * c[0]:+.1f} to {100 * c[1]:+.1f})" for a, b, _ in KINDS for s, c, *_ in [excess(R, a, b, window)]))


def plant(years):
    R = read(years)
    for share in (0.02, 0.04, 0.06, 0.1):
        r = []
        for seed in range(60):
            g, Q = np.random.default_rng(seed), []
            for week, steps, e in R:
                new = list(e)
                for i, kind, k in e:
                    if kind == "start" and g.random() < share:
                        q = k + int(g.integers(0, MINUTE))
                        if q < steps - MINUTE:
                            new.append((-1 - i, "start", q))
                Q.append((week, steps, new))
            s, c, *_ = excess(Q, "start", "start")
            r.append((s, c[0] > 0, c[0] > -MARGIN and c[1] < MARGIN))
        r = np.array(r)
        print(f"  {share:.0%} of the starts are followed by another whale's within a minute: {100 * r[:, 0].mean():+.1f} in 100, interval above 0 in {r[:, 1].mean():.0%}, called independent in {r[:, 2].mean():.0%}")


def figure(out, years):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    R = read(years)
    ink, soft, blue, orange = "#1f2328", "#59636e", "#257de0", "#f47230"
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.7), dpi=200, sharey=True)
    for ax, (a, b, _), title in zip(axes, KINDS, ("Start after a start", "Stop after a stop", "Start after a stop")):
        x = lags(R, a, b)
        edges = np.arange(-24, 25, 3)
        seen = np.histogram(x[x[:, 1] < edges[-1], 1], edges)[0]
        q = x[:, 2][:, None] + edges[None]
        chance = (np.diff(np.clip(q, x[:, 3:4], x[:, 4:5]), axis=1) / (x[:, 4] - x[:, 3])[:, None]).sum(0)
        t = (edges[:-1] + 1.5) * BIN
        ax.axvline(0, color="#c5cbd1", lw=1, zorder=0)
        ax.vlines(t, seen - 1.96 * np.sqrt(seen), seen + 1.96 * np.sqrt(seen), color=blue, lw=2)
        ax.plot(t, seen, "o", color=blue, ms=6, mec="white", mew=1, label="heard")
        ax.plot(t, chance, color=orange, lw=2, label="by chance")
        ax.set_title(title, color=ink, fontsize=10.5, loc="left")
        ax.set_xticks([-120, -60, 0, 60, 120], ["-2 min", "-1", "0", "1", "2 min"], color=soft, fontsize=9)
        ax.tick_params(length=0, labelcolor=soft, labelsize=9)
        ax.set_ylim(0, 450)
        for k in ax.spines.values():
            k.set_visible(False)
    axes[0].set_ylabel("Pairs of whales in 15 s", color=soft, fontsize=9)
    axes[0].legend(frameon=False, fontsize=9.5, labelcolor=ink, loc="lower left")
    fig.tight_layout()
    fig.savefig(out)


# ------------------------------------------------------------------ from the audio
def clicks(a):
    name, target = a
    amar = name.split(".")[0]
    if not target.exists():
        x = lander.load(f"aeon/audio/{FOLDER[amar]}.1-2-3-4.16000/audio/{name}.{'wav' if amar == 'AMAR511' else 'flac'}")
        silent, nf = lander.quiet(x, lander.SOS)
        d = np.zeros((0, 10))
        if not silent:
            d, nf = lander.detect(x)
            d = lander.usable(d)
        np.savez(target, d=d.astype("f4"), noise=(10 * np.log10(nf + 1e-20)).astype("f4"))


if __name__ == "__main__":
    what, *a = sys.argv[1:]
    if what == "clicks":
        (Path(a[1]) / "clicks").mkdir(parents=True, exist_ok=True)
        with Pool(4) as p:
            p.map(clicks, [(r["recording"], Path(a[1]) / "clicks" / (r["recording"] + ".npz")) for r in csv.DictReader(open(a[0]))], chunksize=4)
    elif what == "events":
        events(*a)
    elif what == "figure":
        figure(a[0], a[1:])
    else:
        {"score": score, "plant": plant}[what](a)
