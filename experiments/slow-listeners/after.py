"""After the score, no vote: ways to break the result, and the figure.

    python3 after.py 2022 2024 [2023]            checks
    python3 after.py figure listeners.png        2022 and 2024 to 2025"""
import sys

import numpy as np

import slow as S


def change(name, R, B, L, **how):
    x = S.exposures(R, B, L, **how)
    s, c, w = S.interval(x[:, 0], x[:, 2] - x[:, 1])
    S.show(name, s, c, f"{len(x)} listeners, {w} weeks")


def around(R, B, L, who, span=120):
    """Share of 5-second steps with two clicks or more, from 120 s before to 120 s after the beginning. A listener counts for the steps the recording has."""
    k, out = span // S.BIN, []
    for name, v in S.beginnings(R, B, 30):
        i = int(round(v["begin"] / S.BIN))
        for w, c, n, _ in L.get(name, []):
            if w == who and (who == "listener" or abs(S.turn(c - v["bearing"])) < 0.1):
                r = np.full(2 * k, np.nan)
                j = np.arange(i - k, i + k)
                ok = (j >= 0) & (j < len(n) - 1)
                r[ok] = n[j[ok]] >= 2
                out.append((S.minute(name) // 10080, r.reshape(-1, 3)))
    week, r = np.array([o[0] for o in out]), np.array([o[1] for o in out])
    N, M = np.nansum(r, 2), np.isfinite(r).sum(2)
    u, i = np.unique(week, return_inverse=True)
    A, C = np.zeros((len(u), N.shape[1])), np.zeros((len(u), N.shape[1]))
    np.add.at(A, i, N)
    np.add.at(C, i, M)
    g = np.random.default_rng(0).integers(0, len(u), (4000, len(u)))
    return np.arange(-span + 7.5, span, 15), A.sum(0) / C.sum(0), np.percentile(A[g].sum(1) / C[g].sum(1), [2.5, 97.5], 0)


def figure(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    R, B, L = S.read(["2022", "2024"])
    ink, soft = "#1f2328", "#59636e"
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
    ax.axvline(0, color="#c5cbd1", lw=1, zorder=0)
    for who, color, name, up in (("listener", "#257de0", "Other whales at the same time", 0.05), ("caller", "#f47230", "Hunting clicks from the direction of the caller", 0.035)):
        t, y, c = around(R, B, L, who)
        ax.fill_between(t, *c, color=color, alpha=0.18, lw=0)
        ax.plot(t, y, color=color, lw=2)
        ax.annotate(name, (-120, y[:4].max() + up), color=ink, fontsize=9.5)
    ax.annotate("first slow click", (3, 0.392), color=soft, fontsize=9)
    ax.set_xticks([-120, -60, 0, 60, 120], ["2 minutes before", "1 minute", "", "1 minute", "2 minutes after"], color=soft, fontsize=9)
    ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4], ["0", "10%", "20%", "30%", "40%"], color=soft, fontsize=9)
    ax.set_ylim(0, 0.42)
    ax.set_xlim(-122, 122)
    ax.set_ylabel("Share of time with hunting clicks", color=soft, fontsize=9)
    ax.tick_params(length=0)
    for k in ax.spines.values():
        k.set_visible(False)
    fig.tight_layout()
    fig.savefig(out)


def main(outs):
    R, B, L = S.read(outs)
    change("as scored", R, B, L)
    for o in outs:
        change(f"  {o}", *S.read([o]))
    pick = lambda f: {n: v for n, v in ((n, [x for x in b if f(x)]) for n, b in B.items()) if v}
    change("clear bouts only, 7 clicks, gaps steady within 5%", R, pick(lambda v: v["clicks"] >= 7 and v["scatter"] < 0.05), L)
    change("faint half of the bouts", R, pick(lambda v: v["snr"] < np.median([x["snr"] for b in B.values() for x in b])), L)
    change("first bout of a day only", R, {n: B[n] for n in {n.split(".")[1][:8]: n for n in sorted(B, reverse=True)}.values()}, L)
    near = {n: [x for x in v if x[0] == "caller" or min(abs(S.turn(x[1] - b["bearing"])) for b in B[n]) < 60] for n, v in L.items()}
    change("listeners within 60 degrees of the caller", R, B, near)
    x = [[], [], []]
    for name, v in S.beginnings(R, B, 60):                                    # begins and ends of single trains
        i = int(round(v["begin"] / S.BIN))
        for w, c, n, _ in L.get(name, []):
            if w == "listener" and (n[i - 3:i] >= 2).sum() >= 2:
                x[0].append(S.minute(name) // 10080)
                x[1].append((n[i:i + 3] >= 2).sum() >= 1)
                x[2].append((n[i + 3:i + 12] >= 2).sum() >= 1)
    rng, null = np.random.default_rng(2), []
    for _ in range(200):
        y = []
        for name, v in S.beginnings(R, B, 60):
            i = int(round(rng.uniform(60, R[name] - 60) / S.BIN))
            y += [(n[i:i + 3] >= 2).sum() >= 1 for w, c, n, _ in L.get(name, []) if w == "listener" and (n[i - 3:i] >= 2).sum() >= 2]
        null.append(np.mean(y))
    s, c, w = S.interval(np.array(x[0]), np.array(x[1], float))
    S.show("clicking just before, still clicking in the next 15 s", s, c, f"{len(x[0])} listeners. Random moments {np.mean(null):.3f} ({np.percentile(null, 2.5):.3f} to {np.percentile(null, 97.5):.3f})")


if __name__ == "__main__":
    figure(sys.argv[2]) if sys.argv[1] == "figure" else main(sys.argv[1:])
