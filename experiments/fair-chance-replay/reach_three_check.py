"""Second calculation of reach_three.py. Imports neither it nor the three scorers.

python3 -I -B reach_three_check.py Supplementary_data.Rdata 3041.pdf

Written from reach-three-plan.md and the three plans, with other methods: whole-table sorting for the
neighbours, a stacked least squares for the ridge, every possible split for the two groups, Newton steps
for the logistic fit and a table over all numbers of marks for the best deal. The layout of the Gulf
figure and the outline of its symbol are in no text, so those constants are copied from gulf_ascent.py.
"""
import sys
from collections import defaultdict
from io import BytesIO
from itertools import combinations

import numpy as np
import rdata
from PIL import Image
from pypdf import PdfReader

PAIRS = (("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b"))


def read(path):
    raw = rdata.read_rda(path)
    m = raw["mtab"].reset_index(drop=True)
    m["base"], m["shown"] = raw["fitBool_baseline"], raw["fitBool_exposures"]
    tags = {}
    for name in sum(PAIRS, ()):
        g = m[m.ind == "sw19_" + name]
        tags[name] = {"row": g.index.to_numpy() + 1, "t": g.datetime.to_numpy(float), "z": g.depth_first.to_numpy(float),
                      "f": g.fluken.to_numpy(float), "q": g.BUZZ_pres.to_numpy(float, na_value=np.nan),
                      "base": g.base.to_numpy(bool), "shown": g.shown.to_numpy(bool)}
    return tags


def flags(v):
    return bool(np.all((v == 0) | (v == 1)))


# ---------------------------------------------------------------- two matching minutes
def buzz(tags):
    rows = []
    for d, pair in enumerate(PAIRS):
        for a, b in (pair, pair[::-1]):
            A, B = tags[a], tags[b]
            for i in range(5, len(B["t"]) - 1):
                t = B["t"][i]
                ended = np.flatnonzero((A["t"] + 60 <= t - 30) & (A["t"] + 60 > t - 90))
                if not len(ended):
                    continue
                j, past, five = ended[-1], slice(i - 5, i), slice(i - 5, i + 1)
                if not (A["base"][j] and B["base"][i - 5:i + 2].all() and np.isfinite(B["z"][five]).all()
                        and np.isfinite(A["z"][j]) and np.isfinite(B["f"][past]).all()):
                    continue
                if B["z"][i] < 50 or A["z"][j] < 50 or not flags(B["q"][i - 5:i + 2]) or not flags(A["q"][j]):
                    continue
                z, s, other, q = np.round(B["z"][five]), np.round(B["f"][past]), np.round(A["z"][j]), B["q"][past]
                x = [z[5] / 100, (z[5] - z[4]) / 30, (z[5] - z[0]) / 100, s[4] / 10, s.sum() / 50, 2 * q[4], q.sum(),
                     other / 100, abs(other - z[5]) / 100]
                rows.append((d, B["row"][i], A["q"][j], int(2 * B["q"][i] + B["q"][i + 1]), x))
    date, row, cue, y = (np.array([r[k] for r in rows]) for k in range(4))
    x = np.array([r[4] for r in rows])
    near = np.empty((len(y), 60), dtype=int)
    for i in range(len(y)):
        others = np.flatnonzero(date != date[i])
        # Whole numbers after scaling, so equal distances are equal.
        far = np.rint(300 * abs(x[others] - x[i])).sum(1)
        near[i] = [k for _, _, k in sorted(zip(far, row[others], others))[:60]]
    p = np.array([[1 + np.sum(y[n] == k) for k in range(4)] for n in near]) / 64
    truth = np.eye(4)[y]
    step = p.min(1) / 4
    equal = (y == 0) | (y == 3)

    def mean(v):
        return np.mean([v[date == d].mean() for d in range(4)])

    def error(move):
        return ((p + np.outer(move, [1, -1, -1, 1]) - truth) ** 2).sum(1)

    def gain(c, q):
        return mean(error(0 * step) - error((c - q) * step))
    q = cue[near].mean(1)
    knows = equal.astype(float)
    dealt = np.zeros(len(y))
    for d in range(4):
        i = np.flatnonzero(date == d)
        help_ = (error(-q * step) - error((1 - q) * step))[i]
        dealt[i[np.lexsort((i, -np.round(help_, 12)))[:int(cue[i].sum())]]] = 1
    print(f"buzz-clustering {len(y)} {mean(error(0 * step)):.6f} {mean(error((cue - q) * step)):.6f}")
    print(f"  any cue {gain(knows, knows[near].mean(1)):.6f}, this cue {gain(dealt, dealt[near].mean(1)):.6f}")
    print(f"  q as published: any cue {gain(knows, q):.6f}, this cue {gain(dealt, q):.6f}")
    print(f"  bound {mean(error(0 * step) - error(np.where(equal, step, -step))):.6f}")


