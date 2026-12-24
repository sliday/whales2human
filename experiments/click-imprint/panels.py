"""Optional Figure S10 cross-reference. Never uses a tag sensor or a caller credit."""

import csv
import sys
from pathlib import Path
from hashlib import sha256

import numpy as np
import pymupdf

FIGURE = "e5a4f5e094280f0a0d87edbc5c77c909dd2be62757c5d070232389cb9258dd5a"
POWER = "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60"
N = 92


def bands(hz):
    masks = np.equal.outer(np.arange(1, 13), np.floor(hz / 1000))
    return masks.T / masks.sum(1)


def profile(x):
    x = x - x.mean(-1, keepdims=True)
    x = x - x.mean(-2, keepdims=True)
    norms = np.linalg.norm(x, axis=(-2, -1), keepdims=True)
    return x / np.where(norms, norms, 1)


def panel(doc, index, stored=False):
    page = doc[6]
    pix = pymupdf.Pixmap(doc, index)
    box, tr = page.get_image_rects(index, transform=True)[0]
    assert (
        tr.a > 0
        and tr.d < 0
        and tr.b == tr.c == 0
        and (pix.width, pix.height) == (1545, 586)
    )
    rgb = np.frombuffer(pix.samples, dtype=np.uint8).reshape(586, 1545, pix.n)
    image = 255 - rgb[:, :, : pix.n - pix.alpha].mean(2)
    if not stored:
        image = image[::-1]
    x = (np.arange(1545) + 0.5) / 1545
    y = (np.arange(586) + 0.5) / 586
    hz = (1 - y) * 15000
    trace = image[(hz >= 1000) & (hz < 13000)].mean(0)
    trace -= trace.mean()
    c = np.arange(8000, 11001) / 100
    power = np.exp(-2j * np.pi * np.outer(c, x)) @ trace
    j = np.argmax(abs(power))
    slots = (np.arange(-1, 113) - np.angle(power[j]) / (2 * np.pi)) / c[j]
    slots = slots[(slots >= 0) & (slots < 1)]
    print(
        index,
        "stored" if stored else "displayed",
        c[j],
        round(abs(power[j]) / sum(abs(trace)), 4),
        "slots",
        len(slots),
    )
    assert len(slots) == 95

    def sample(ms, t, f):
        mask = abs(ms - t[:, None]) <= 1
        return (mask / mask.sum(1, keepdims=True)) @ image.T @ bands(f)

    data = sample(x * 1430, slots * 1430, hz)
    fixed = 27 + 15 * np.arange(N)
    # The literal ±1 ms includes the column centred exactly at 1001 ms.
    cols = abs((2 * np.arange(1545) + 1) * 1430 - 3090 * fixed[:, None]) <= 3090
    literal = (cols / cols.sum(1, keepdims=True)) @ image.T @ bands(hz)
    frame = page.get_drawings()[0 if index == 102 else 5]["rect"]

    def clock(u):
        return 1430 * (box.x0 + u * box.width - frame.x0) / frame.width

    ms = clock(x)
    t = clock(slots)
    f = 15000 * (frame.y1 - box.y0 - y * box.height) / frame.height
    if not stored:
        for radius, cut in ((2, 1), (2, 16), (2, 64), (1, 16)):
            active = [
                i
                for i, v in enumerate(t)
                if image[:, abs(ms - v) <= radius].max() >= cut
            ]
            assert active == list(range(1, 93))
        print(
            "blank slots 0 93 94, worst residual ms",
            round(max(abs(t[1:93] - fixed)), 5),
        )
    return np.stack(
        [data[i : i + N] for i in range(4)]
        + [literal, sample(ms, t[1:93], f), sample(ms, fixed, f)]
    )


def similarity(windows, q):
    return profile(windows).reshape(len(windows), -1) @ profile(q).reshape(len(q), -1).T


