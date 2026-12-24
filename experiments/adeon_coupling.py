"""Usage: python3 -s -E experiments/adeon_coupling.py --supply CLICKS_DIR FILES.csv [--split dev] [--procs N] [--out TABLE.pkl]
       python3 -s -E experiments/adeon_coupling.py --moved CLICKS_DIR FILES.csv [--sizes MS ...] [--real] --out ROWS.npz
       python3 -s -E experiments/adeon_coupling.py --scan CLICKS_DIR FILES.csv [--split held] [--detector second]
       python3 -s -E experiments/adeon_coupling.py --digest CLICKS_DIR FILES.csv [--split dev]
       python3 -s -E experiments/adeon_coupling.py --test

Can ADEON's four-channel bottom recorders test the 2 ms push of T-1171? Counts of tracks, whale-minutes, pair-minutes and
their statistical information. The clicks and their directions come from the tables of T-1152's detector, one per file
(NAME.npz with rows of time, level, middle over high band, low over middle band, unit vector). Whales are followed by
direction in space and then measured by the unchanged beat_pace.py of T-1171.

Without --real no score of two whales at the same time leaves this script: for them only the information is kept, which
depends on their click phases and on how steady each is alone, not on whether one pushes the other.
"""

import argparse
import csv
import hashlib
import multiprocessing
import pickle
import sys
from bisect import bisect_right
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import beat_pace as bp
from adeon_clicks import BUCKET, FS, angle, clicks, encounters, get, mixed, unshare

GATE, KEEP = 6.5, 0.85  # degrees to a track's running direction, and the weight of its past (both as in T-1060)
bp.APART = 15.0  # degrees between two whales, more than twice the gate
SPERM = 6.0  # dB, least median of 1-4.5 over 6.5-7.8 kHz for a track, the sperm whale rule of T-1060
ECHO, REACH, SHARE = 0.005, 3.0, 0.2  # s, s, share of clicks: a track that repeats another at one lag is its echo,
SLOPES = np.arange(-6.0, 6.01, 0.1) / 1000  # also if the lag drifts by up to 6 ms/s, as it can when a whale dives
FAR = 181.0  # degrees, no greatest angle
HIDE = 0.008  # s: of two clicks this close the detector keeps the louder one, so turned pairs lose the other too
TURNS = 30  # per file, for the comparison and for planted pushes alike


def gap(A, B, first, bins, move):
    """bp.gap for directions in space: mean angle over some bins of B, or zero if A, once moved, is not there."""
    d = [angle(A.way[b - move], B.way[b]) for b in range(first, first + bins) if b in B.way and b - move in A.way]
    return float(np.mean(d)) if d else 0.0


bp.gap = gap