# ---------------------------------------------------------------- vertical rate gap
def gap(tags):
    rows = []
    for d, (a, b) in enumerate(PAIRS):
        A, B = tags[a], tags[b]
        for i, t in enumerate(A["t"]):
            j = min(range(len(B["t"])), key=lambda k: (round(abs(B["t"][k] - t), 1), B["t"][k])) if abs(B["t"] - t).min() < 31 else -1
            if j < 0 or round(abs(B["t"][j] - t), 1) > 30:
                continue
            both = []
            for T, k in ((A, i), (B, j)):
                w = slice(k - 2, k + 3)
                if k < 2 or k + 3 > len(T["t"]) or abs(np.diff(T["t"][w]) - 60).max() > .01 or not (
                        T["base"][w].all() and np.isfinite(T["z"][w]).all()):
                    break
                f, q, z = T["f"][k - 2:k], T["q"][k - 2:k], T["z"][w]
                if not (np.isfinite(f).all() and (f >= 0).all() and flags(q)):
                    break
                both.append((z[2], z[2] - z[1], z[1] - z[0], f[1], q[0], q[1], z[4] - z[3]))
            if len(both) < 2 or (both[0][5] and both[1][5]):
                continue
            u, v = both
            x = [f(u[k], v[k]) for k in range(5) for f in (lambda r, s: (r + s) / 2, lambda r, s: abs(r - s))]
            rows.append([d, max(u[5], v[5]), abs(u[6] - v[6]), *x])
    rows = np.array(rows, dtype=float)
    pair, cue, y, x = rows[:, 0], rows[:, 1], rows[:, 2], rows[:, 3:]

    def miss(c=None):
        out = np.empty(len(y))
        for d in range(4):
            tr, te = pair != d, pair == d
            v = x if c is None else np.column_stack([x, c])
            m, s = v[tr].mean(0), v[tr].std(0)
            s[s == 0] = 1
            v = (v - m) / s
            stacked = np.vstack([v[tr], np.eye(v.shape[1])])
            w = np.linalg.lstsq(stacked, np.r_[y[tr] - y[tr].mean(), np.zeros(v.shape[1])], rcond=None)[0]
            out[te] = y[te] - y[tr].mean() - v[te] @ w
        return out

    def mae(e):
        return np.mean([abs(e[pair == d]).mean() for d in range(4)])
    base = miss()
    order, n = np.argsort(base, kind="stable"), len(y)
    v = base[order]
    left, total = np.cumsum(v)[:-1], v.sum()
    k = np.arange(1, n)
    cut = np.argmax(left ** 2 / k + (total - left) ** 2 / (n - k)) + 1
    split = np.zeros(n)
    split[order[cut:]] = 1

    def dealt(sign):
        new = np.zeros(n)
        for d in range(4):
            i = np.flatnonzero(pair == d)
            new[i[np.argsort(-sign * base[i], kind="stable")[:int(cue[i].sum())]]] = 1
        return new
    high, low = (mae(base) - mae(miss(dealt(s))) for s in (1, -1))
    print(f"gap-shrink {n} {mae(base):.4f} {mae(miss(cue)):.4f}")
    print(f"  any cue {mae(base) - mae(miss(split)):.4f} with {int(split.sum())} on, this cue {max(high, low):.4f}")
    print(f"  on the largest misses {high:.4f}, on the smallest {low:.4f}")


# ---------------------------------------------------------------- staying deep
def figure(path):
    data = PdfReader(path).pages[127]["/Resources"]["/XObject"]["/Im12"].get_data()
    im = Image.open(BytesIO(data))
    grey, rgb = np.asarray(im.convert("L")), np.asarray(im).astype(int)
    half = dict(zip(range(-6, 6), (0, 1, 1, 2, 3, 3, 4, 4, 5, 6, 6, 7)))
    outline = [(dy, dx) for dy, r in half.items() for dx in (range(-7, 8) if dy == 5 else sorted({-r, r}))] + [(3, -5)]
    dark = grey < 45
    tags = {}
    for name, zero, first, last in (("top", 68, 156, 1085), ("middle", 334, 174, 1085), ("bottom", 600, 278, 1082)):
        per = (966 - 249) / 240
        t = np.array([m for m in range(600, 960) if first <= round(249 + (m - 660) * per) <= last])
        z = []
        for m in t:
            hit = []
            for y in range(zero - 2, zero + 185):
                r, g, b = rgb[y, round(249 + (m - 660) * per)]
                if max(r, g, b) - min(r, g, b) > 55 and not (g > r + 55 and g > b + 55):
                    hit.append(4 * (y - zero))
            z.append(np.median(hit) if hit else np.nan)
        marked = set()
        for col in range(first, last + 1):
            if any(sum(dark[y + dy, col + dx] for dy, dx in outline) >= 31 for y in range(zero + 20, zero + 185)):
                marked.add(int(np.floor(660 + (col - 249) / per)))
        tags[name] = {"t": t * 60., "z": np.array(z), "q": np.array([float(m in marked) for m in t]),
                      "ok": np.ones(len(t), bool), "phase": (t >= 736) & (t < 860)}
    return tags