def middle(a, b):
    def remove(x, trend):
        v = x[8:78].reshape(14, 5, 12)
        for k in range(3):
            v = v - v.mean(k, keepdims=True)
        if trend:
            t = (np.arange(14) - 6.5)[:, None, None]
            v = v - t * (t * v).sum(0) / (t * t).sum()
        return v / np.linalg.norm(v)

    for trend in (False, True):
        x, y = remove(a, trend), remove(b, trend)
        rival = max(
            (x * np.roll(y, k, axis)).sum()
            for axis, n in enumerate((14, 5))
            for k in range(1, n)
        )
        print(
            "middle, detrend",
            trend,
            round((x * y).sum(), 6),
            "best rotation",
            round(rival, 6),
        )


def compare(doc, index, windows, keys, i, j):
    q = panel(doc, index)
    all_scores = similarity(windows, q)

    def show(name, y):
        d = np.abs(np.arange(len(y)) - i) >= N
        print(
            name,
            "rank",
            1 + sum(np.delete(y, i) >= y[i]),
            "best",
            keys[y.argmax()],
            round(y.max(), 7),
            "target, other, disjoint",
            *(round(v, 7) for v in (y[i], y[j], y[d].max())),
        )

    y = all_scores[:, :4]
    show("unconstrained", y.max(1))
    winner = y.max(1).argmax()
    print(
        "best, target slots and table start difference",
        y[winner].argmax(),
        y[i].argmax(),
        winner - i,
    )
    show("stored", similarity(windows, panel(doc, index, True)[:4]).max(1))
    for n, name in enumerate(("literal", "active", "frame fixed"), 4):
        show(name, all_scores[:, n])
    targets = np.stack(
        [
            np.roll(a, k, axis=0)
            for a in (windows[i], windows[i, ::-1])
            for k in range(N)
        ]
    )
    for query in (q[:4], q[5:6]):
        ranks = similarity(targets, query).max(1)
        best = query[similarity(targets[:1], query)[0].argmax()]
        print("within rank", 1 + sum(ranks[1:] >= ranks[0]))
        for h in (slice(46), slice(46, None)):
            print(
                "half target, other",
                similarity(windows[[i, j], h], best[None, h]).ravel().round(6),
            )
    codes = np.repeat(np.arange(17), [8] + [5] * 14 + [7, 7])
    ranks = []
    for m in [codes >= 4, codes < 15] + [codes != k for k in range(17)]:
        y = similarity(windows[:, m], q[5:6, m]).ravel()
        ranks.append(1 + sum(np.delete(y, i) >= y[i]))
    print("omission ranks", np.array(ranks))
    middle(q[5], windows[i])


def main(pdf, table):
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    assert sha256(pdf.read_bytes()).hexdigest() == FIGURE
    assert sha256(table.read_bytes()).hexdigest() == POWER
    with table.open() as f:
        rows = csv.reader(f)
        freq = np.array(next(rows)[2:], float)
        data = sorted((int(i), int(j), x) for i, j, *x in rows)
    keys = [(i, j) for i, j, _ in data]
    assert len(set(keys)) == len(keys) == 7168
    power = np.array([x for _, _, x in data], float)
    assert np.isfinite(power).all() and power.min() >= 0
    scores = np.log10(np.maximum(power, 1e-30)) @ bands(freq)
    windows = np.lib.stride_tricks.sliding_window_view(scores, (N, 12))[:, 0]
    i, j = (keys.index((k, 1)) for k in (8610, 8516))
    for p in (i, j):
        assert keys[p : p + N] == [
            (keys[p][0] + d, k + 1)
            for d, n in enumerate([8] + [5] * 14 + [7, 7])
            for k in range(n)
        ]
    with pymupdf.open(pdf) as doc:
        compare(doc, 102, windows, keys, i, j)
        compare(doc, 103, windows, keys, j, i)
    print("between tables")
    middle(windows[i], windows[j])


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
