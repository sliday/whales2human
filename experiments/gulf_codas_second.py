"""Usage: python3 -I experiments/gulf_codas_second.py --draw DIR DIR_7_JULY SHEETS KEY.csv
       python3 -I experiments/gulf_codas_second.py --join KEY.csv OUT.csv ANSWERS.csv ANSWERS.csv ANSWERS.csv
       python3 -I experiments/gulf_codas_second.py --figure OUT.png
       python3 -I experiments/gulf_codas_second.py

The second look of gulf-codas-second.md. --draw writes sheets of twelve pictures and the truth, --join puts the answers of the
judges beside the truth into gulf-codas-second.csv, --figure draws the codas both accepted, and no flag counts joins, order and
the W01 rule among confirmed calls, and where one rhythm of 7 July returns. Needs numpy. --figure and --draw also need matplotlib,
--draw also scipy and the `flac` program.
"""

import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gulf_codas as G
import gulf_codas_cards as K
import gulf_codas_closing as W

LEAST, LOUD, HIDDEN, SHAM, ON = 4, 18.0, 40, 40, 12
SECOND = G.HERE / "gulf-codas-second.csv"


def pool():
    """{(hour, start, clicks): (click times, why)} of the loud calls and the runs of test 3."""
    level = {(r["hour"], round(float(r["start"]), 4), int(r["clicks"])): float(r["level_db"]) for r in csv.DictReader(open(G.CALLS))}
    out = {}
    for h, v in G.load(least=LEAST).items():
        for q in v:
            key = (h, round(q[0], 4), len(q[3]))
            if level[key] >= LOUD:
                out[key] = (q[3], "loud")
    for h, v in G.load(lead=-99).items():
        for q in v:
            key = (h, round(q[0], 4), len(q[3]))
            if W.W01["opening"]([round(x, 7) for x in np.diff(q[3])]) is not None:
                out[key] = (q[3], "both" if key in out else "run")
    return out


