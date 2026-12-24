"""Usage: python3 -s -E experiments/adeon_spacing.py                    # self-tests, the numbers of the card, then 3 recordings from sound
       python3 -s -E experiments/adeon_spacing.py --check N|all [--procs P]

Spacing of the pulses inside sperm whale clicks, in ms, for click trains of adeon-trains/trains.csv, measured by two programs.
What the columns mean and how good the values are is in adeon-spacing/README.md. Sound is streamed and not kept.
"""

import argparse
import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import adeon_trains as at
from adeon_clicks import FS, clicks, encounters

HERE = Path(__file__).resolve().parent / "adeon-spacing"
BLOCK, FREE, TURNS = 12, 0.018, 400  # clicks per block; s without another click on either side; random sets
AGREE = 0.3  # ms, both programs


def read(name):
    return at.read(f"../adeon-spacing/{name}")


def top(y, lag, i=None):
    """Lag of the highest point (or of point i), by a parabola through its neighbours, and its height."""
    i = int(np.argmax(y)) if i is None else i
    if not 0 < i < len(y) - 1:
        return float(lag[i]), float(y[i])
    a, b, c = y[i - 1 : i + 2]
    return float(lag[i] + (lag[1] - lag[0]) * 0.5 * (a - c) / (a - 2 * b + c - 1e-12)), float(y[i])


def aligned(w, u, arm):
    """Four channels moved onto each click's direction u and summed; arm is the travel time along an arm in samples."""
    lead = -arm * np.column_stack([u[:, 2], u[:, 0], 0 * u[:, 0], u[:, 1]])
    turn = np.exp(2j * np.pi * np.fft.rfftfreq(w.shape[1])[None, :, None] * lead[:, None])
    return np.fft.irfft((np.fft.rfft(w, axis=1) * turn).sum(2), n=w.shape[1], axis=1)


def unclipped(y, lag, v):
    """The lag within 0.35 ms of v where the summed curve is highest if no block is clipped."""
    y = np.where(np.abs(lag - v) <= 0.35, y, -np.inf)
    i = int(np.argmax(y))
    return top(y, lag, i)[0] if 0 < i < len(y) - 1 and np.isfinite(y[i - 1 : i + 2]).all() else float(lag[i])


# ---------------------------------------------------------------- first program: magnitudes averaged click by click


