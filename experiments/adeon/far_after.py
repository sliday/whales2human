"""After the score of far.py: could the test have seen a shared course, and what about the days it left out? Nothing here votes.

    python3 far_after.py control far-control.csv WORK [WORK ...]     pairs of recorders where the shared course is known
    python3 far_after.py whales far-whales.csv far-test.csv.gz far-development.csv.gz WORK [WORK ...]     rhythm, band and level of every whale
    python3 far_after.py files far-files.csv WORK [WORK ...]         size and MD5 of every recording read, from the archive
    python3 far_after.py figure far.png
    python3 far_after.py compare                                     all numbers of the page, from the tables, two minutes
"""
import csv
import json
import pickle
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

import far
import lander

HERE = Path(__file__).resolve().parent
LAST = dict(hat="20191019", chb="20191031", jax="20200112")                   # the next recorder of the site starts


def control(out, works):
    with open(out, "w") as f:
        f.write("station_day,recorder,cosine,drift_1,drift_2\n")
        for w in works:
            files = pickle.load(open(w / "far.pkl", "rb"))["found"][0]
            name = next(iter(files))[0].split(".")[0]
            for d, x in zip(*far.pairs(files)):
                f.write(f"{d},{name},{x[0]:.4f},{x[1]:.3f},{x[2]:.3f}\n")


def whales(out, tables, works):
    where, cal = {}, {}
    for w in works:
        cal[w] = pickle.load(open(w / "far.pkl", "rb"))["cal"]
        where |= {p.stem: p for p in (w / "clicks").glob("*.npz")}
    with open(out, "w") as f:
        f.write("recording,station_day,whale,minutes,clicks,interval_s,centre_khz,snr_db\n")
        for table in tables:
            for (name, day), found in far.read(table)[0].items():
                p = where[name]
                c = cal[p.parent.parent]
                with np.load(p) as z:
                    d, u = lander.directions(z["d"], c, -99)
                t, az = d[:, 0].astype(float), lander.azel(u, c["up"])[0]
                for i, w in enumerate(found):
                    k = (abs(far.turn(az - np.interp(t, w[:, 0], w[:, 1]))) < far.HALF) & (t >= w[0, 0] - far.WINDOW / 2) & (t <= w[-1, 0] + far.WINDOW / 2)
                    gap = np.diff(t[k])
                    gap = gap[(gap > 0.2) & (gap < 3)]
                    f.write(f"{name},{day},{i},{(np.ptp(w[:, 0]) + far.WINDOW) / 60:.1f},{k.sum()},{np.median(gap):.3f},{np.median(d[k, 8]):.2f},{np.median(d[k, 1]):.1f}\n")


def files(out, works):
    api = "https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?"
    with open(out, "w") as f:
        f.write("recording,bytes,md5\n")
        for w in works:
            need = {p.stem for p in (w / "clicks").glob("*.npz")}
            folder = json.loads((w / "index.json").read_text())["deployment"]
            q = dict(prefix=f"adeon/audio/{folder}/audio/", maxResults=1000, fields="nextPageToken,items(name,size,md5Hash)")
            while True:
                with urllib.request.urlopen(api + urllib.parse.urlencode(q), timeout=60) as r:
                    page = json.load(r)
                for x in page.get("items", []):
                    if x["name"].endswith(".flac") and x["name"].split("/")[-1][:-5] in need:
                        f.write(f"{x['name'].split('/')[-1][:-5]},{x['size']},{x['md5Hash']}\n")
                if "nextPageToken" not in page:
                    break
                q["pageToken"] = page["nextPageToken"]


