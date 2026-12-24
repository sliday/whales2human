"""The 60 pictures of the blind look at adeon-trains. No command line: adeon_trains_quality.py --pictures runs it.

22 trains of the table that are no echo, 14 too unsteady to test, 12 laid into another recording (known whales) and 12
made wrong on purpose: 6 mix the clicks of two whales, 6 take random clicks. The direction, by which the program joined
the clicks, is not shown. KEY.csv says which is which and must not be given to the judge.
"""

import csv
from pathlib import Path

import adeon_trains as at
import adeon_trains_quality as quality
import numpy as np
from adeon_clicks import FS, angle

PARTS = (("no", 22), ("untested", 14), ("laid", 12), ("mixed", 6), ("random", 6))


def picture(path, number, x, m):
    """x is channel 1, m the rows of the clicks."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.signal import butter, sosfiltfilt, spectrogram

    t = m[:, 0]
    fig, ax = plt.subplot_mosaic([["a", "a", "c"], ["b", "b", "c"], ["s", "s", "d"]], figsize=(12, 8.2), height_ratios=(1, 0.7, 1.2))
    ax["a"].plot(t[:-1], np.diff(t).clip(0, 3), "k.", ms=4)
    ax["a"].set(ylabel="time to next marked click, s", ylim=(0, 3.05), title=f"{number}: {len(t)} marked clicks")
    ax["b"].plot(t, m[:, 1], "k.", ms=4)
    ax["b"].set(ylabel="dB over noise", xlabel="s from start of file")
    h = sosfiltfilt(butter(3, [1500, 7600], fs=FS, btype="bandpass", output="sos"), x)
    show, power = np.unique(np.linspace(0, len(t) - 1, 36).astype(int)), []
    for k, i in enumerate(show):
        p = round(t[i] * FS)
        w = h[p - 80 : p + 480]
        ax["c"].plot(np.arange(-80, 480) / 16, k - 0.8 * w / abs(w).max(), "k", lw=0.5)
        power.append(10 * np.log10(abs(np.fft.rfft(x[p - 64 : p + 192] * np.hanning(256))) ** 2 + 1e-20))
    ax["c"].set(xlabel="ms from click", ylabel="36 of the clicks, first at top", ylim=(len(show), -1), yticks=[])
    f = np.fft.rfftfreq(256, 1 / FS) / 1000
    ax["d"].fill_between(f, *np.percentile(power, (10, 90), axis=0), color="0.8")
    ax["d"].plot(f, np.median(power, 0), "k")
    ax["d"].set(xlabel="kHz", ylabel="spectrum of a click, dB")
    starts = np.arange(0, len(x) / FS - 15, 5)
    s = starts[np.argmax([((t >= v) & (t < v + 15)).sum() for v in starts])]
    f, u, z = spectrogram(x[int(s * FS) : int((s + 15) * FS)], FS, nperseg=256, noverlap=192)
    z = 10 * np.log10(z + 1e-20)
    ax["s"].pcolormesh(u + s, f / 1000, z, vmin=np.percentile(z, 30), vmax=np.percentile(z, 99.7), cmap="gray_r", rasterized=True)
    v = t[(t >= s) & (t < s + 15)]
    ax["s"].plot(v, np.full(len(v), 8.3), "rv", ms=6, clip_on=False)
    ax["s"].set(xlabel="s from start of file; red marks = clicks of this train", ylabel="kHz", ylim=(0, 8))
    fig.tight_layout()
    fig.savefig(path, dpi=85)
    plt.close(fig)


def one(job):
    kind, out, number, *rest = job
    if kind == "laid":
        for *_, c, _, best, z in quality.laid(rest[0], (rest[1],)):
            if best:
                picture(out / f"{number:02d}.png", number, z[:, 0], c[max(best, key=len)])
                return kind, number, rest[0][1]["path"], rest[1]
        return kind, number, "", ""
    row, m = rest
    picture(out / f"{number:02d}.png", number, at.sound(row)[:, 0], m)
    return kind, number, row["path"], ""


def draw(folder, out, procs):
    out.mkdir(parents=True, exist_ok=True)
    rng, table = np.random.default_rng(60), at.read("trains.csv")
    files = {Path(r["path"]).stem: r for r in at.read("files.csv")}
    number = iter(rng.permutation(60) + 1)
    pick = lambda rows, n: [rows[i] for i in rng.permutation(len(rows))[:n]]  # noqa: E731
    jobs = []
    for kind in ("no", "untested"):
        for r in pick([r for r in table if r["echo"] == kind], dict(PARTS)[kind]):
            jobs.append((kind, out, int(next(number)), files[r["file"]], quality.members(folder, r)))
    for k, j in enumerate(quality.pairs_of(folder, rng, 12)):
        jobs.append(("laid", out, int(next(number)), j, (15, 18, 22)[k % 3]))
    steady, mixed = [r for r in table if r["echo"] == "no" and int(r["clicks"]) >= 60], 0
    for r in pick(steady, len(steady)):
        for q in (q for q in steady if q["file"] == r["file"] and q is not r):
            a, b = quality.members(folder, r), quality.members(folder, q)
            lo, hi = max(a[0, 0], b[0, 0]), min(a[-1, 0], b[-1, 0])
            m = np.concatenate([v[(v[:, 0] >= lo) & (v[:, 0] <= hi)] for v in (a, b)])
            if len(m) >= 120 and mixed < 6 and angle(at.middle(a[:, 4:]), at.middle(b[:, 4:])) >= at.NEAR:
                m = m[rng.random(len(m)) < 0.5]
                jobs.append(("mixed", out, int(next(number)), files[r["file"]], m[np.argsort(m[:, 0])]))
                mixed += 1
                break
        if mixed == 6:
            break
    for r in pick(steady, 6):
        c = np.load(folder / f"{r['file']}.npy")
        c = c[(c[:, 0] >= float(r["start_s"])) & (c[:, 0] <= float(r["end_s"]))]
        jobs.append(("random", out, int(next(number)), files[r["file"]], c[np.sort(rng.permutation(len(c))[: int(r["clicks"]) // 2])]))
    with at.pool(procs) as p:
        key = p.map(one, jobs, chunksize=1)
    with (out / "KEY.csv").open("w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows([("kind", "picture", "path", "level_db"), *sorted(key, key=lambda k: k[1])])
