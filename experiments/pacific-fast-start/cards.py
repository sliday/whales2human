#!/usr/bin/env python3
"""Pictures for a blind look at the calls that vote, before the count. Two for each call, in two orders:

echo   the echo delay against time around the call, near the caller's own echo. It does not show the kind of
       start, the place or the line the program found.
sound  a spectrogram from 1.5 s before to 3 s after the start of the call, and below it the minute around. It does not
       show the way the caller goes.
closer the same sound under the same numbers, from 1 s before to 2 s after: a finer spectrogram and the level in the
       band of the clicks. Added during the look, because the sound pictures were too coarse to count clicks on.

The key stays in a separate file.

    python3 cards.py calls.csv DIRECTORY_WITH_SAVED_SOUND OUT_DIRECTORY
    python3 cards.py second DIRECTORY_WITH_TABLES DIRECTORY_WITH_SAVED_SOUND OUT_DIRECTORY     for the second test (surface.py):
        closer and the minute around, for every vote that moves and as many that do not, mixed
"""
import csv, os, sys
import numpy as np, soundfile as sf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import spectrogram
import scan as m
import score as count

PER_SHEET, HALF, BEFORE, AFTER, STEP = 9, 90, 60, 62, 2.0       # cards, ms, s, s, s


def load(row, sound):
    """The saved sound and the second at which the call starts in it."""
    at = float(row["at_s"]); return sf.read(os.path.join(sound, f"{row['file']}_{at:.2f}.flac"), dtype="float32")[0], min(m.REACH, at % (m.BLOCK / m.FS))


def echo(row, sound, q):
    """Mean level by delay (2 ms) for every 2 s around the call."""
    x, c0 = load(row, sound); y = m.sosfilt(m.BAND, x).astype("f4"); t, s = m.clicks(y); L = m.levels(y); d = float(row["after_delay_ms"])
    near = np.array([s[i] >= m.FOLLOW_DB and s[i] >= s[np.searchsorted(t, t[i] - .03):np.searchsorted(t, t[i] + .03)].max() for i in range(len(t))])
    T, S = t[near], s[near]; edge = np.arange(-BEFORE, AFTER + STEP, STEP); G = np.full((len(edge) - 1, m.LAGS), np.nan)
    for k in range(len(edge) - 1):
        i = np.flatnonzero((T - c0 >= edge[k]) & (T - c0 < edge[k + 1]))
        if len(i): w = (t > T[i[0]] - 1.5) & (t < T[i[-1]] + 1.5); R = m.rows(L, T[i], S[i], t[w], s[w], 1); n = np.isfinite(R).sum(0); G[k] = np.where(n, np.nansum(R, 0) / np.maximum(n, 1), np.nan)
    q.imshow(G.T, origin="lower", aspect="auto", extent=[-BEFORE, AFTER, 0, m.LAGS * 2], cmap="Greys", vmin=0, vmax=7, interpolation="nearest")
    q.set_ylim(max(30, d - HALF) + 2 * HALF, max(30, d - HALF)); q.axvline(0, color="#257de0", lw=1); q.plot([-1.5], [d], ">", color="#257de0", ms=7); q.grid(axis="y", color="#dddddd", lw=.5)