def figure(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    text = (HERE / "far-after.txt").read_text()
    pick = lambda start: next([float(v) for v in l.split(start)[1].replace("(", " ").replace(")", " ").replace("to", " ").split(",")[0].split()] for l in text.splitlines() if l.strip().startswith(start))
    groups = [("Known to share a course", [("BLE, 2018-2019", "control, BLE AMAR384"), ("BLE, 2019-2020", "control, BLE AMAR705")]),
              ("Four other sites", [("2019-2020, seen before the plan", "four sites, 2019-2020 (development)"), ("2018-2019, the planned test", "four sites, 2018-2019, the planned test"),
                                    ("2018-2019, days left out by the plan", "days left out by the plan")])]
    fig, ax = plt.subplots(figsize=(8, 3.9), dpi=200)
    ink, soft, blue, orange = "#1f2328", "#59636e", "#257de0", "#f47230"
    y, ticks = 0.0, []
    for title, group in groups:
        ax.text(-0.78, y, title, color=ink, fontsize=9.5, fontweight="bold", va="center", ha="left")
        y -= 0.85
        for label, key in group:
            s, lo, hi = pick(key)
            c = orange if "test" in label else blue
            ax.plot([lo, hi], [y, y], color=c, lw=2, solid_capstyle="round")
            ax.plot(s, y, "o", color=c, ms=9, mec="white", mew=1.5)
            ax.text(0.89, y, f"{s:+.2f}", color=ink, fontsize=9.5, va="center", ha="right", fontweight="bold" if "test" in label else None)
            ax.text(-0.78, y, label, color=ink if "test" in label else soft, fontsize=9.5, va="center", ha="left")
            y -= 0.85
        y -= 0.35
    ax.axvline(0.0, color="#c5cbd1", lw=1, ymin=0.02, ymax=0.97, zorder=0)
    ax.set_xlim(-0.8, 0.9)
    ax.set_ylim(y + 0.6, 0.6)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8], ["0\nno relation", "0.2", "0.4", "0.6", "0.8"], color=soft, fontsize=9)
    ax.set_xlabel("Do two whales swim the same way? Score, with its 95% interval over station-days", color=soft, fontsize=9, x=0.62)
    ax.set_yticks([])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    fig.tight_layout()
    fig.savefig(out)


def rows(name):
    return list(csv.DictReader(open(HERE / name)))


