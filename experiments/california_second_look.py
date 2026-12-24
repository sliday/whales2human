"""Usage: python3 -s -E experiments/california_second_look.py                          the published counts, from the tables beside it
       python3 -s -E experiments/california_second_look.py DATA_DIR S19A.csv [--procs 2]   the experiment again, from the sound

The second look at the nine leads (california-codas-leads-rule.md): 9 leads, 18 real codas put into buoy sound, 18 rejected runs
and 9 empty places, shuffled (seed 1507), measured alike and drawn on 18 numbered sheets.
With DATA_DIR (holding held-out/*.npz of california_codas.py) it fetches 51 buoy files and the S07 clips, writes the tables, the
item sounds and the sheets to DATA_DIR/second-look, and says whether they equal the committed ones. It judges nothing: the marks
in california-codas-leads-marks.csv are those of the one reading (california-codas-leads-reader.md).
Choice of items, planting, measures and drawing are those of the first run. New after review: voices(), the item table, and goes_on(),
which looks for a train without the finder's correlation cut and can turn parts B and E from 1 to 0.
Needs numpy, scipy, the flac command, and matplotlib for the sheets.
"""

import argparse
import csv
import hashlib
import multiprocessing
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, find_peaks, resample_poly, sosfiltfilt

import array_codas as ac
import california_codas as ca

HERE = Path(__file__).parent
ITEMS, MARKS, VOICES = (HERE / f"california-codas-leads-{n}.csv" for n in ("items", "marks", "voices"))
FS, SEED, SPAN = ca.FS, 1507, 11.0  # s: no two windows of the sheets overlap
LEADS = ["99", "379", "223", "181", "328", "132", "249", "68", "232"]
NEIGHBOUR = ("181", "330")  # a lead, and the proposed run just before it
S07 = "https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
CLIPS = "fdf5dfac3047253d3353416658b7c0d9fc0722d092c9089d408717bf8def6aa4"  # SHA-256 of the 18 clip numbers, sorted, one space between
KINDS = {"lead": "leads", "real": "real codas put in (S07)", "failed": "rejected, wrong rhythm", "refused": "rejected by both readers", "empty": "empty places"}


def rd(path):
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def stem(r):
    return ca.table(Path(), r).stem


def get(url, path):
    if not path.exists():
        with urllib.request.urlopen(url, timeout=120) as f:
            raw = f.read()
        path.write_bytes(raw)
    return path