def picture(axes, x, a, marks, name):
    from matplotlib.mlab import specgram
    from scipy.signal import resample_poly

    top, low, one = axes
    y = resample_poly(x, 1, 2)
    s, f, t = specgram(y, NFFT=512, Fs=G.Q, noverlap=256)
    db = 10 * np.log10(s + 1e-9)
    top.pcolormesh(t, f / 1e3, db - np.median(db, axis=1, keepdims=True), cmap="Blues", vmin=2, vmax=26, rasterized=True)
    top.set_ylim(1, 24)
    top.set_title(name, fontsize=11, fontweight="bold", pad=2)
    e = G.power(y)
    e = e[: len(e) // 80 * 80].reshape(-1, 80).max(1)
    low.plot(np.arange(len(e)) * 80 / G.Q, 10 * np.log10(e / np.median(e) + 1e-9), lw=0.6, color="k")
    low.vlines(np.array(marks) - a, -11, -3, color="r", lw=1.3)
    low.set_ylim(-12, 40)
    for ax in (top, low):
        ax.set_xlim(0, 4)
    z = G.band(y, 2500, 16000)
    for k, u in enumerate(marks[:9]):
        i = int((u - a) * G.Q)
        c = z[max(i - G.PRE, 0) : max(i - G.PRE, 0) + G.LEN]
        one.plot(np.arange(len(c)) / G.Q * 1e3 + 13 * k, c / np.abs(c).max(), lw=0.5, color="k")
    one.set_xlim(-1, 13 * 9)
    for ax in axes:
        ax.set_xticks([])
        ax.set_yticks([])


def sheets(folder, july, out, key):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rng, names = np.random.default_rng(8), {G.hour_of(p): p for p in G.files(folder)}
    todo = [(why, h, t, None, 0) for (h, _, _), (t, why) in sorted(pool().items())]
    hours, D = sorted(names), G.donors(july, G.HERE / "gulf-codas-7july.csv")
    for k in range(HIDDEN):
        _, u, clip = D[rng.integers(len(D))]
        todo.append(("hidden", hours[rng.integers(len(hours))], rng.uniform(5, 3500) + u, clip, (16, 20)[k % 2]))
    for k in range(SHAM):
        t = None
        while t is None or len(t) < LEAST:
            h = hours[rng.integers(len(hours))]
            t = K.sham(names[h], rng)
        todo.append(("sham", h, t, None, 0))
    Path(out).mkdir(parents=True, exist_ok=True)
    truth, mixed = [], rng.permutation(len(todo))
    for s in range(0, len(mixed), ON):
        fig = plt.figure(figsize=(15.6, 15.6))
        cells = fig.subfigures(4, 3).ravel()
        for c, k in enumerate(mixed[s : s + ON]):
            why, h, t, clip, loud = todo[k]
            a = max(0, (t[0] + t[-1]) / 2 - 2)
            x = G.read(names[h], a, a + 4)
            if clip:
                gain = np.sqrt(np.median(G.peak(x)) * 10 ** (loud / 10) / np.median([G.peak(np.pad(q, 2000)).max() for q in clip]))
                for v, q in zip(t, clip):
                    i = int((v - a - 0.003) * G.RATE)
                    q = q[: max(0, len(x) - i)]
                    x[i : i + len(q)] += gain * q
            axes = cells[c].subplots(3, 1, height_ratios=(3, 1.6, 1.2), gridspec_kw=dict(hspace=0.04, left=0.02, right=0.98, top=0.93, bottom=0.03))
            picture(axes, x, a, t, f"{s + c + 1:04}")
            truth.append([f"{s + c + 1:04}", s // ON + 1, why, loud or "", h, f"{t[0]:.4f}", len(t)])
        fig.savefig(Path(out) / f"sheet_{s // ON + 1:02}.png", dpi=100)
        plt.close(fig)
    G.write(key, "card sheet what hidden_db hour start clicks", truth)
    print(len(truth), "cards on", truth[-1][1], "sheets:", dict(Counter(r[2] for r in truth)))


def join(key, out, answers):
    said = [{r["card"]: r["answer"].strip().lower() for r in csv.DictReader(open(a))} for a in answers]
    rows = []
    for r in csv.DictReader(open(key)):
        two = [s[r["card"]] for s in said if r["card"] in s]
        assert len(two) == 2 and set(two) <= {"yes", "no"}, r["card"]
        rows.append([*r.values(), two.count("yes")])
    G.write(out, "card sheet what hidden_db hour start clicks yes", rows)


def score():
    rows = list(csv.DictReader(open(SECOND)))
    print("accepted by both, by one, by none of two judges")
    for name, some in [(w, [r for r in rows if r["what"] in w.split("/")]) for w in ("loud/both", "run/both", "sham")] + [(f"hidden {d} dB", [r for r in rows if r["hidden_db"] == d]) for d in ("16", "20")]:
        n = Counter(r["yes"] for r in some)
        print(f"  {name}: {len(some)} cards, {n['2']} / {n['1']} / {n['0']}")
    yes = {(r["hour"], round(float(r["start"]), 4), int(r["clicks"])): int(r["yes"]) for r in rows if r["what"] in ("loud", "run", "both")}
    of = lambda h, q: yes.get((h, round(q[0], 4), len(q[3])))
    met = {r["hour"]: r["encounter"] for r in csv.DictReader(open(G.HERE / "gulf-codas-hours.csv"))}
    for name, need in (("confirmed by both", 2), ("accepted by one or both", 1)):
        some = {h: [q for q in v if (of(h, q) or 0) >= need] for h, v in G.load(least=LEAST).items()}
        some = {h: v for h, v in some.items() if v}
        lag, block = G.pool(some)
        first, b = G.order(some)
        print(f"{name}: {sum(map(len, some.values()))} calls with a clear spacing, {sum(q[4] == 'run' for v in some.values() for q in v)} of them runs, in {len(some)} hours, {len({met[h] for h in some})} encounters")
        print(f"  joins and waits {G.count(lag, G.JOIN)}/{G.count(lag, G.WAIT)}, ratio {G.shown(G.ratio(lag, block))}")
        if len(first) > 1:
            p, se = G.share(first, b)
            print(f"  run first {p:.3f} ± {G.Z * se:.3f} of {len(first)}")
    for name, want in (("confirmed", (2,)), ("judges differ", (1,)), ("rejected", (0,)), ("all", (0, 1, 2))):
        runs = {}
        for h, v in G.load(lead=-99).items():
            for q in v:
                g = [round(x, 7) for x in np.diff(q[3])]
                pace = W.W01["opening"](g)
                if pace is not None and of(h, q) in want:
                    runs.setdefault(h[:10], []).append((g, pace))
        some = [f for v in runs.values() for f in W.forecasts(v)]
        peer = [f for f in some if f[1] == f[1]]
        print(f"W01, runs {name}: {sum(map(len, runs.values()))} on {len(runs)} dates, forecasts {len(some)}, right {sum(f[0] for f in some)}; matched {len(peer)}, right {sum(f[0] for f in peer)}, peers {sum(f[1] for f in peer):.2f}")

    runs = {}
    for h, v in G.load(lead=-99).items():
        for q in v:
            g = [round(x, 7) for x in np.diff(q[3])]
            pace = W.W01["opening"](g)
            if pace is not None:
                runs.setdefault(h[:10], []).append((g, pace, of(h, q)))
    part = {k: [] for k in (2, 1, 0)}
    for v in runs.values():
        for f, who in zip(W.forecasts([r[:2] for r in v]), [r[2] for r in v if W.cross(r[0])]):
            if f[1] == f[1]:
                part[who].append(f[0] - f[1])
    print("W01, where the gain of test 3 comes from:", "; ".join(f"{k} judges yes: {len(x)} matched, {sum(x):+.2f} right over peers" for k, x in part.items()))
    print("rhythm of a close pair and two wide gaps, no judge needed: that rhythm / all four-click calls")
    for name, path in (("7 July", G.HERE / "gulf-codas-7july.csv"), ("40 hours", G.CALLS)):
        n, a = pair_and_two(path)
        print(f"  {name}: {sum(a.values())} / {sum(n.values())};", ", ".join(f"{h[5:16]} {a[h]} / {n[h]}" for h in sorted(a) if a[h]))


def pair_and_two(path):
    """Four-click calls in each hour, and those with gaps of about 40, 270 and 240 ms."""
    n, a = Counter(), Counter()
    for r in csv.DictReader(open(path)):
        if r["kind"] == "coda" and r["clicks"] == "4":
            n[r["hour"]] += 1
            a[r["hour"]] += close_pair([float(x) for x in r["gaps_ms"].split()])
    return n, a


def close_pair(gaps):
    """The rhythm of 7 July: a close pair and two wide gaps."""
    return len(gaps) == 3 and all(lo <= x <= hi for x, (lo, hi) in zip(gaps, ((36, 65), (215, 300), (170, 290))))


def figure(out):
    """Click times of the codas both judges accepted, a row each, the hours one under another."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    yes = {(r["hour"], round(float(r["start"]), 3), r["clicks"]) for r in csv.DictReader(open(SECOND)) if r["what"] in ("loud", "both", "run") and r["yes"] == "2"}
    by = {}
    for r in csv.DictReader(open(G.CALLS)):
        if r["kind"] == "coda" and (r["hour"], round(float(r["start"]), 3), r["clicks"]) in yes:
            by.setdefault(r["hour"], []).append([float(x) for x in r["gaps_ms"].split()])
    rich = [h for h in sorted(by) if len(by[h]) > 10]
    groups = [(f"{h[8:10].lstrip('0')} {'June' if h[6] == '6' else 'July'}, {h[11:16]}", by[h]) for h in rich]
    groups.append((f"the other {len(set(r['hour'] for r in csv.DictReader(open(G.HERE / "gulf-codas-hours.csv")))) - len(rich)} hours", [g for h in sorted(by) if h not in rich for g in by[h]]))
    ink, soft, blue, orange = "#0b0b0b", "#52514e", "#2a78d6", "#eb6834"
    fig, ax = plt.subplots(figsize=(8.4, 9.6), facecolor="#fcfcfb")
    ax.set_facecolor("#fcfcfb")
    y = 0
    for name, rows in groups:
        ax.text(-0.03, y + (len(rows) - 1) / 2, f"{name}\n{len(rows)} codas", ha="right", va="center", color=ink, fontsize=10)
        for g in rows:
            t = np.concatenate([[0], np.cumsum(g)]) / 1000
            color = orange if close_pair(g) else blue
            ax.plot(t[[0, -1]], [y, y], color=color, lw=0.7, alpha=0.45, zorder=1)
            ax.plot(t, [y] * len(t), "o", ms=5.2, color=color, mec="#fcfcfb", mew=0.8, zorder=2)
            y += 1
        y += 2.5
    for color, name in ((blue, "accepted by both judges"), (orange, "also has the rhythm heard on 7 July: a close pair and two wide gaps")):
        ax.plot([], [], "o", ms=6, color=color, label=name)
    ax.legend(loc="lower left", bbox_to_anchor=(-0.02, 1.0), frameon=False, fontsize=10, labelcolor=ink, handletextpad=0.2, borderaxespad=0.2)
    ax.set_ylim(y - 1.5, -1.5)
    ax.set_xlim(-0.02, max(sum(g) for _, rows in groups for g in rows) / 1000 + 0.03)
    ax.set_yticks([])
    ax.set_xlabel("seconds from the first click", color=soft)
    ax.tick_params(axis="x", colors=soft, length=0)
    ax.grid(axis="x", color="#e6e5e1", lw=0.8)
    ax.set_axisbelow(True)
    for side in ax.spines.values():
        side.set_visible(False)
    fig.tight_layout()
    fig.savefig(out, dpi=130, facecolor=fig.get_facecolor())
    print({n: len(r) for n, r in groups}, "of them with the rhythm", {n: sum(map(close_pair, r)) for n, r in groups})


if __name__ == "__main__":
    if sys.argv[1:2] == ["--draw"] and len(sys.argv) == 6:
        sheets(*sys.argv[2:])
    elif sys.argv[1:2] == ["--join"] and len(sys.argv) == 7:
        join(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif sys.argv[1:2] == ["--figure"] and len(sys.argv) == 3:
        figure(sys.argv[2])
    elif len(sys.argv) == 1:
        score()
    else:
        sys.exit(__doc__)