def compare():
    rng = np.random.default_rng(0)
    used = {}
    for r in rows("far-codas.csv"):
        used.setdefault(r["station_day"], set()).add(r["used_by"])
    early = {r["station_day"] for r in rows("far-spent.csv")}
    season = {k: v for k, v in far.read(HERE / "far-test.csv.gz")[0].items() if k[1][3:] < LAST.get(k[1][:3], "9")}
    before = far.read(HERE / "far-development.csv.gz")[0]
    sets = {"2018-2019": far.pairs(season), "2019-2020": far.pairs(before)}
    c = rows("far-control.csv")
    known = np.array([r["station_day"] for r in c]), np.array([[r["cosine"], r["drift_1"], r["drift_2"]] for r in c], float)

    def show(name, day, x):
        s, q, N, _ = far.agree(day, *x[:, :3].T)
        print(f"  {name:52s} {s:+.2f} ({q[0]:+.2f} to {q[1]:+.2f}), {len(x)} pairs, {len(N)} station-days, {(N > 0).sum()} above 0")

    print("Score")
    for name in ("AMAR384", "AMAR705"):
        m = np.array([r["recorder"] == name for r in c])
        show(f"control, BLE {name}", known[0][m], known[1][m])
        for side, k in (("same side", known[1][:, 0] > 0.5), ("opposite sides", known[1][:, 0] < -0.5)):
            show(f"  plain product, {side}", known[0][m & k], np.c_[np.ones((m & k).sum()), known[1][m & k, 1:]])
    day, x = sets["2018-2019"]
    e = np.array([d in early for d in day])
    codas = np.array(["#1524" in used.get(d, ()) for d in day])
    show("four sites, 2019-2020 (development)", *sets["2019-2020"])
    show("four sites, 2018-2019, the planned test", day[~e], x[~e])
    show("  its days that #1524 used", day[~e & codas], x[~e & codas])
    show("  its days that nobody used", day[~e & ~codas], x[~e & ~codas])
    show("days left out by the plan", day[e], x[e])
    show("all days of 2018-2019", day, x)
    v = far.strangers(season)
    print(f"    strangers for all days: 95% below {np.percentile(v, 95):+.2f}")

    def shuffle(n1, m1, n2, m2):
        N, M, first = np.r_[n1, n2], np.r_[m1, m2], np.r_[np.ones(len(n1), bool), np.zeros(len(n2), bool)]
        gap = lambda k: N[k].sum() / M[k].sum() - N[~k].sum() / M[~k].sum()
        d = gap(first)
        return d, (1 + sum(abs(gap(rng.permutation(first))) >= abs(d) for _ in range(20000))) / 20001

    parts = lambda day, x: far.agree(day, *x[:, :3].T)[2:]
    test, left, dev = parts(day[~e], x[~e]), parts(day[e], x[e]), parts(*sets["2019-2020"])
    print("Difference between groups of station-days, two-sided p from 20,000 shuffles of the days")
    for name, a, b in (("left out minus test", left, test), ("2019-2020 minus test", dev, test), ("2019-2020 minus all days of 2018-2019", dev, parts(day, x))):
        d, p = shuffle(*a, *b)
        print(f"  {name:52s} {d:+.2f}, p {p:.4f}")

    print("Could the test have passed? Days and pairs drawn from BLE, as many as in the test")
    size = np.unique(day[~e], return_counts=True)[1]
    of = {d: np.flatnonzero(known[0] == d) for d in np.unique(known[0])}
    names, scores, held = list(of), [], 0
    for _ in range(1000):
        got = [rng.permutation(of[names[k]])[:n] for k, n in zip(rng.permutation(len(names)), rng.permutation(size))]
        lab = np.repeat(np.arange(len(got)), [len(g) for g in got])
        s, q, _, _ = far.agree(lab, *known[1][np.concatenate(got)].T, reps=400)
        scores.append(s)
        held += q[0] > 0 and s > 0.19
    print(f"  {held / 10:.0f}% of 1,000 draws pass, median score {np.median(scores):+.2f}, {np.mean(np.array(scores) <= 0.06):.1%} at or below +0.06")

    print("Do single whales give a firm drift? First half of a track against the second")
    w = {"2019-2020": before, "test": {k: v for k, v in season.items() if k[1] not in early}, "left out": {k: v for k, v in season.items() if k[1] in early}}
    for name, files in w.items():
        a = np.array([[far.drift(t[: len(t) // 2])[0], far.drift(t[len(t) // 2:])[0]] for v in files.values() for t in v if len(t) >= 8])
        z = np.array([abs(far.drift(t)[0]) for v in files.values() for t in v])
        print(f"  {name:12s} agreement {np.prod(a, 1).sum() / abs(np.prod(a, 1)).sum():+.2f} in {len(a)} whales, {np.mean(z >= 2):.0%} of {len(z)} whales drift by two errors or more")

    print("Same animals? Median (10% to 90%) of whales heard with another one")
    first = {k: 0 for k in w}
    many = {(k[0], i): name for name, files in w.items() for k, v in files.items() if len(v) > 1 for i in range(len(v))}
    got = {}
    for r in rows("far-whales.csv"):
        name = many.get((r["recording"], int(r["whale"])))
        if name:
            got.setdefault(name, []).append([float(r[k]) for k in ("interval_s", "centre_khz", "snr_db")])
    for name in first:
        q = np.percentile(np.array(got[name]), [50, 10, 90], axis=0)
        print(f"  {name:12s} " + ", ".join(f"{what} {a:.{n}f} ({b:.{n}f} to {c:.{n}f})" for what, n, a, b, c in zip(("interval s", "centre kHz", "SNR dB"), (2, 1, 0), *q)) + f", {len(got[name])} whales")


if __name__ == "__main__":
    stage, *a = sys.argv[1:]
    if stage == "control":
        control(a[0], [Path(w) for w in a[1:]])
    elif stage == "whales":
        whales(a[0], [t for t in a[1:] if t.endswith(".csv")], [Path(w) for w in a[1:] if not w.endswith(".csv")])
    elif stage == "files":
        files(a[0], [Path(w) for w in a[1:]])
    elif stage == "figure":
        figure(a[0])
    else:
        compare()