def tag_codas(table, folder):
    """Unclipped codas of 4 to 10 clicks not made by the wearer, 2 March 2015. S07 clips joined to S19A as in #748."""
    if hashlib.sha256(table.read_bytes()).hexdigest() != S19A:
        raise SystemExit(f"{table} is not the S19A version of SOURCES.md")
    rows, first = rd(table)[:218], {}
    for i, r in enumerate(rows):
        first.setdefault(r["REC"], i)
    order = sorted(range(218), key=lambda i: (first[rows[i]["REC"]], int(rows[i]["Whale"]), i))
    out = []
    for c, i in zip([c for c in range(1204, 1423) if c != 1390], order, strict=True):
        r = rows[i]
        n = int(r["nClicks"])
        if float(r["Focal"]) != 0 or not 4 <= n <= 10:
            continue
        fs, w = wavfile.read(get(f"{S07}{c}.wav", folder / f"{c}.wav"))
        w = w[:, 0] if w.ndim > 1 else w
        assert abs(len(w) / fs - 1 - float(r["Duration"])) < 2 / fs + 1e-6, c
        full = np.iinfo(w.dtype).max if w.dtype.kind == "i" else 1.0
        g = np.gcd(FS, fs)
        x = resample_poly(w.astype(float), FS // g, fs // g)
        x = sosfiltfilt(butter(4, 1000, "highpass", fs=FS, output="sos"), x)
        t = 0.5 + np.cumsum([0.0] + [float(r[f"ICI{k}"]) for k in range(1, n)])
        e = np.convolve(ac.bandpass(x[None])[0] ** 2, np.ones(25) / 25, "same")
        at = [int(v * FS) - 150 + int(np.argmax(e[int(v * FS) - 150 : int(v * FS) + 150])) for v in t]
        if np.abs(w).max() < 0.98 * full:
            out.append({"clip": c, "snr": float((10 * np.log10(e[at] / np.median(e))).min()), "at": at, "x": x, "e": e[at]})
    return out


def cleanest(table, folder):
    """The 18 codas whose weakest click stands highest over the clip's median. Their clip numbers are not published."""
    tags = sorted(tag_codas(table, folder), key=lambda t: -t["snr"])[:18]
    if hashlib.sha256(" ".join(str(c) for c in sorted(t["clip"] for t in tags)).encode()).hexdigest() != CLIPS:
        raise SystemExit("these are not the 18 codas of the first run")
    return tags


def choose(data, table, out):
    """The 54 items in the order of the sheets. Every random draw is made here, in the order of the first run."""
    rng = np.random.default_rng(SEED)
    key = {r["number"]: r for r in rd(HERE / "california-codas-held-out-key.csv")}
    m1, m2 = ({r["number"]: r["mark"] for r in rd(HERE / f"california-codas-held-out-marks{s}.csv")} for s in ("", "-2"))
    stems = sorted(stem(r) for r in ca.listed() if r["part"] == "held-out")
    if missing := [s for s in stems if not (data / "held-out" / f"{s}.npz").exists()]:
        raise SystemExit(f"{len(missing)} held-out tables are missing; run california_codas.py DATA_DIR --search held-out")

    def rows_of(s):
        with np.load(data / "held-out" / f"{s}.npz") as z:
            return z["codas"], [np.array(g.split(), float) / 1000 for g in z["gaps"]], float(z["seconds"]), z["c"]

    def run(kind, lead, s, i, q, gaps):
        used[s].append((q[0], q[1]))
        times = (q[0] + np.r_[0, np.cumsum(gaps)]).tolist()
        return {"kind": kind, "lead": lead, "file": s, "row": i, "start": q[0], "end": q[1], "delay": q[3], "level": q[4], "times": times}

    used, items = defaultdict(list), []

    def free(s, a, b):
        return all(b + SPAN < p - SPAN or a - SPAN > q + SPAN for p, q in used[s])

    for n in LEADS:
        s, i = key[n]["file"], int(key[n]["row"])
        q, g, _, _ = rows_of(s)
        items.append(run("lead", n, s, i, q[i], g[i]))
    for n, k in key.items():  # nothing hidden may overlap another run that a reader called a coda
        if k["kind"] == "likely" and n not in LEADS and "coda" in (m1[n], m2[n]):
            q = rows_of(k["file"])[0][int(k["row"])]
            used[k["file"]].append((q[0], q[1]))
    leads = list(items)

    def near(s, it):  # same encounter first, then same survey
        return s[:2] != it["file"][:2], s.split("-")[2][:4] != it["file"].split("-")[2][:4]

    no = {(k["file"], int(k["row"])) for n, k in key.items() if k["kind"] == "likely" and m1[n] == m2[n] == "no"}
    rejected = {"failed": [], "refused": []}
    for s in stems:
        q, g, _, _ = rows_of(s)
        for i, r in enumerate(q):
            if (s, i) in no:
                rejected["refused"].append((s, i, r, g[i]))
            elif not r[12] and r[6] >= ca.ALIKE and r[7] <= ca.LEVEL_ONE and r[8] <= ca.LOW and r[11] and not r[10] and r[2] <= 10:
                rejected["failed"].append((s, i, r, g[i]))
    for it in leads:
        for what, pool in rejected.items():
            for j in sorted(rng.permutation(len(pool)), key=lambda j: near(pool[j][0], it)):
                s, i, r, g = pool[j]
                if free(s, r[0], r[1]):
                    items.append(run(what, it["lead"], s, i, r, g))
                    break

    def place(it, length):
        for s in sorted(rng.permutation(stems), key=lambda s: near(s, it)):
            for a in rng.uniform(3, rows_of(s)[2] - 5 - length, 20):
                if free(s, a, a + length):
                    used[s].append((a, a + length))
                    return str(s), float(a)

    tags = cleanest(table, out)
    for it, t in zip(sorted([it for it in leads for _ in range(2)], key=lambda it: -it["level"]), tags, strict=True):  # the cleanest to the loudest
        length = (t["at"][-1] - t["at"][0]) / FS
        s, a = place(it, length)
        delay = float(np.clip(it["delay"] + rng.uniform(-1, 1), -5.5, 5.5))
        times = [a + (p - t["at"][0]) / FS for p in t["at"]]
        items.append({"kind": "real", "lead": it["lead"], "file": s, "start": a, "end": a + length, "delay": delay, "level": it["level"], "times": times, "tag": t})
        items[-1]["echo"] = bool(rng.random() < 0.5)
    for it in leads:
        length = it["end"] - it["start"]
        s, a = place(it, length)
        c = rows_of(s)[3]
        inside = c[(c[:, 0] > a) & (c[:, 0] < a + length), 2]
        delay = float(rng.choice(inside)) if len(inside) else it["delay"]
        items.append({"kind": "empty", "lead": it["lead"], "file": s, "start": a, "end": a + length, "delay": delay, "level": 0.0, "times": []})
    items = [items[i] for i in rng.permutation(len(items))]
    for number, it in enumerate(items, 1):
        it["number"] = number
        if it["kind"] == "real":
            it["late"] = rng.uniform(0.02, 0.12)
            it["copy_delay"] = float(np.clip(-it["delay"] + rng.uniform(-1, 1), -5.5, 5.5))
    s, i = key[NEIGHBOUR[1]]["file"], int(key[NEIGHBOUR[1]]["row"])
    q, g, _, _ = rows_of(s)
    lead = next(it for it in items if it["lead"] == NEIGHBOUR[0] and it["kind"] == "lead")
    assert s == lead["file"]
    lead["neighbour"] = (q[i, 0] + np.r_[0, np.cumsum(g[i])]).tolist(), float(q[i, 3])
    return items


def shifted(w, d):
    return np.fft.irfft(np.fft.rfft(w) * np.exp(-2j * np.pi * np.fft.rfftfreq(len(w), 1 / FS) * d), len(w))


def plant(x, it):
    """Each click of a tag coda with its own pulses at the lead's level, and in half of them an upside-down later copy."""
    t, y = it["tag"], ac.bandpass(x)
    a, b = int(it["start"] * FS), int(it["end"] * FS)
    noise = np.median(np.convolve(y[0, max(0, a - FS) : b + FS] ** 2, np.ones(25) / 25, "same"))
    gain = np.sqrt(noise * 10 ** (it["level"] / 10) / np.median(t["e"]))
    copies = [(0.0, it["delay"], 1.0)] + ([(it["late"], it["copy_delay"], -0.5)] if it["echo"] else [])
    for p, time in zip(t["at"], it["times"], strict=True):
        w = t["x"][p - 60 : p + 700].copy()
        w[:30] *= np.linspace(0, 1, 30)
        w[150:] *= np.exp(-np.arange(610) / 200) * np.linspace(1, 0, 610)
        w = np.r_[np.zeros(500), w * gain, np.zeros(500)]
        for lag, d, g in copies:
            for ch, dd in ((0, 0.0), (1, d / 1000)):
                k = int((time + lag) * FS) - 560
                if 0 <= k and k + len(w) < x.shape[1]:
                    x[ch, k : k + len(w)] += (g * shifted(w, dd)).astype(np.float32)


def corr(y, times):
    """Median correlation over all pairs of clicks, on the first hydrophone."""
    cut = [y[0, p - 60 : p + 60] for p in (int(round(t * FS)) for t in times)]
    v = [ac.match(cut[i][20:100], cut[j])[1] for i in range(len(cut)) for j in range(i)]
    return float(np.median(v)) if v else 0.0


def alike(y, c, times, delay, level):
    """The clicks' likeness and the 95th percentile of random sets of like level (4 dB) at other delays of the file."""
    ok = c[(np.abs(c[:, 2] - delay) > 0.5) & (np.abs(c[:, 1] - level) <= 4)]
    ok = ok[(ok[:, 0] > 0.01) & (ok[:, 0] < y.shape[1] / FS - 0.01)]
    if len(ok) < 2 * len(times):
        return corr(y, times), None
    rng = np.random.default_rng(1)
    return corr(y, times), float(np.percentile([corr(y, rng.choice(ok[:, 0], len(times), False)) for _ in range(300)], 95))


def peaks(y):
    """Energy peaks of each hydrophone by itself (s, dB over noise): the finder's threshold, no waveform compared."""
    out = []
    for ch in (0, 1):
        snr = ac.energy(y, (ch,))[0]
        p, _ = find_peaks(snr, height=ac.LEVEL, distance=int(0.001 * FS))
        out.append((p / FS, 10 * np.log10(snr[p])))
    return out


def pairs(tops, delay, level):
    """Times of the peaks within 6 dB of a level on both hydrophones at one delay (0.2 ms), one per ac.MERGE."""
    (t, a), (u, b) = tops
    i = np.clip(np.searchsorted(u, t + delay / 1000), 1, len(u) - 1)
    i -= t + delay / 1000 - u[i - 1] < u[i] - t - delay / 1000
    kept = []
    for v in t[(np.abs(u[i] - t - delay / 1000) <= 0.0002) & (np.abs(a - level) <= 6) & (np.abs(b[i] - level) <= 6)]:
        if not kept or v - kept[-1] >= ac.MERGE:
            kept.append(v)
    return np.array(kept)


def chain(t, row):
    """The most clicks that carry a row on, before and after it, in steps within 20% of its median gap or of twice that."""
    usual, out = np.median(np.diff(row)), []
    for sign, at in ((-1, row[0]), (1, row[-1])):
        k = np.sort(sign * t)
        k = np.r_[sign * at, k[k > sign * at + 0.005]]
        n, last = np.full(len(k), -1), np.zeros(len(k), int)
        n[0] = 0
        for i in range(1, len(k)):
            d = (k[i] - k[:i]) / usual
            for j in np.flatnonzero(((np.abs(d - 1) <= 0.2) | (np.abs(d - 2) <= 0.2)) & (n[:i] >= 0)):
                if n[j] >= n[i]:
                    n[i], last[i] = n[j] + 1, j
        way = [int(n.argmax())]
        while way[-1]:
            way.append(last[way[-1]])
        out.append(sign * k[way[-2::-1]])
    return out


def goes_on(tops, row, delay, level):
    """Whether a row is a piece of a train, without the finder's correlation cut: the clicks before and after that carry it on,
    the 95th percentile of their number at other delays, and whether there are at least 3 and more than that."""
    before, after = chain(pairs(tops, delay, level), row)
    others = [d for d in np.arange(-60, 61) / 10 if abs(d - delay) > 0.5]
    chance = float(np.percentile([sum(map(len, chain(pairs(tops, d, level), row))) for d in others], 95))
    n = len(before) + len(after)
    return before, after, chance, n >= 3 and n > chance


def measure(y, c, it):
    """Parts A to E of the rule."""
    d = it["delay"]
    inside = (c[:, 0] > it["start"] - 0.005) & (c[:, 0] < it["end"] + 0.005)
    row = c[inside & (np.abs(c[:, 2] - d) <= 0.15)]
    if len(row):
        d = np.median(row[:, 2])
        row = c[inside & (np.abs(c[:, 2] - d) <= 0.15)]
    if it["times"] and len(row):
        row = row[[min(abs(t - np.array(it["times"]))) < 0.004 for t in row[:, 0]]]
    expected = len(it["times"]) or 4
    m = {"found": len(row), "whole": int(len(row) >= expected), "row": row[:, 0].tolist(), "delay": float(d)}
    if len(row) < 3:
        return m | dict.fromkeys("ABCDE", 0)
    gaps, level = np.diff(row[:, 0]), np.median(row[:, 1])
    near = np.abs(c[:, 2] - d) <= 0.15
    out = c[near & (c[:, 1] >= level - 6) & ((c[:, 0] < row[0, 0] - 0.005) | (c[:, 0] > row[-1, 0] + 0.005)), 0]
    quiet = min([row[0, 0] - t for t in out if t < row[0, 0]] + [t - row[-1, 0] for t in out if t > row[-1, 0]], default=99)
    same, chance = alike(y, c, row[:, 0], d, level)
    on = 0
    for a, b in ((row[0, 0] - 10, row[0, 0] - 0.005), (row[-1, 0] + 0.005, row[-1, 0] + 10)):
        t = c[near & (c[:, 0] > a) & (c[:, 0] < b), 0]
        on += int((np.abs(np.diff(t) / np.median(gaps) - 1) < 0.2).sum())
    before, after, usual, train = goes_on(peaks(y), row[:, 0], d, level)
    if train:
        quiet = min([quiet, *(row[0, 0] - before[:1]), *(after[:1] - row[-1, 0])])
    parts = (len(row) >= max(4, expected) and row[:, 2].std() <= 0.05, quiet > 2 * gaps.max(), bool(chance) and same >= chance, row[:, 1].std() <= 3, on < 3 and not train)
    return m | {"level_found": float(level), "going_on": on, "joined": len(before) + len(after), "joined_chance": usual} | dict(zip("ABCDE", map(int, parts), strict=True))


def voice(y, c, row, times):
    """One other row against the judged one: (clicks, delay, level, likeness, chance level, share copied, is alike, is a copy)."""
    delay, level = np.median(row[:, 2]), np.median(row[:, 1])
    loud = np.sort(row[np.argsort(-row[:, 1], kind="stable")[:10], 0])
    same, chance = alike(y, c, loud, delay, level)
    t, b = np.array(times), row[:, 0]
    most = max(((np.abs(b[:, None] - t - lag).min(0) <= 0.003).sum() for lag in (b[:, None] - t).ravel()), default=0)
    copy = most >= 3 and most >= 0.6 * len(t)
    return len(row), delay, level, same, chance, most / max(len(t), 1), int(chance is not None and same >= chance), int(copy)


def voices(y, c, it):
    """Every row of 3 or more clicks within 3 s of the item and more than 0.5 ms from its delay."""
    m, out = it["m"], []
    times = m["row"] if len(m["row"]) >= 3 else it["times"]
    left = c[(c[:, 0] > it["start"] - 3) & (c[:, 0] < it["end"] + 3) & (np.abs(c[:, 2] - m["delay"]) > 0.5)]
    while len(left):
        top = left[:, 1].argmax()
        near = np.abs(left[:, 2] - left[top, 2]) <= 0.15
        near = np.abs(left[:, 2] - np.median(left[near, 2])) <= 0.15
        if near.sum() >= 3:
            out.append((it["number"], "", *voice(y, c, left[near], times)))
        near[top] = True
        left = left[~near]
    if "neighbour" in it:
        when, delay = it["neighbour"]
        row = c[(np.abs(c[:, 2] - delay) <= 0.3) & [np.abs(np.array(when) - t).min() < 0.004 for t in c[:, 0]]]
        n, *rest = voice(y, c, row, times)
        out.append((it["number"], NEIGHBOUR[1], f"{(row[:, 0] > it['start'] - 3).sum()} of {n}", *rest))
    return out


def one(job):
    it, url, sha, folder = job
    raw = get(url, folder / url.split("/")[-1]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != sha:
        raise SystemExit(f"{url.split('/')[-1]} is not the listed recording")
    x = ca.decode(raw)[0]
    if it["kind"] == "real":
        plant(x, it)
    c, _ = ca.clicks(x)
    y = ac.bandpass(x)
    it["m"] = measure(y, c, it)
    it["voices"] = voices(y, c, it)
    it["c"], it["a"], b = c, max(0, int((it["start"] - 3) * FS)), int((it["end"] + 3) * FS)
    it["x"] = x[:, it["a"] : b]
    np.savez_compressed(folder / f"item{it['number']:02d}.npz", x=it["x"], a=it["a"] / FS, c=c, seconds=x.shape[1] / FS, row=it["m"]["row"], delay=it["m"]["delay"])
    return it


def draw(items, out):
    """Three items a sheet, the same drawing for every kind. Titles hold the number only."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.signal import spectrogram

    def dots(ax, c, s, a, b, end, d):
        k = c[(c[:, 0] >= s + a) & (c[:, 0] <= s + b)]
        ax.scatter(k[:, 0] - s, k[:, 2], s=3 * np.maximum(k[:, 1] - 5, 1), c=k[:, 3], vmin=0, vmax=0.4, linewidths=0.3, edgecolors="grey")
        ax.set(xlim=(a, b), ylim=(-6.6, 6.6))
        ax.axvline(-0.02, color="red", lw=0.8)
        ax.axvline(end + 0.02, color="red", lw=0.8)
        ax.plot([a, a + (b - a) * 0.015], [d, d], color="red", lw=3)

    for s in range(0, len(items), 3):
        fig = plt.figure(figsize=(19, 17))
        grid = fig.add_gridspec(6, 6, hspace=0.45, wspace=0.35)
        for j, it in enumerate(items[s : s + 3]):
            x, c, a, st, length, d = it["x"], it["c"], it["a"] / FS, it["start"], it["end"] - it["start"], it["m"]["delay"]
            ax = fig.add_subplot(grid[2 * j, :3])
            f, t, p = spectrogram(x[0], FS, nperseg=256, noverlap=160)
            p = 10 * np.log10(p + 1e-6)
            ax.pcolormesh(t + a - st, f / 1000, p - np.median(p, 1, keepdims=True), vmin=0, vmax=25, cmap="magma", rasterized=True)
            ax.set(xlim=(-1.5, length + 1.5), ylabel="kHz")
            ax.axvline(-0.02, color="cyan", lw=0.8)
            ax.axvline(length + 0.02, color="cyan", lw=0.8)
            ax.set_title(f"ITEM {it['number']}", loc="left", fontsize=15, weight="bold")
            ax = fig.add_subplot(grid[2 * j + 1, :3])
            dots(ax, c, st, -1.5, length + 1.5, length, d)
            ax.set_ylabel("delay, ms")
            ax = fig.add_subplot(grid[2 * j, 3:])
            dots(ax, c, st, -10, length + 10, length, d)
            ax.set_title("ten seconds before and after", fontsize=9)
            ax = fig.add_subplot(grid[2 * j + 1, 3:])
            y = ac.bandpass(x)[0]
            for i, v in enumerate(it["m"]["row"][:10]):
                q = int((v - a) * FS)
                w = y[q - 75 : q + 600]
                if len(w) == 675:
                    ax.plot((np.arange(675) - 75) / 50, w / np.abs(w).max() - 1.2 * i, lw=0.6, color="k")
            ax.set(xlim=(-1.5, 12), yticks=[])
            ax.set_title("waveforms of the clicks found in the marked row, first on top, ms", fontsize=9)
        fig.savefig(out / f"sheet{s // 3 + 1:02d}.png", dpi=62, bbox_inches="tight")
        plt.close(fig)


def build(data, table, procs):
    out = data / "second-look"
    out.mkdir(exist_ok=True)
    items = choose(data, table, out)
    url = {stem(r): ca.BUCKET + urllib.request.quote(r["object"]) for r in ca.listed()}
    sha = dict(reversed(line.split(maxsplit=1)) for line in (HERE / "california-codas-held-out-files.sha256").read_text().splitlines())
    with multiprocessing.Pool(procs) as pool:
        items = pool.map(one, [(it, url[it["file"]], sha[url[it["file"]].split("/")[-1]], out) for it in items], chunksize=1)

    def num(v, n):
        return "" if v is None else f"{v:.{n}f}"

    # nothing that names a single S07 clip: being picked tells its caller label in S19A
    rows = [
        (it["number"], it["kind"], it["lead"], it["file"], it.get("row", ""), num(it["start"], 3), "" if "tag" in it else num(it["end"], 3), num(it["delay"], 2), num(it["level"], 1),
         num(1000 * it["late"], 1) if it.get("echo") else "", it["m"]["found"], it["m"]["whole"], num(it["m"].get("level_found"), 1), it["m"].get("going_on", ""),
         it["m"].get("joined", ""), num(it["m"].get("joined_chance"), 1),
         *(it["m"][k] for k in "ABCDE"))
        for it in items
    ]  # fmt: skip
    head = "number,kind,lead,file,finder_row,start_s,end_s,delay_ms,level_db,copy_after_ms,clicks_found,all_found,level_found_db,going_on,joined,joined_chance95,A,B,C,D,E"
    others = [(n, clip, k, num(d, 2), num(lv, 1), num(s, 3), num(ch, 3), num(cp, 2), *flags) for it in items for n, clip, k, d, lv, s, ch, cp, *flags in it["voices"]]
    for name, head_, body in ((ITEMS.name, head, rows), (VOICES.name, "number,clip,clicks,delay_ms,level_db,correlation,chance95,copied,alike,copy", others)):
        with (out / name).open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(head_.split(","))
            w.writerows(body)
        print(name, "equals the committed table" if (HERE / name).exists() and (HERE / name).read_bytes() == (out / name).read_bytes() else "DIFFERS from the committed table")
    draw(items, out)
    print(*(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in sorted(out.glob("sheet*.png"))), sep="\n")


def score():
    items, marks = rd(ITEMS), {r["number"]: r["mark"] for r in rd(MARKS)}
    assert sorted(marks) == sorted(r["number"] for r in items)
    assert not any(r["E"] == "1" and int(r["joined"]) >= 3 and int(r["joined"]) > float(r["joined_chance95"]) for r in items if r["joined"])
    print("Second look at the nine leads, 22 December 2026. Counts only: no sound, and nothing of the single S07 codas.\nParts B and E corrected on 23 December 2026: a train that the finder's correlation cut hid now fails them.\n")
    print("kind | items | fresh reader: coda, unsure, no | all clicks found | measured rule passes | A B C D E")
    for kind, name in KINDS.items():
        v = [r for r in items if r["kind"] == kind]
        seen = Counter(marks[r["number"]] for r in v)
        passed = sum(all(r[k] == "1" for k in "ABCDE") for r in v)
        print(f"{name} | {len(v)} | {seen['coda']}, {seen['unsure']}, {seen['no']} | {sum(r['all_found'] == '1' for r in v)} | {passed} |", *(sum(r[k] == "1" for r in v) for k in "ABCDE"))
    v = [r for r in items if r["kind"] == "real" and r["all_found"] == "1"]
    coda, passed = sum(marks[r["number"]] == "coda" for r in v), sum(all(r[k] == "1" for k in "ABCDE") for r in v)
    print(f"\ncounted afterwards, real codas found whole: {len(v)}, reader says coda {coda}, measured rule passes {passed}")
    print("\nThe leads. Letters as in the rule, - where a part fails; clicks going on = part E's count with the finder's clicks;\ncarried on = clicks that carry the row on without its correlation cut, and the 95th percentile of that at other delays\nclip | reader | measures | level dB | clicks going on | carried on | 95%")
    leads = sorted((r for r in items if r["kind"] == "lead"), key=lambda r: int(r["lead"]))
    for r in leads:
        print(r["lead"], marks[r["number"]], "".join(k if r[k] == "1" else "-" for k in "ABCDE"), r["level_found_db"], r["going_on"], r["joined"], r["joined_chance95"], sep=" | ")

    other = rd(VOICES)
    print("\nThe rule for a second voice, counted after the review: rows of 3 or more clicks within 3 s at another delay\nkind | items | with such a row | with one alike | with one alike and not a copy (meets the rule)")

    def split(numbers):
        near = [r for r in other if r["number"] in numbers and not r["clip"]]
        same = [r for r in near if r["alike"] == "1"]
        return near, same, [r for r in same if r["copy"] == "0"]

    for kind, name in KINDS.items():
        v = {r["number"] for r in items if r["kind"] == kind}
        print(name, len(v), *(len({r["number"] for r in some}) for some in split(v)), sep=" | ")
    print("\nclip | rows | alike | alike and not a copy: clicks at delay ms")
    for r in leads:
        near, same, voice_ = split({r["number"]})
        print(r["lead"], len(near), len(same), ", ".join(f"{q['clicks']} at {q['delay_ms']}" for q in voice_) or "none", sep=" | ")
    for q in (q for q in other if q["clip"]):
        inside = int(q["clicks"].split()[0])
        meets = inside >= 3 and q["alike"] == "1" and q["copy"] == "0"
        print(f"\nclip {q['clip']} against clip {NEIGHBOUR[0]}: {q['clicks']} clicks within 3 s, delay {q['delay_ms']} ms, correlation {q['correlation']} (chance {q['chance95']}), {'a copy' if q['copy'] == '1' else 'not a copy'}: {'meets' if meets else 'does not meet'} the rule")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", nargs="?", type=Path)
    parser.add_argument("s19a", nargs="?", type=Path)
    parser.add_argument("--procs", type=int, default=2)
    a = parser.parse_args()
    if a.data and not a.s19a:
        parser.error("the experiment needs the S19A table")
    build(a.data, a.s19a, a.procs) if a.data else score()


if __name__ == "__main__":
    main()
