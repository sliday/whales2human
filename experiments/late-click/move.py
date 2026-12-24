"""Does the body move before the last click of a series? See plan-3.md.

Usage: python3 -I experiments/late-click/move.py clall.txt S06_DIR --count | --real
Needs NumPy, pandas and SciPy.
"""
import pathlib
import sys

import numpy as np
import pandas as pd
import scipy.io

TAGS = "14_106a 14_106b 14_114a 14_114b 14_119a 14_119b 15_061b 15_078a 15_078b 15_078c 15_085a 15_090a 15_090b 15_090c 15_091a 15_091b 15_097a 15_100a 15_100b 16_103a 16_133a".split()
BEFORE, AFTER, REST = (-2, 0), (0, 3), (-12, -6)


def movement(path):
    m = scipy.io.loadmat(path, variable_names=["pitch", "roll", "head", "Aw", "fs"])
    fs = float(m["fs"].squeeze())
    p, r, h = (np.nan_to_num(m[k].squeeze()) for k in ("pitch", "roll", "head"))
    # body axes in the world: nose, side and top
    cp, sp, cr, sr, ch, sh = np.cos(p), np.sin(p), np.cos(r), np.sin(r), np.cos(h), np.sin(h)
    R = np.stack([np.stack([cp * ch, cp * sh, sp], -1), np.stack([sr * sp * ch - cr * sh, sr * sp * sh + cr * ch, -sr * cp], -1),
                  np.stack([cr * sp * ch + sr * sh, cr * sp * sh - sr * ch, -cr * cp], -1)], -2)
    k = int(round(fs))
    trace = np.einsum("nij,nij->n", R[k:], R[:-k])
    turn = np.degrees(np.arccos(np.clip((trace - 1) / 2, -1, 1)))
    turn = np.r_[np.full(k // 2, turn[0]), turn, np.full(k - k // 2, turn[-1])]  # centered on the second
    jerk = np.r_[0, np.linalg.norm(np.diff(np.nan_to_num(m["Aw"]), axis=0), axis=1)] * fs
    return fs, turn, jerk


def window(x, fs, t, w):
    c = np.r_[0, np.cumsum(x)]
    a, b = np.round((t + w[0]) * fs).astype(int), np.round((t + w[1]) * fs).astype(int)
    return np.log((c[np.clip(b, 0, len(x))] - c[np.clip(a, 0, len(x))]) / np.maximum(b - a, 1) + 1e-4)


def main():
    d = pd.read_csv(sys.argv[1], sep=" ", index_col=None)
    rng, rows = np.random.default_rng(1), []
    for name in TAGS:
        q = d[d.tag == "sw" + name].sort_values("sss")
        t, z = q.sss.values, q.z.values
        g = np.diff(t)
        n, ok = len(g), (g >= .2) & (g <= 2.5)
        run = np.arange(n) - np.maximum.accumulate(np.where(ok, -1, np.arange(n)))
        ahead = np.r_[np.convolve(ok, np.ones(20), "valid") == 20, np.zeros(19, bool)]  # gaps i to i+19 are usual
        i = np.arange(40, n - 1)
        i = i[(run[i] >= 41) & ok[i]]  # click i + 1 ends gap i
        late = np.log(g[i] / np.median(np.stack([g[i - j] for j in range(1, 6)]), 0))
        end, go = g[i + 1] >= 3, ahead[i + 1]
        depth, length = z[i + 1], np.log(run[i])
        stops, calm = np.flatnonzero(end), np.flatnonzero(go)
        path = next(pathlib.Path(sys.argv[2]).glob(f"sw??_{name.split('_')[1]}prh*.mat"))
        if "--count" in sys.argv:
            print(name, "pauses", len(stops), "calm clicks", len(calm))
            continue
        fs, turn, jerk = movement(path)
        when = t[i + 1]
        pick = []
        for s in stops:
            near = calm[np.abs(depth[calm] - depth[s]) < 100]
            if len(near) >= 3:
                near = near[np.argsort(np.abs(length[near] - length[s]) + rng.random(len(near)) * .05)[:3]]
                pick.append((s, near))
        S = np.array([s for s, _ in pick])
        C = np.array([c for _, c in pick])
        row = dict(tag=name, date=name[:6], pauses=len(S))
        for what, x in (("turn", turn), ("jerk", jerk)):
            rise = {w: window(x, fs, when, k) - window(x, fs, when, REST) for w, k in (("before", BEFORE), ("after", AFTER))}
            for w in rise:
                row[f"{what} {w}"] = np.mean(rise[w][S] - rise[w][C].mean(1))
            # late clicks without a pause against even ones
            a = calm[(late[calm] > np.log(1.05)) & (late[calm] < np.log(1.4))]
            b = calm[np.abs(late[calm]) < .02]
            row[f"{what} late"] = rise["before"][a].mean() - rise["before"][b].mean()
            # pauses that come after a late click against those that come after an even one
            u, v = S[(late[S] > np.log(1.05)) & (late[S] < np.log(1.4))], S[late[S] < np.log(1.02)]
            row[f"{what} late stop"] = rise["before"][u].mean() - rise["before"][v].mean()
        rows.append(row)
    if "--count" in sys.argv:
        return
    r = pd.DataFrame(rows)
    code = pd.factorize(r.date)[0]
    print(f"tags {len(r)}, dates {code.max() + 1}, pauses {r.pauses.sum()}")
    for k, label in (("before", "2 s before the last click, planned"), ("after", "3 s after the last click"), ("late", "late click without a pause against an even one"), ("late stop", "pause after a late click against pause after an even one")):
        for what in ("turn", "jerk"):
            v, draws = r[f"{what} {k}"].values, []
            for _ in range(4000):
                w = np.bincount(rng.integers(code.max() + 1, size=code.max() + 1), minlength=code.max() + 1)[code]
                draws.append((w * v).sum() / w.sum())
            lo, hi = np.quantile(draws, [.0125, .9875])
            f = lambda x: 100 * (np.exp(x) - 1)
            print(f"{label:55} {what}: {f(v.mean()):+.1f}% ({f(lo):+.1f} to {f(hi):+.1f}), above zero in {(v > 0).sum()} of {len(v)} tags")


if __name__ == "__main__":
    main()