def start(row, later=0):
    """Start of a file, to the nearest 20 minutes counted in seconds, because starts wander by a second or two."""
    at = datetime.strptime(row["path"].split(".")[-2], "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    return round((at.timestamp() + later) / 1200)


def date(row):
    d = row["path"].split(".")[-2]
    return f"{d[:4]}-{d[4:6]}-{d[6:8]}"


def parted(rows):
    """The split of every row. Dates are joined into encounters first. A held-out encounter with a development date is
    "shared", and one with a date in a week next to a development week of these recorders is "near". Neither is scored."""
    week = lambda d, k=0: (datetime.fromisoformat(d) + timedelta(7 * k)).isocalendar()[:2]  # noqa: E731
    dev, new = {week(date(r)) for r in rows if r["split"] == "dev"}, {}
    for site in {r["site"] for r in rows}:
        split = {}
        for r in sorted((r for r in rows if r["site"] == site), key=lambda r: r["split"] != "buffer"):
            split[date(r)] = r["split"]  # a file after midnight may carry the split of the hour before it
        split, met = unshare(split), encounters(split)
        near = {met[d] for d in split if any(week(d, k) in dev for k in (-1, 0, 1))}
        new |= {(site, d): "near" if part == "held" and met[d] in near else part for d, part in split.items()}
    return [new[r["site"], date(r)] if r["split"] == "held" else r["split"] for r in rows]


def follow(time, u):
    """Chain clicks by direction alone."""
    alive, done = [], []
    for i, t in enumerate(time):
        done += [k for k in alive if t - k[0] > bp.FORGET]
        alive = [k for k in alive if t - k[0] <= bp.FORGET]
        off = angle(np.array([k[1] for k in alive]), u[i]) if alive else np.array([np.inf])
        j = int(np.argmin(off))
        if off[j] < GATE:
            k = alive[j]
            v = KEEP * k[1] + (1 - KEEP) * u[i]
            k[0], k[1] = t, v / np.linalg.norm(v)
            k[2].append(i)
        else:
            alive.append([t, u[i], [i]])
    return [np.array(k[2]) for k in done + alive if len(k[2]) >= bp.LEAST]


def train(name, c, start=0.0):
    """A bp.Train whose direction is a unit vector per bin."""
    x = bp.Train(name, c[:, 0] + start, np.zeros(len(c)))
    bins = ((c[:, 0] + start) // bp.BIN).astype(int)
    x.way = {int(b): (m := np.median(c[bins == b, 4:], 0)) / np.linalg.norm(m) for b in np.unique(bins)}
    x.loud = c[np.append(True, np.diff(c[:, 0]) > bp.REPEAT), 1]
    x.up, x.level, x.ratio = float(np.median(c[:, 6])), float(np.median(c[:, 1])), float(np.median(c[:, 2]))
    return x


def share(a, b):
    """Largest share of the clicks of the sparser train that have a click of the other at one, steadily drifting lag."""
    if min(len(a), len(b)) < 5:
        return 0.0
    lag, at = (b[:, None] - a[None]).ravel(), np.repeat(b - b.mean(), len(a))
    near = np.abs(lag) <= REACH
    lag = np.sort(lag[near][None] - SLOPES[:, None] * at[near][None], axis=1)
    most = max((np.searchsorted(x, x + ECHO, "right") - np.arange(len(x))).max(initial=0) for x in lag)
    return float(most / min(len(a), len(b)))


def echoes(A, B, w):
    """Does one of two tracks repeat the other in this window?"""
    lo, hi = w * bp.WINDOW * bp.BIN, (w + 1) * bp.WINDOW * bp.BIN
    return share(A.t[(A.t >= lo) & (A.t < hi)], B.t[(B.t >= lo) & (B.t < hi)]) >= SHARE


def without_echoes(x):
    """Drop every track that repeats a longer one in at least half of the windows they share."""
    kept = []
    for B in sorted(x, key=lambda q: -len(q.t)):
        for A in kept:
            both = sorted({w[0] for w in A.windows} & {w[0] for w in B.windows})
            if both and np.mean([echoes(A, B, w) for w in both]) >= 0.5:
                break
        else:
            kept.append(B)
    return kept


def tracks(z, start=0.0):
    """z is a table of clicks, or a file of them. The second detector's files bring their own tracks in "who"."""
    c = z if isinstance(z, np.ndarray) else z["c"]
    if c is not z and "who" in z:
        some = [np.flatnonzero(z["who"] == k) for k in range(int(z["who"].max(initial=-1)) + 1)]
    else:
        some = follow(c[:, 0], c[:, 4:])
    out = [train(n, c[i], start) for n, i in enumerate(some) if len(i) >= bp.LEAST]
    return without_echoes([x for x in out if x.ratio >= SPERM and x.windows])


def supply(job):
    """One file: whale-minutes, and for each usable ordered pair-minute its information and whether it is an echo."""
    path, row = job
    z = np.load(path)
    x = tracks(z)
    mem = np.zeros(bp.LAGS + 1)  # only the expectation needs it, and that is not kept
    named = {t.name: t for t in x}
    rows = []
    for A, B in bp.pairs(x, 0):
        for r in bp.beat_terms(A, B, mem, 0):
            rows.append((r[2], r[3], r[4], echoes(A, B, r[6]), bp.copy(A, B), A.name, B.name, r[6]))
    solo = [(w[0], t.name, w[3], t.up, t.level, len(w[1])) for t in named.values() for w in t.windows]
    return {**row, "seconds": float(z["seconds"]), "clicks": len(z["c"]), "tracks": len(x), "solo": solo, "pairs": rows}


def scan(job):
    """Stream one file, check its MD5 and keep only its clicks."""
    import base64
    import io
    import urllib.parse

    import soundfile as sf

    folder, row, second = job
    out = folder / f"{Path(row['path']).stem}.npz"
    if out.exists():
        return ""
    try:
        raw = get(BUCKET + urllib.parse.quote(row["path"]))
        if base64.b64encode(hashlib.md5(raw).digest()).decode() != row["md5"]:
            return f"MD5 mismatch {row['path']}"
        x, fs = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
        if fs != FS or x.shape[1] != 4:
            return f"format {row['path']}"
        if second:
            import adeon_coupling_second as other

            c, y = other.detect(x)
            c = other.merge(c)
            who = np.full(len(c), -1)
            for k, i in enumerate(other.track(c)):
                who[i] = k
            np.savez_compressed(out, c=c, who=who, seconds=len(x) / fs, md5=row["md5"])
        else:
            np.savez_compressed(out, c=clicks(x).astype("f8"), seconds=len(x) / fs, md5=row["md5"])
    except Exception as e:
        return f"{e!r} {row['path']}"
    return ""


# ---------------------------------------------------------------- pairs that are minutes apart, with and without a push


def turned(A, by, bins):
    """A's clicks moved by some bins inside the file, those past its end put at its start."""
    long = bins * bp.BIN
    inside = A.t < long
    t = (A.t[inside] + by * bp.BIN) % long
    order = np.argsort(t)
    t = t[order]
    if len(t) < bp.LEAST:
        return None
    new = bp.Train(A.name, t, np.zeros(len(t)))
    new.loud = A.loud[inside][order][np.append(True, np.diff(t) > bp.REPEAT)]
    new.seam = by * bp.BIN
    seam = np.searchsorted(new.t, new.seam) - 1  # the interval across the seam never happened
    if 0 <= seam < len(new.ok):
        new.ok[seam] = False
    new.way = {(b + by) % bins: v for b, v in A.way.items() if b < bins}
    return new


def hidden(A, B):
    """A turned and B as the detector would have heard them together: of two clicks within 8 ms only the louder one is left.
    Real pairs have already lost the other. None if too few clicks stay."""
    j = np.clip(np.searchsorted(A.t, B.t), 1, len(A.t) - 1)
    j -= B.t - A.t[j - 1] < A.t[j] - B.t
    near = np.abs(B.t - A.t[j]) <= HIDE
    weak = B.loud < A.loud[j]
    a, b = np.ones(len(A.t), bool), ~(near & weak)
    a[j[near & ~weak]] = False
    if min(a.sum(), b.sum()) < bp.LEAST:
        return None
    out = []
    for x, k in ((A, a), (B, b)):
        if not k.all():
            y = bp.Train.__new__(bp.Train)
            y.name, y.way, y.loud = x.name, x.way, x.loud[k]
            y.set(x.t[k])
            if x is A and 0 <= (seam := np.searchsorted(y.t, A.seam) - 1) < len(y.ok):
                y.ok[seam] = False
            x = y
        out.append(x)
    return out


def moves(seconds, short=3):
    """Turns of at least two minutes either way, or 30 s in a file under six minutes, where two minutes leave only six."""
    bins = int(seconds // bp.BIN)
    least = bp.MOVES[0] if bins >= 36 else short
    return bins, range(least, bins - least + 1)


def fill(able, rng):
    """TURNS turns for one file. A 5-minute file has only 24, so it repeats some: no place stays empty."""
    return np.resize(rng.permutation(able), TURNS) if len(able) else np.empty(0, int)


def detour(x, km, rng):
    """Extra travel time of A's click by way of B, in s at time t, for every A and B: measured directions, but distances to
    the recorder drawn between two limits in km, and straight swimming at 1.5 m/s in drawn directions."""
    at = {}
    for A in x:
        u, v = np.median(list(A.way.values()), 0), rng.normal(size=3)
        at[A.name] = 1000 * rng.uniform(*km) * u / np.linalg.norm(u), 1.5 * v / np.linalg.norm(v)

    def late(A, B, t):
        a, b = (p + v * (np.asarray(t)[:, None] - np.mean(t)) for p, v in (at[A.name], at[B.name]))
        return (np.linalg.norm(a - b, axis=1) + np.linalg.norm(b, axis=1) - np.linalg.norm(a, axis=1)) / 1494

    return late


def push(B, heard, size, rng, late=None):
    """A copy of B whose every interval grows by up to size ms with A's phase at the click that starts it, summed over all A
    heard, while an unknown travel time drifts by up to a fifth of a cycle per minute. Click by click, because the three
    rounds of bp.couple do not settle when two whales keep nearly the same pace. With late, B answers what it hears itself:
    the click of A that reaches the recorder a detour earlier. Its distances then replace the drawn travel time."""
    way = [(rng.uniform(0, 2 * np.pi), 2 * np.pi * rng.uniform(-0.2, 0.2) / 60) for _ in heard]
    if late:
        way = [(0.0, 0.0)] * len(heard)
    wait = [late(A, B, B.t).tolist() if late else [0.0] * len(B.t) for A in heard]
    others = [(A.t.tolist(), A.x.tolist(), A.ok.tolist(), a, b, d) for A, (a, b), d in zip(heard, way, wait, strict=True)]
    t = [float(B.t[0])]
    for k, x in enumerate(B.x.tolist()):
        by = 0.0
        for times, step, ok, a, b, d in others:
            s = t[-1] - d[k]
            j = bisect_right(times, s) - 1
            if 0 <= j < len(step) and ok[j]:
                by += np.cos(2 * np.pi * (s - times[j]) / step[j] + a + b * t[-1])
        t.append(t[-1] + x + by * size / 1000)
    new = bp.Train.__new__(bp.Train)
    new.name, new.way, new.loud = B.name, B.way, getattr(B, "loud", None)
    new.set(np.array(t))
    return new


def pace(x, w):
    """Median regular interval of a whale that starts in window w, NaN if there is none."""
    i = (x.t[:-1] // (bp.WINDOW * bp.BIN) == w) & x.ok
    return np.median(x.x[i]) if i.any() else np.nan


def apart(job):
    """Rows of (file, turn, size, day, excess, information, spread, window, B, difference of pace |log(T_A/T_B)|) with every
    A turned by 2 minutes or more. Only with real, turn -1 holds the pairs at the same moment."""
    n, path, day, mem, sizes, real, seed, km = job
    z, out = np.load(path), []
    x = tracks(z)
    bins, able = moves(float(z["seconds"]))
    rng = np.random.default_rng([bp.SEED, n, seed] if seed else [bp.SEED, n])
    turns = [(k, int(by)) for k, by in enumerate(fill(able, rng))]
    for k, by in [(-1, 0)] * real + turns:
        others = [a for t in x if (a := turned(t, by, bins)) is not None] if by else x
        for size in sizes:  # each push has its own seed, so that the list of sizes changes nothing
            for B in x:
                heard = [A for A in others if A.name != B.name and A.t[0] < B.t[-1] and A.t[-1] > B.t[0]]
                if not heard:
                    continue
                own = [bp.SEED, n, seed, k + 1, round(1000 * size), B.name]
                late = detour(x, km, np.random.default_rng([*own[:-1], 999])) if size and km else None
                C = push(B, heard, size, np.random.default_rng(own), late) if size else B
                for A, D in ((A, C) if k < 0 else hidden(A, C) or (None, None) for A in heard):
                    if A is None:
                        continue
                    units = {w[0]: w[3] for w in D.windows}
                    for r in bp.beat_terms(A, D, mem, 0):
                        if r[4] < FAR and not echoes(A, D, r[6]):
                            off = abs(np.log(pace(A, r[6]) / pace(D, r[6])))
                            out.append((n, k, size, day, r[0] - r[1], r[2], units[r[6]], r[6], B.name, off))
    return out


def alone(job):
    """Sums behind bp.memory for one file."""
    path, day = job
    total = np.zeros((2, bp.LAGS + 1))
    for t in tracks(np.load(path)):
        for _, k, e, _ in t.windows:
            full = np.full(k[-1] - k[0] + 1, np.nan)
            full[k - k[0]] = e
            for g in range(bp.LAGS + 1):
                two = full[: len(full) - g] * full[g:]
                total[:, g] += np.nansum(two), (~np.isnan(two)).sum()
    return day, total


def moved(jobs, args):
    """The recorder and day is the encounter, so its whales share one memory of their own changes."""
    days = sorted({(r["site"], r["dep"], date(r)) for _, r in jobs})
    number = {d: i for i, d in enumerate(days)}
    todo = [(p, number[r["site"], r["dep"], date(r)]) for p, r in jobs]
    total = defaultdict(lambda: np.zeros((2, bp.LAGS + 1)))
    with multiprocessing.get_context("fork").Pool(args.procs) as pool:
        for day, x in pool.imap_unordered(alone, todo, chunksize=4):
            total[day] += x
        todo = [
            (n, p, d, total[d][0] / np.maximum(total[d][1], 1), args.sizes, args.real, args.seed, args.km)
            for n, (p, d) in enumerate(todo)
        ]
        rows = [r for part in pool.imap_unordered(apart, todo, chunksize=2) for r in part]
    read = {(r["site"], r["dep"], date(r)) for _, r in jobs if r["read_by_1255"] == "1"}
    many = [min(TURNS, len(moves(float(np.load(p)["seconds"]))[1])) for p, _ in jobs]
    named = {k: np.array([" ".join(d) for d in v]) for k, v in (("days", days), ("read", sorted(read)))}
    np.savez_compressed(args.out, rows=np.array(rows), real=args.real, turns=TURNS, split=" ".join(args.split), files=len(jobs), many=many, **named)
    print(f"{len(rows)} rows of {len(days)} recorder-days")


def report(done):
    total = defaultdict(lambda: np.zeros(9))
    for r in done:
        good = [p for p in r["pairs"] if not p[3] and not p[4]]
        crowd = np.unique([s[0] for s in r["solo"]], return_counts=True)[1]
        v = [1, r["seconds"] / 60, crowd.sum(), (crowd > 1).sum(), len(r["pairs"]), len(good)]
        v += [sum(p[0] for p in r["pairs"]), sum(p[0] for p in good), 0]
        for k in ((r["site"], r["dep"]), (r["site"], r["dep"], r["hour"][:7]), ("all",)):
            total[k] += v
    print("where: files, minutes; whale-minutes, minutes with 2+; pair-minutes, without echoes; information, without echoes")
    for k, v in sorted(total.items(), key=str):
        print(f"  {' '.join(k)}: {v[0]:.0f}, {v[1]:.0f}; {v[2]:.0f}, {v[3]:.0f}; {v[4]:.0f}, {v[5]:.0f}; {v[6]:.3f}, {v[7]:.3f}")


def fit(jobs, rows, split):
    """Stop unless every listed file is there and every held-out table comes from the audio with the listed MD5."""
    lost = len(rows) - len(jobs)
    held = split != ["dev"]
    wrong = [p.name for p, r in jobs if held and ("md5" not in (z := np.load(p)).files or str(z["md5"]) != r["md5"])]
    if lost or wrong or not rows:
        raise SystemExit(f"STOP: {lost} of {len(rows)} files missing, {len(wrong)} without the listed MD5. Scan again.")


def digest(jobs):
    """SHA-256 of the click tables in order of file name, each as its rows of eight-byte floats."""
    h, n = hashlib.sha256(), 0
    for p in sorted(p for p, _ in jobs):
        c = np.load(p)["c"]
        h.update(c.tobytes())
        n += len(c)
    print(f"{len(jobs)} files, {n} clicks, SHA-256 {h.hexdigest()}")


def split_test():
    """The published split: no encounter and no neighbouring week is shared by development and held-out files."""
    with Path(__file__).with_name("adeon-coupling-files.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    assert parted(rows) == [r["split"] for r in rows]
    for site in {r["site"] for r in rows}:
        assert not mixed({date(r): r["split"] for r in rows if r["site"] == site and r["split"] in ("dev", "held")})
    old = [{**r, "split": "held" if r["split"] in ("shared", "near") else r["split"]} for r in rows]
    assert parted(old) == parted(rows) != [r["split"] for r in old]  # and the check fails on the first split


def self_test():
    split_test()
    for able, n in ((moves(299.0)[1], 24), (moves(539.0)[1], 30)):  # every file has a turn in every place
        by = fill(able, np.random.default_rng(1))
        assert len(by) == TURNS and len(set(by)) == n and by.min() >= (3 if n == 24 else 12)
    rng = np.random.default_rng(0)
    a = np.cumsum(0.8 * np.exp(0.03 * rng.normal(size=300)))
    b = np.cumsum(0.9 * np.exp(0.03 * rng.normal(size=280)))
    e = a[rng.random(300) < 0.9] + 0.4

    def rows(t, u):
        u = np.array(u) + 0.01 * rng.normal(size=(len(t), 3))
        return np.column_stack([t, np.full((len(t), 3), 10.0), u / np.linalg.norm(u, axis=1)[:, None]])

    c = np.concatenate([rows(a, (1, 0, 0)), rows(b, (0, 1, 0)), rows(e, (0.7, 0, 0.7))])
    got = tracks(c[np.argsort(c[:, 0])])
    assert sorted(len(x.t) for x in got) == [280, 300]  # the echo is gone
    one, two = (next(x for x in got if abs(x.t[0] - s[0]) < 1e-9) for s in (a, b))
    assert not echoes(one, two, 1) and abs(gap(one, two, 1, 6, 0) - 90) < 2
    far = turned(one, 13, 25)
    assert len(far.t) == (one.t < 250).sum() and not far.ok[np.searchsorted(far.t, 130) - 1] and 11 in far.way
    loud = turned(one, 13, 25)  # a click 5 ms from a louder one is lost, one 10 ms away stays
    soft = bp.Train(7, np.sort(np.concatenate([loud.t[20:40] + 0.005, loud.t[60:80] + 0.01])), np.zeros(40))
    soft.loud, loud.loud = np.full(40, 5.0), np.full(len(loud.t), 9.0)
    a_, b_ = hidden(loud, soft)
    assert len(b_.t) == 20 and len(a_.t) == len(loud.t) and not a_.ok[np.searchsorted(a_.t, 130) - 1]
    soft.loud += 9
    a_, b_ = hidden(loud, soft)
    assert len(b_.t) == 40 and len(a_.t) == len(loud.t) - 20 and not a_.ok[np.searchsorted(a_.t, 130) - 1]
    a_row = {"path": "a.20200101T000000Z.flac", "md5": "x"}
    for jobs, listed, split in (([], [a_row], ["dev"]), ([], [], ["dev"]), ([], [a_row], ["held"])):
        try:
            fit(jobs, listed, split)
        except SystemExit:
            continue
        raise AssertionError("an incomplete folder must stop")
    at, t = one.t[one.t < 60], one.t[one.t < 60] * 1.005 + 0.7  # an echo whose lag drifts by 5 ms/s
    assert share(at, t) == 1
    near = bp.Train(9, one.t * 1.01, np.zeros(len(one.t)))  # nearly the same pace, where three rounds do not settle
    grew = 1000 * (np.diff(push(near, [one], 2.2, np.random.default_rng(3)).t) - np.diff(near.t))
    assert 2.0 < np.abs(grew).max() <= 2.2 + 1e-6 and abs(np.sqrt(2) * grew.std() - 2.2) < 0.5
    late = detour([one, two], (1, 1), np.random.default_rng(1))  # at 1 km and 90 degrees the way by B is sqrt(2) km longer
    assert abs(np.mean(late(one, two, two.t)) - 1000 * np.sqrt(2) / 1494) < 0.1 and (late(one, two, two.t) >= 0).all()
    shift = lambda A, B, t: np.full(len(t), 0.4)  # noqa: E731
    same = push(two, [bp.Train(one.name, one.t + 0.4, np.zeros(len(one.t)))], 2.2, rng, lambda A, B, t: np.zeros(len(t)))
    assert np.allclose(push(two, [one], 2.2, rng, shift).t, same.t, atol=1e-6)
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--supply", nargs=2, type=Path, metavar=("CLICKS_DIR", "FILES"))
    ap.add_argument("--moved", nargs=2, type=Path, metavar=("CLICKS_DIR", "FILES"))
    ap.add_argument("--scan", nargs=2, type=Path, metavar=("CLICKS_DIR", "FILES"))
    ap.add_argument("--digest", nargs=2, type=Path, metavar=("CLICKS_DIR", "FILES"))
    ap.add_argument("--detector", choices=("first", "second"), default="first", help="with --scan")
    ap.add_argument("--echo", type=float, default=SHARE, help="share of clicks that makes a track an echo")
    ap.add_argument("--apart", type=float, nargs="+", default=[bp.APART], help="least, and greatest, angle between two whales in degrees")
    ap.add_argument("--sizes", type=float, nargs="+", default=[0.0])
    ap.add_argument("--seed", type=int, default=0, help="another draw of turns and of planted travel times")
    ap.add_argument("--km", type=float, nargs=2, help="planted pushes travel: limits of the drawn distances to the recorder")
    ap.add_argument("--real", action="store_true", help="with --moved, also pairs at the same moment")
    ap.add_argument("--open-held-out", action="store_true", help="the one look at held-out pairs")
    ap.add_argument("--second", action="store_true", help="take the second recorder of dates that two recorders heard")
    ap.add_argument("--split", nargs="+", default=["dev"])
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    bp.APART, globals()["SHARE"], globals()["FAR"] = a.apart[0], a.echo, [*a.apart, 181.0][1]
    if a.real and a.split != ["dev"] and not a.open_held_out:
        raise SystemExit("STOP: this compares held-out whales at the same moment. It is done once, with --open-held-out.")
    folder, files = a.supply or a.moved or a.scan or a.digest
    with files.open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["split"] in a.split and (r["view"] == "second") == a.second]
    if a.scan:
        folder.mkdir(parents=True, exist_ok=True)
        with multiprocessing.get_context("fork").Pool(a.procs) as pool:
            bad = [b for b in pool.imap_unordered(scan, [(folder, r, a.detector == "second") for r in rows]) if b]
        print(f"{len(rows)} files, {len(bad)} failed", *bad, sep="\n")
        raise SystemExit(bool(bad) or not rows)
    jobs = [(p, r) for r in rows if (p := folder / f"{Path(r['path']).stem}.npz").exists()]
    print(f"{len(jobs)} of {len(rows)} files of the split {' '.join(a.split)}")
    fit(jobs, rows, a.split)
    if a.digest:
        return digest(jobs)
    if a.moved:
        return moved(jobs, a)
    with multiprocessing.get_context("fork").Pool(a.procs) as pool:
        done = pool.map(supply, jobs, chunksize=4)
    if a.out:
        a.out.write_bytes(pickle.dumps(done))
    report(done)


if __name__ == "__main__":
    main()
