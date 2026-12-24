"""Does gap order survive moving just one frequency band? See bands.md."""

import sys
from itertools import product
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import order
from score import SHIFTS, reversed_gaps, template, unit, vector

CUTS = (0.9, 1.5)


def weights(rate, cut):
    j = np.arange(-12 * rate, 12 * rate + 1)
    w = np.sinc(2 * cut * j / rate) * np.kaiser(len(j), 8.6)
    return w / w.sum()


def test(x, rate, early, late, cut):
    d = np.diff(x.astype(float), 2, axis=0)
    w = weights(rate, cut)
    slow = np.column_stack([np.convolve(v, w, mode="same") for v in d.T])
    edge = len(w) // 2
    slow[:edge] = slow[-edge:] = np.nan
    bands = (d, slow, d - slow)
    full, lo, hi = [
        template(np.stack([vector(z, t, rate) for t in early])) for z in bands
    ]

    def values(t):
        pos = (t + np.array(SHIFTS)[:, None]) * rate
        i = np.floor(pos).astype(int)
        ix = i[:, :, None] + np.arange(-3, 2)
        assert ix.min() >= edge and ix.max() + 1 < len(d) - edge
        f = (pos - i)[:, :, None, None]

        def sample(z):
            return ((1 - f) * z[ix] + f * z[ix + 1]).reshape(len(SHIFTS), len(t), -1)

        def project(z, model):
            return unit(z).mean(1) @ model

        whole, a, b = map(sample, bands)
        return np.concatenate(
            [
                project(whole[:3], full),
                project(a[:1] + b[1:], full),
                project(b[:1] + a[1:], full),
                project(a[:3], lo),
                project(b[:3], hi),
            ]
        )

    votes = np.stack([values(t) - values(reversed_gaps(t)) for t in late])
    assert np.isfinite(votes).all()
    miss = np.flatnonzero(votes[:, 0] < 0) + 1
    h = (0.5 + 0.5 * np.sign(votes)).sum(0)

    def pair(i):
        return (h[i] + h[i + 1]) / 2

    counts = np.array(
        [
            h[0],
            pair(1),
            pair(3),
            pair(7),
            pair(5),
            pair(9),
            h[11],
            pair(12),
            h[14],
            pair(15),
        ]
    )
    print(cut, len(late), *counts, "miss", next(iter(miss), 0))
    return counts / len(late), counts


def summarize(dates):
    x = np.array(dates)
    loss_h = x[:, 0] - x[:, 2]
    loss_l = x[:, 0] - x[:, 3]
    delta = loss_h - loss_l
    y = np.column_stack((loss_h, loss_l, x[:, 8] - x[:, 9], delta))
    out = (y.sum(0) - y) / (len(y) - 1)
    may = (y.sum(0) - y[-2:].mean(0)) / (len(y) - 1)
    signs = np.array(list(product((-1, 1), repeat=len(y))))
    print("percent", np.round(100 * x.mean(0), 5))
    print("loss fast, loss slow, fast vs shift, difference")
    print("all", y.mean(0) * 100, "May", may * 100)
    print("omit min", out.min(0) * 100, "max", out.max(0) * 100)
    print(
        "positive",
        sum(delta > 0),
        "rank",
        sum(signs @ delta >= delta.sum() - 1e-12),
        "of",
        len(signs),
    )
    h, l, adv, _ = np.vstack((y.mean(0), may, out)).T
    return np.all((h >= 0.05) & (l < 0.02) & (adv >= 0.05)) and sum(delta > 0) >= 7


def main(table, folder):
    data = order.inputs(table)
    for rate, cut in product((10, 12.5), CUTS):
        w = weights(rate, cut)
        f = np.fft.rfftfreq(131072, 1 / rate)
        g = np.fft.rfft(w, 131072) * np.exp(2j * np.pi * f * 12)
        print(
            "filter", rate, cut, max(abs(g[f <= 0.6] - 1)), max(abs(g[f >= cut + 0.3]))
        )
    print(
        "sensor cutoff N full shifted move-fast move-slow same at 0.25 slow shifted fast shifted"
    )
    totals = {k: [] for k in product("AM", CUTS)}
    n = m = 0
    for day in order.DAYS:
        scores = {k: [] for k in totals}
        for tag in day:
            raw, rate, early, late = order.record(tag, folder, *data)
            assert min(len(early), len(late)) >= 20
            n += len(early)
            m += len(late)
            for (sensor, cut), rows in scores.items():
                print(sensor, end=" ")
                rows.append(test(raw[sensor], rate, early, late, cut))
        for k, rows in scores.items():
            rates, counts = zip(*rows)
            totals[k].append((np.mean(rates, 0), np.sum(counts, 0)))
    assert (n, m) == (2005, 2445)
    for k, rows in totals.items():
        dates, counts = zip(*rows)
        print(*k, "pooled", np.sum(counts, 0))
        print("passed", summarize(dates))


if __name__ == "__main__":
    np.set_printoptions(precision=5, linewidth=140)
    main(*sys.argv[1:])