def first(h, c, free, seed):
    """h: recording, 1 to 7.8 kHz. Returns spacing, grade, and spacing without clipping."""
    from scipy.ndimage import gaussian_filter1d as smooth

    k = np.round(c[:, 0] * FS).astype(int)
    inside = (k > 96) & (k < len(h) - 416)
    k, c, free = k[inside], c[inside], free[inside]
    if free.sum() < 72:
        return None
    w = h[k[:, None] + np.arange(-96, 416)]
    w = (w / np.abs(w).max((1, 2))[:, None, None] * 32000).astype("i2")[free].astype("f4")
    a = aligned(w, c[free, 4:], 5.2) / 4
    j = np.maximum(np.abs(a[:, 70:122]).argmax(1) + 70 - 80, 0)[:, None] + np.arange(320)
    x = np.take_along_axis(a, j, 1) * np.r_[np.hanning(40)[:20], np.ones(260), np.hanning(80)[40:]]
    P = np.abs(np.fft.rfft(x, 2048, axis=1))[:, 192:960] ** 2
    lag = np.arange(64, 704) / 64
    use = (lag >= 1.9) & (lag <= 9)

    def curves(Y):
        y = np.abs(np.fft.fft(Y * np.hanning(768), 8192, axis=1)[:, 64:704]) / 768
        y = np.log(np.array([g.mean(0) for g in np.array_split(y, len(y) // BLOCK)]))
        y = (smooth(y, 3.84, axis=1) - smooth(y, 32, axis=1))[:, use]
        return y / (1.4826 * np.median(np.abs(y - np.median(y, 1, keepdims=True)), 1, keepdims=True))

    L = np.log(P + 1e-9 * P.max(1, keepdims=True))
    L -= L.mean(1, keepdims=True)
    R = P / smooth(P, 60, axis=1)
    full = curves(L / L.std(1, keepdims=True))
    y, z = np.clip(full, -3, 3), np.clip(curves(R - R.mean(1, keepdims=True)), -3, 3)
    peak = lambda q: top(q.sum(0) / np.sqrt(len(q)), lag[use])  # noqa: E731
    (v, height), n = peak(y), y.shape[1]
    move = np.random.default_rng(seed).integers(0, n, (TURNS, len(y), 1))
    chance = sum((np.take_along_axis(y, (np.arange(n) + m) % n, 1).sum(0) / np.sqrt(len(y))).max() >= height for m in move)
    if chance or abs(v - peak(z)[0]) >= 0.15:
        return v, "none", v
    a, b = (peak(y[i])[0] for i in np.array_split(np.arange(len(y)), 2))
    return v, "A" if abs(a - b) < 0.15 else "B", unclipped(full.sum(0), lag[use], v)


# ---------------------------------------------------------------- second program: log spectra averaged first

LAG = np.arange(1.9, 9.01, 0.02)
F = np.fft.rfftfreq(1024, 1 / FS)
BAND = (F >= 1500) & (F <= 7500)
WAVE = np.exp(2j * np.pi * F[BAND][:, None] * LAG[None] / 1000) * np.hanning(BAND.sum())[:, None]


def second(x, c, free, seed):
    """x: recording as it is. Returns spacing, grade, and spacing without clipping."""
    from scipy.ndimage import gaussian_filter1d as smooth
    from scipy.ndimage import median_filter
    from scipy.signal.windows import tukey

    k = np.round(c[free, 0] * FS).astype(int)
    inside = (k > 300) & (k < len(x) - 700)
    k, u = k[inside], c[free][inside, 4:]
    if len(k) < 48:
        return None
    part = [slice(i, i + 2000) for i in range(0, len(k), 2000)]
    b = np.concatenate([aligned(x[k[i][:, None] + np.arange(-224, 352)], u[i], 5.25) for i in part])[:, 32:-32].astype("f4")
    b = np.round(b / (np.abs(b).max(1, keepdims=True) + 1e-20) * 30000).astype("i2").astype("f4")
    b = b - b.mean(1, keepdims=True)
    P = np.abs(np.fft.rfft(b[:, 32:416] * tukey(384, 0.1)[None], 1024, axis=1))[:, BAND] ** 2
    n = len(P) // BLOCK
    mean = lambda q: q[: n * BLOCK].reshape(n, BLOCK, -1).mean(1)  # noqa: E731

    def level(y):
        y = y - median_filter(y, size=(1, 101), mode="nearest")
        spread = 1.4826 * np.median(np.abs(y - np.median(y, 1, keepdims=True)), 1, keepdims=True)
        return y / (spread + 1e-9)

    def peak(y):
        y = smooth(y, 2)
        i = int(np.argmax(y[2:-2])) + 2
        return top(y, LAG, i)

    L = mean(np.log(P + 1e-3 * P.mean(1, keepdims=True)))
    full = level(np.abs((L - smooth(L, 38.4, axis=1)) @ WAVE))
    y, z = np.clip(full, -6, 6), np.clip(level(mean(np.abs((P / P.sum(1, keepdims=True)) @ WAVE))), -6, 6)
    (v, height), m, rng = peak(y.sum(0) / np.sqrt(n)), len(LAG), np.random.default_rng(seed)
    move = [rng.integers(0, m, n)[:, None] for _ in range(TURNS)]
    chance = sum(peak(y[np.arange(n)[:, None], (np.arange(m)[None] + q) % m].sum(0) / np.sqrt(n))[1] >= height for q in move)
    if chance or abs(v - peak(z.sum(0))[0]) > 0.15:
        return v, "none", v
    a, b = peak(y[: n // 2].sum(0))[0], peak(y[n // 2 :].sum(0))[0]
    return v, "A" if abs(a - b) <= 0.15 else "B", unclipped(smooth(full.sum(0), 2), LAG, v)


# ---------------------------------------------------------------- rebuilding rows from sound


def numbers(c):
    """{name in the tracker of #1545: number in adeon-trains/trains.csv} and the clicks of each name."""
    some = at.follow(c[:, 0], c[:, 4:])
    x = [k for k, i in enumerate(some) if np.median(c[i, 2]) >= at.SPERM]
    order = sorted(x, key=lambda k: (c[some[k][0], 0], c[some[k][-1], 0], k))
    return {k: n + 1 for n, k in enumerate(order)}, some


def by_time(r, c, some, free, number):
    """Name of a train of the second recorder, whose recordings are not in adeon-trains, from its clicks used and times."""

    def far(k):
        t = c[some[k][free[some[k]]], 0]
        return abs(t[0] - float(r["start_s"])) + abs(t[-1] - float(r["end_s"])) + abs(len(t) - int(r["clicks_used"]))

    return min((k for k in number if free[some[k]].sum() >= 72), key=far)


def rebuild(job):
    """Both values of the listed trains of one recording, from its public sound."""
    from scipy.signal import butter, sosfiltfilt

    row, rows = job
    x = at.sound(row)
    h = sosfiltfilt(butter(4, [1000, 7800], fs=FS, btype="bandpass", output="sos"), x, axis=0).astype("f4")
    c = clicks(x).astype("f8")
    d = np.diff(c[:, 0], prepend=-1e9, append=1e9)
    free, stem = np.minimum(d[1:], d[:-1]) > FREE, Path(row["path"]).stem
    number, some = numbers(c)
    name, out = {str(n): k for k, n in number.items()}, []
    for r in rows:
        k = name[r["train"]] if r["train"] else by_time(r, c, some, free, number)
        i = some[k]
        v, g, v0 = first(h, c[i], free[i], [zlib.crc32(stem.encode()), k])
        w, q, w0 = second(x, c[i], free[i], zlib.crc32(f"{stem}{k}".encode()))
        out.append(("" if g == "none" else f"{v:.3f}", g, "" if q == "none" else f"{w:.4f}", q, f"{(v0 + w0) / 2:.3f}" if "none" not in (g, q) and abs(v - w) <= AGREE else ""))
    return out


def check(some, procs):
    rows = {}
    for r in read("spacing.csv"):
        rows.setdefault(r["file"], []).append(r)
    files = [f for f in at.read("files.csv") + read("second-files.csv") if Path(f["path"]).stem in rows]
    pick = files if some == "all" else [files[i] for i in np.random.default_rng().permutation(len(files))[: int(some)]]
    same = trains = 0
    with at.pool(procs) as p:
        for f, got in zip(pick, p.imap(rebuild, [(f, rows[Path(f["path"]).stem]) for f in pick]), strict=True):
            old = [(r["first_ms"], r["first_grade"], r["second_ms"], r["second_grade"], r["unclipped_ms"]) for r in rows[Path(f["path"]).stem]]
            ok = sum(a == b for a, b in zip(old, got, strict=True))
            same, trains = same + ok, trains + len(old)
            if ok < len(old) or len(pick) < 20:
                print(f"{Path(f['path']).stem}: {ok} of {len(old)} trains the same", flush=True)
    print(f"{same} of {trains} trains in {len(pick)} recordings give the same two values and grades")
    raise SystemExit(same < trains)


# ---------------------------------------------------------------- the numbers of the card


def num(r, k):
    return float(r[k]) if r[k] else np.nan


def near(d, what):
    d = np.abs(np.asarray(d, float))
    print(f"  {what:46s} {len(d):4d} | within 0.15 ms {np.mean(d <= 0.15):4.0%}, 0.3 ms {np.mean(d <= 0.3):4.0%} | median {np.median(d):.3f} ms")


def agreement(t):
    both = [r for r in t if r["first_ms"] and r["second_ms"]]
    d = np.array([num(r, "second_ms") - num(r, "first_ms") for r in both])
    use = [r for r in t if r["spacing_ms"]]
    assert len(use) == np.sum(np.abs(d) <= AGREE)
    print(f"{len(t)} trains tried; first program accepts {sum(bool(r['first_ms']) for r in t)}, second {sum(bool(r['second_ms']) for r in t)}, both {len(both)}")
    near(d, "same train, two programs")
    print(f"  apart by more than {AGREE} ms: {np.sum(np.abs(d) > AGREE)}")
    print(f"  moved by more than 0.1 ms without the limit on single peaks: {sum(abs(num(r, 'unclipped_ms') - num(r, 'spacing_ms')) > 0.1 for r in use)}")
    kind = [("small", "medium", "large")[(num(r, "spacing_ms") >= 3.5) + (num(r, "spacing_ms") > 5.5)] for r in use]
    print(f"  with a spacing: {len(use)}, of the first recorder {sum(bool(r['train']) for r in use)}; {({k: kind.count(k) for k in ('small', 'medium', 'large')})}")
    where = [f"{r['recorder']} {r['file'].split('.')[1][:8]}" for r, k in zip(use, kind, strict=True) if k == "large"]
    print("  large values by recorder and date:", {k: where.count(k) for k in sorted(set(where))})


def released(t):
    """What the 692 rows of the first recorder are, and the trains on which the programs disagree."""
    known = {(r["file"], r["train"]): r for r in at.read("trains.csv")}
    use = [r for r in t if r["spacing_ms"] and r["train"]]
    where = [r["recorder"] for r in use]
    day = [r["file"].split(".")[1][:8] for r in use]
    close = lambda q: sum(k["near_15"] == "1" for k in q)  # noqa: E731
    all_no = [k for k in known.values() if k["echo"] == "no"]
    print(f"\n{len(use)} rows with a spacing in adeon-trains/trains.csv: {({k: where.count(k) for k in sorted(set(where))})}, on {len(set(day))} dates, "
          f"{sum('20191028' <= d <= '20191104' for d in day)} from 28 October to 4 November 2019")  # fmt: skip
    print(f"  another train within 15 deg: {close(known[r['file'], r['train']] for r in use)} of {len(use)}; of all rows with echo = no {close(all_no)} of {len(all_no)}")
    both = [(num(r, "first_ms"), num(r, "second_ms"), r) for r in t if r["first_ms"] and r["second_ms"]]
    apart = [(min(a, b) / max(a, b), r) for a, b, r in both if abs(a - b) > AGREE]
    half = [r for q, r in apart if 0.45 <= q <= 0.55]
    print(f"  of {len(apart)} trains apart by more than {AGREE} ms, one value is half the other (0.45 to 0.55) in {len(half)}: rows {', '.join(r['row'] for r in half)}; "
          f"both programs grade B: {sum(r['first_grade'] == r['second_grade'] == 'B' for r in half)}")  # fmt: skip


def bottom(t):
    """A bottom echo comes 2 * height * sin(elevation) / c after its click. Does one spacing or one height fit a group better?"""
    known = {(r["file"], r["train"]): r for r in at.read("trains.csv")}
    date = lambda r: "{}-{}-{}".format(*(r["file"].split(".")[1][i:j] for i, j in ((0, 4), (4, 6), (6, 8))))  # noqa: E731
    met = {s: encounters({date(r) for r in known.values() if r["recorder"][:3] == s}) for s in ("BLE", "SAV")}
    group = {}
    for r in t:
        if r["train"] and r["second_grade"] == "A":
            v, up = num(r, "second_ms"), np.sin(np.radians(num(known[r["file"], r["train"]], "elevation_deg")))
            group.setdefault((r["recorder"][:3], met[r["recorder"][:3]][date(r)], (v > 3.5) + (v > 5.5)), []).append((v, max(up, 0.05)))
    miss = []
    for v, up in (np.array(g).T for g in group.values() if len(g) >= 12):
        miss.append((np.median(np.abs(v - np.median(v))), np.median(np.abs(v - np.median(v / up) * up))))
    one, height = np.array(miss).T
    print(f"\nbottom echo: {len(miss)} groups of 12 or more trains (encounter and size, second program, grade A); one spacing fits better in {sum(one < height)}, "
          f"median miss {one.min():.2f} to {one.max():.2f} ms, against {height.min():.2f} to {height.max():.2f} ms for one height")  # fmt: skip


def recorders(t):
    row = {r["row"]: r for r in t}
    p = [(row[r["first_recorder"]], row[r["second_recorder"]]) for r in read("pairs.csv")]
    whale = {}  # rows that a chain of pairs joins are one whale
    for a, b in p:
        one = whale.get(a["row"], {a["row"]}) | whale.get(b["row"], {b["row"]})
        whale |= dict.fromkeys(one, one)
    print(f"\n{len(p)} trains heard by both recorders, all in one encounter")
    for key, grades, what in (("first", "AB", "first program, accepted at both"), ("second", "AB", "second program, accepted at both"), ("second", "A", "second program, grade A at both")):
        q = [(num(a, f"{key}_ms"), num(b, f"{key}_ms"), a["file"].split(".")[1][:8], a["row"], b["row"]) for a, b in p if a[f"{key}_grade"] in grades and b[f"{key}_grade"] in grades]
        near([a - b for a, b, *_ in q], what)
        near([a[0] - b[1] for a in q for b in q if a[2] == b[2] and b[4] not in whale[a[3]]], "   other whales of the day")
        print(f"     mean over 3.5 ms: {sum((a + b) / 2 > 3.5 for a, b, *_ in q)}")


def planted():
    p = read("planted.csv")
    real, bare = [r for r in p if r["one_pulse"] == "0"], [r for r in p if r["one_pulse"] == "1"]
    ok = lambda r: bool(r["first_ms"] and r["second_ms"]) and abs(num(r, "first_ms") - num(r, "second_ms")) <= AGREE  # noqa: E731
    mid = lambda r: (num(r, "first_ms") + num(r, "second_ms")) / 2 - num(r, "whale_ms")  # noqa: E731
    print(f"\n{len(real)} trains of planted whales and {len(bare)} with one pulse and echoes, against the whale's own spacing")
    for f, what in ((lambda r: True, "both programs agree"), (lambda r: r["far_exit"] == "0", "   pulse exit near the axis"), (lambda r: r["far_exit"] == "1", "   pulse exit far from the axis")):
        q = [r for r in real if f(r)]
        near([mid(r) for r in q if ok(r)], f"{what}, {sum(map(ok, q)) / len(q):.0%} of {len(q)}")
    for k in ("first", "second"):
        near([num(r, f"{k}_ms") - num(r, "whale_ms") for r in real if r[f"{k}_ms"]], f"{k} program alone")
    far = [mid(r) for r in real if r["far_exit"] == "1" and ok(r)]
    print(f"  far exit, median error of those within 0.3 ms: {np.median([x for x in far if abs(x) < 0.3]):+.2f} ms")
    twice = [((num(r, "first_ms") + num(r, "second_ms")) / 2) / num(r, "whale_ms") for r in real if ok(r)]
    print(f"  agreed values at half or double the whale's spacing (within 10%): {sum(abs(q - 0.5) <= 0.05 or abs(q - 2) <= 0.2 for q in twice)}")
    print("  false finds:", {"first": sum(bool(r["first_ms"]) for r in bare), "second": sum(bool(r["second_ms"]) for r in bare), "agree": sum(map(ok, bare))})


def self_test():
    rng = np.random.default_rng(0)
    n, u = 144, np.array([[0.6, 0.0, 0.8]])
    c = np.column_stack([1 + 0.7 * np.arange(n), np.zeros((n, 3)), np.repeat(u, n, 0)])
    x = 0.3 * rng.normal(size=(int(FS * (c[-1, 0] + 1)), 4))
    s = np.arange(-24, 25)
    for lag, loud in ((0, 1), (4.2, 0.7)):
        for ch, arm in enumerate((u[0, 2], u[0, 0], 0, u[0, 1])):
            t = c[:, 0] * FS + lag * FS / 1000 - 5.25 * arm
            k = np.round(t).astype(int)
            z = (k[:, None] + s - t[:, None]) / FS
            np.add.at(x[:, ch], k[:, None] + s, loud * np.exp(-0.5 * (z / 8e-5) ** 2) * np.cos(2 * np.pi * 3500 * z))
    for f in (first, second):
        v, g, w = f(x, c, np.ones(n, bool), 1)
        assert g == "A" and abs(v - 4.2) < 0.05 and abs(w - 4.2) < 0.05, (f.__name__, v, g)
    known = {(r["file"], r["train"]): r for r in at.read("trains.csv")}
    t = read("spacing.csv")
    assert [int(r["row"]) for r in t] == list(range(1, len(t) + 1))
    for r in t:
        if r["train"]:
            k = known[r["file"], r["train"]]
            assert k["echo"] == "no" and k["recorder"] == r["recorder"] and float(k["start_s"]) <= float(r["start_s"]) + 0.1 and float(r["end_s"]) <= float(k["end_s"]) + 0.1
    at.none_reserved([(r["recorder"][:3], Path(r["path"]).stem) for r in read("second-files.csv") + read("planted-hosts.csv")])
    print("self-tests passed: both programs find a made-up spacing; no recording, also none that hosts planted whales, shares an encounter with a reserved date; every train number leads to its row in adeon-trains/trains.csv\n")
    return t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", metavar="N")
    ap.add_argument("--procs", type=int, default=1)
    a = ap.parse_args()
    if not a.check:
        t = self_test()
        agreement(t)
        released(t)
        bottom(t)
        recorders(t)
        planted()
        print()
    check(a.check or 3, a.procs)


if __name__ == "__main__":
    main()