def sound_(row, sound, q, before=1.5, after=3.0, window=64, step=20, low=0, top=28):
    x, c0 = load(row, sound); a, b = int(max(0, c0 - before) * m.FS), int(min(len(x) / m.FS, c0 + after) * m.FS); f, t, S = spectrogram(x[a:b], m.FS, nperseg=window, noverlap=window - step, nfft=2 * window); D = 10 * np.log10(S + 1e-20)
    D -= np.median(D, 1)[:, None]; k = max(1, D.shape[1] // 1200); D = D[:, :D.shape[1] // k * k].reshape(len(D), -1, k).max(2)
    q.imshow(D, origin="lower", aspect="auto", extent=[a / m.FS - c0, b / m.FS - c0, 0, 5], cmap="magma", vmin=low, vmax=top, interpolation="nearest"); q.axvline(0, color="#58c4ff", lw=.8, ls=":")


def minute(row, sound, q): sound_(row, sound, q, 25.0, 35.0, 128, 64, 5, 26)


def closer(row, sound, q, r):
    sound_(row, sound, q, 1.0, 2.0, 64, 10); x, c0 = load(row, sound); e = m.smooth_energy(m.sosfilt(m.BAND, x).astype("f4"), 6); a, b = int(max(0, c0 - 1) * m.FS), int((c0 + 2) * m.FS)
    L = 10 * np.log10(e[a:b] / np.median(e[max(0, a - 5000):b + 5000]) + 1e-3); t = np.arange(a, a + len(L)) / m.FS - c0; k = len(L) // 20 * 20
    r.plot(t[:k].reshape(-1, 20).mean(1), L[:k].reshape(-1, 20).max(1), lw=.7, color="#191919"); r.axvline(0, color="#257de0", lw=.7, ls=":"); r.set_xlim(-1, 2); r.set_ylim(0, 45); r.set_xticks(np.arange(-1, 2.01, .25)); r.grid(alpha=.3)


def main(table, sound, out):
    S = [r for r in csv.DictReader(open(table)) if count.readable(r) and int(r["near"]) >= count.BOUT]; F = count.firsts(count.encounters(S)); os.makedirs(out, exist_ok=True)
    votes = sorted({(r["file"], r["at_s"]): r for k in F for r in F[k]}.values(), key=lambda r: (r["file"], float(r["at_s"]))); g = np.random.default_rng(len(votes)); number = {}
    for name, draws, y, size in (("echo", (echo,), "echo delay (ms), deeper is lower", (15, 12)), ("sound", (sound_, minute), "kHz", (22, 15))):
        order = g.permutation(len(votes)); number[name] = {int(i): k + 1 for k, i in enumerate(order)}
        for a in range(0, len(votes), PER_SHEET):
            n = len(draws); fig, ax = plt.subplots(3 * n, 3, figsize=size)
            for q in ax.ravel(): q.set_visible(False)
            for k in range(a, min(a + PER_SHEET, len(votes))):
                for j, draw in enumerate(draws): q = ax[(k - a) // 3 * n + j, (k - a) % 3]; q.set_visible(True); draw(votes[order[k]], sound, q); q.set_title("" if j else f"{name} {k + 1}", loc="left")
            fig.supxlabel("seconds from the call"); fig.supylabel(y); fig.tight_layout(); fig.savefig(os.path.join(out, f"{name}{a // PER_SHEET + 1:02d}.png"), dpi=75); plt.close(fig)
    for a in range(0, len(votes), 8):                               # the numbers and the order of the sound pictures
        part = order[a:a + 8]; fig, ax = plt.subplots(len(part), 2, figsize=(20, 2.1 * len(part)), gridspec_kw=dict(width_ratios=[1, 1.25]), squeeze=False)
        for k, i in enumerate(part): closer(votes[i], sound, *ax[k]); ax[k][0].set_title(f"sound {a + k + 1}", loc="left")
        fig.tight_layout(pad=.4); fig.savefig(os.path.join(out, f"closer{a // 8 + 1:02d}.png"), dpi=75); plt.close(fig)
    with open(os.path.join(out, "key.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["echo", "sound", "file", "at_s"]); w.writerows([number["echo"][i], number["sound"][i], r["file"], r["at_s"]] for i, r in enumerate(votes))
    print(len(votes), "calls that vote")


def second(tables, sound, out):
    import surface_score as two
    Q = sorted(two.sample(two.encounters(tables)[0]), key=lambda r: (r["file"], float(r["at_s"]))); order = np.random.default_rng(len(Q)).permutation(len(Q)); os.makedirs(out, exist_ok=True)
    for a in range(0, len(Q), 10):
        part = order[a:a + 10]; fig, ax = plt.subplots(len(part), 3, figsize=(26, 1.75 * len(part)), gridspec_kw=dict(width_ratios=[1, 1.1, 1.5]), squeeze=False)
        for k, i in enumerate(part): closer(Q[i], sound, *ax[k][:2]); minute(Q[i], sound, ax[k][2]); ax[k][0].set_title(f"{a + k + 1}", loc="left")
        fig.tight_layout(pad=.4); fig.savefig(os.path.join(out, f"second{a // 10 + 1:02d}.png"), dpi=70); plt.close(fig)
    with open(os.path.join(out, "second_key.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["number", "file", "at_s"]); w.writerows([k + 1, Q[i]["file"], Q[i]["at_s"]] for k, i in enumerate(order))
    print(len(Q), "calls to look at")


if __name__ == "__main__":
    second(*sys.argv[2:5]) if sys.argv[1] == "second" else main(*sys.argv[1:4])