def rises(tags):
    """[(listener, minute, y, [(features, cue)...])]"""
    out = []
    for b, B in tags.items():
        for i in range(5, len(B["t"]) - 4):
            w, z = slice(i - 5, i + 5), B["z"]
            if not (B["ok"][w].all() and np.isfinite(z[w]).all() and flags(B["q"][i - 5:i])):
                continue
            if z[i] < 300 or z[i - 5:i + 1].min() < 200 or z[i - 1] - z[i] > 40 or z[i - 2] - z[i] > 60:
                continue
            sides = []
            for a, A in tags.items():
                past = np.flatnonzero(A["t"] <= B["t"][i] + 1e-6)
                if a == b or len(past) < 6 or B["t"][i] - A["t"][past[-1]] >= 60 - 1e-6:
                    continue
                j = past[-1]
                y = A["z"][j - 5:j + 1]
                if not (A["ok"][j - 5:j + 1].all() and np.isfinite(y).all() and y.min() >= 200 and flags(A["q"][j - 5:j - 2])):
                    continue
                x = [1.]
                for v in (z[i - 5:i + 1], y):
                    x += [v[5] / 500, (v[5] - v[4]) / 100, (v[5] - v[3]) / 100, (v[5] - v[0]) / 100, abs(v[5] - v[4]) / 100]
                x += [abs(z[i] - y[5]) / 200, B["q"][i - 5:i - 2].max(), B["q"][i - 2:i].max(), float(B["phase"][i])]
                sides.append((np.array(x), int(A["q"][j - 5:j - 2].max())))
            if sides:
                out.append((b, i, int(z[i] - z[i + 4] >= 150), sides))
    return out


def gulf(tags, path):
    train = []
    for pair in PAIRS:
        train += rises({n: {**tags[n], "ok": tags[n]["base"] | tags[n]["shown"], "phase": tags[n]["shown"] & ~tags[n]["base"]}
                        for n in pair})
    x = np.array([s[0] for r in train for s in r[3]])
    y = np.array([r[2] for r in train for _ in r[3]], dtype=float)
    w, ridge = np.zeros(x.shape[1]), np.r_[0, np.ones(x.shape[1] - 1)]
    for _ in range(50):
        p = 1 / (1 + np.exp(-x @ w))
        move = np.linalg.solve((x.T * (p * (1 - p))) @ x + np.diag(ridge), x.T @ (y - p) - ridge * w)
        w += move
        if abs(move).max() < 1e-12:
            break
    cases = rises(figure(path))
    size = defaultdict(int)
    for c in cases:
        size[c[0]] += 1

    def scores(on):
        """Weighted Brier score with the marks given per minute."""
        total = 0
        for (b, _, y, sides), marks in zip(cases, on):
            s = np.array([v @ w for v, _ in sides]) - .4 * np.array(marks)
            total += (y - np.mean(1 / (1 + np.exp(-s)))) ** 2 / size[b] / len(size)
        return total
    none = [[0] * len(c[3]) for c in cases]
    base = scores(none)

    def deal(use):
        """Best total gain for exactly k marks among the minutes in `use`, over every k."""
        table = np.zeros(1)
        for n in use:
            b, _, y, sides = cases[n]
            s = np.array([v @ w for v, _ in sides])
            plain = (y - np.mean(1 / (1 + np.exp(-s)))) ** 2
            pick = []
            for k in range(len(s) + 1):
                tries = [np.mean(1 / (1 + np.exp(-s + .4 * np.isin(range(len(s)), c)))) for c in combinations(range(len(s)), k)]
                pick.append(max(plain - (y - m) ** 2 for m in tries) / size[b] / len(size))
            new = np.full(len(table) + len(s), -np.inf)
            for k, g in enumerate(pick):
                new[k:k + len(table)] = np.maximum(new[k:k + len(table)], table + g)
            table = new
        return table[sum(q for n in use for _, q in cases[n][3])]
    everyone = range(len(cases))
    print(f"gulf-ascent {len(cases)} {base:.6f} {scores([[q for _, q in c[3]] for c in cases]):.6f}")
    print(f"  any cue {base - scores([[1 - c[2]] * len(c[3]) for c in cases]):.6f}, this cue {deal(everyone):.6f}")
    print(f"  marks kept for each whale {sum(deal([n for n in everyone if cases[n][0] == b]) for b in size):.6f}")
    print(f"  marked rows {sum(q for c in cases for _, q in c[3])} of {sum(len(c[3]) for c in cases)}; "
          f"every row marked {base - scores([[1] * len(c[3]) for c in cases]):.6f}")


if __name__ == "__main__":
    data = read(sys.argv[1])
    buzz(data)
    gap(data)
    gulf(data, sys.argv[2])
