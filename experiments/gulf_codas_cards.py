"""Usage: python3 -I experiments/gulf_codas_cards.py --draw DIR DIR_7_JULY CARDS KEY.csv
       python3 -I experiments/gulf_codas_cards.py --mark KEY.csv ANSWERS.csv [ANSWERS.csv ...]

Blind pictures of the calls in gulf-codas.csv. --draw writes numbered cards into CARDS and the truth into KEY.csv, which the
judges never see. Three kinds are mixed: calls of the table, loud calls of 7 July hidden in other hours at 20 dB, and sham
calls, made from the same hour's clicks with gaps a coda could have but no regard to their waveforms. --mark compares answers
(card, yes or no) with the key. Needs numpy, scipy, matplotlib and the `flac` program.
"""

import csv
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gulf_codas as G

CALLS, HIDDEN, SHAM = 72, 24, 48


def draw(x, a, marks, path):
    """Four seconds as a spectrogram and a level, a tick under every click of the group, and below them each of those clicks alone."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.signal import resample_poly

    y = resample_poly(x, 1, 2)
    fig, (top, low, one) = plt.subplots(3, 1, figsize=(13, 7), height_ratios=(3, 1.3, 1.6))
    s, f, t = plt.mlab.specgram(y, NFFT=512, Fs=G.Q, noverlap=384)
    db = 10 * np.log10(s + 1e-9)
    top.pcolormesh(t, f / 1e3, db - np.median(db, axis=1, keepdims=True), cmap="Blues", vmin=2, vmax=26, rasterized=True)
    top.set_ylim(1, 24)
    top.set_ylabel("kHz")
    e = G.power(y)
    low.plot(np.arange(len(e))[::50] / G.Q, 10 * np.log10(e[::50] / np.median(e) + 1e-9), lw=0.8, color="k")
    low.vlines(np.array(marks) - a, -9, -3, color="r", lw=1.5)
    low.set_ylim(-10, 45)
    low.set_ylabel("dB")
    low.set_xlabel("s")
    top.set_xlim(0, 4)
    low.set_xlim(0, 4)
    z, w = G.band(y, 2500, 16000), G.LEN
    for k, u in enumerate(marks[:9]):
        i = int((u - a) * G.Q)
        c = z[max(i - G.PRE, 0) : i - G.PRE + w]
        one.plot(np.arange(len(c)) / G.Q * 1e3 + 13 * k, c / np.abs(c).max(), lw=0.7, color="k")
    one.set_xlim(-1, 13 * 9)
    one.set_yticks([])
    one.set_xlabel("ms, the marked clicks side by side")
    fig.tight_layout()
    fig.savefig(path, dpi=75)
    plt.close(fig)


def sham(path, rng):
    """A group of 3 to 9 clicks with coda-like gaps and no regard to their waveforms."""
    for _ in range(50):
        a = rng.uniform(0, 3500)
        t, level, _ = G.clicks(lambda p, q: G.read(path, p, q), a, a + 20)
        if len(t) < 8:
            continue
        run, n = [rng.integers(len(t) - 3)], rng.integers(3, 10)
        while len(run) < n:
            k = np.flatnonzero((t - t[run[-1]] >= G.NEAR) & (t - t[run[-1]] <= G.FAR_GAP) & (np.abs(level - level[run[0]]) <= G.SPREAD))
            if not len(k):
                break
            run.append(rng.choice(k[:3]))
        if len(run) == n and G.kind(np.diff(t[run])) in ("coda", "run"):
            return t[run]
    return None


def cards(folder, july, out, key):
    rng, names = np.random.default_rng(7), {G.hour_of(p): p for p in G.files(folder)}
    rows = [r for r in csv.DictReader(open(G.CALLS)) if r["kind"] in ("coda", "run") and float(r["lead"]) >= G.LEAD and r["hour"] in names]
    by = {}
    for r in rows:
        by.setdefault(r["hour"], []).append(r)
    hours, todo = sorted(by), []
    for k in range(CALLS):  # hours in turn, so a rich hour does not stand for all
        r = by[hours[k % len(hours)]][rng.integers(len(by[hours[k % len(hours)]]))]
        t = float(r["start"]) + np.concatenate([[0], np.cumsum([float(g) / 1000 for g in r["gaps_ms"].split()])])
        todo.append(("call", r["hour"], t, None))
    D = G.donors(july, G.HERE / "gulf-codas-7july.csv")
    for k in range(HIDDEN):
        ms, u, clip = D[rng.integers(len(D))]
        todo.append(("hidden", hours[rng.integers(len(hours))], rng.uniform(5, 3500) + u, clip))
    for k in range(SHAM):
        h = hours[k % len(hours)]
        t = sham(names[h], rng)
        if t is not None:
            todo.append(("sham", h, t, None))
    Path(out).mkdir(parents=True, exist_ok=True)
    truth = []
    for n, k in enumerate(rng.permutation(len(todo)), 1):
        what, h, t, clip = todo[k]
        a = max(0, (t[0] + t[-1]) / 2 - 2)
        x = G.read(names[h], a, a + 4)
        if clip:
            floor = np.median(G.peak(x))
            gain = np.sqrt(floor * 100 / np.median([G.peak(np.pad(c, 2000)).max() for c in clip]))
            for v, c in zip(t, clip):
                i = int((v - a - 0.003) * G.RATE)
                x[i : i + len(c)] += gain * c
        draw(x, a, t, Path(out) / f"{n:03}.png")
        truth.append([f"{n:03}", what, h, f"{t[0]:.3f}", len(t)])
    G.write(key, "card what hour start clicks", truth)
    print(len(truth), "cards")


def mark(key, answers):
    truth = {r["card"]: r for r in csv.DictReader(open(key))}
    said = [{r["card"]: r["answer"].strip().lower() == "yes" for r in csv.DictReader(open(a))} for a in answers]
    share = {}
    for what in ("call", "hidden", "sham"):
        some = [c for c in truth if truth[c]["what"] == what]
        each = [sum(s[c] for c in some) for s in said]
        share[what] = np.mean(each) / len(some)
        print(f"{what}: {len(some)} cards, yes by each judge {each}, by all {sum(all(s[c] for s in said) for c in some)}, by any {sum(any(s[c] for s in said) for c in some)}")
    print(f"real calls in the table: {(share['call'] - share['sham']) / (share['hidden'] - share['sham']):.2f}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--draw"] and len(sys.argv) == 6:
        cards(*sys.argv[2:])
    elif sys.argv[1:2] == ["--mark"] and len(sys.argv) > 3:
        mark(sys.argv[2], sys.argv[3:])
    else:
        sys.exit(__doc__)
