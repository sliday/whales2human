"""Independent audit from the source tables and PRH files. Run with the data directory."""
import csv
import hashlib
from collections import defaultdict
from math import floor, hypot, pi
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat


def read(folder, name, digest):
    path = folder / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    with path.open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def sources(folder):
    raw = read(folder, "retagged.csv", "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    ctx = read(folder, "retag_context.csv", "dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda")
    events = defaultdict(list)
    for i, (r, c) in enumerate(zip(raw, ctx, strict=True), 2):
        tag = r["Tag"]
        assert tag == c["tag"] and i == int(c["row"])
        if tag in {"sw106b", "sw114b", "sw119b", "sw133b"} or float(r["Focal"]) != 1:
            continue
        if (c["motion"], c["view_risk"], c["dual_credit"]) != ("ok", "0", "0"):
            continue
        gaps = [float(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
        if len(gaps) >= 2 and min(gaps) > 0 and abs(sum(gaps) - float(r["Duration"])) <= .005:
            events[tag].append((float(r["TsTo"]), i, r["IDN"], gaps))
    for tag in sorted(events):
        name, = folder.glob(f"sw??_{tag[2:]}prh*.mat")
        m = loadmat(name, squeeze_me=True, variable_names=["head", "pitch", "p", "fs"])
        yield tag, m, sorted(events[tag])


def window(m, t, lo, hi):
    a, b = [floor((t + s) * m["fs"]) for s in (lo, hi)]
    if not 0 <= a < b <= len(m["head"]):
        return False
    h, p, z = (m[k][a:b] for k in ("head", "pitch", "p"))
    return (np.isfinite([h, p, z]).all() and np.median(z) >= 1 and np.median(abs(p)) < pi / 4
            and hypot(np.sin(h).mean(), np.cos(h).mean()) >= .8)


def changes(m, t, offset):
    """One row per bin, columns horizontal angle in degrees and vertical distance."""
    def sample(start):
        i, j = (floor((t + u) * m["fs"]) for u in (start, start + 1))
        h = m["head"][i:j]
        return np.angle(np.exp(1j * h).mean(), deg=True), np.median(m["p"][i:j])

    out = []
    for k in range(4):
        left = offset + k * 6.25
        a, b = sample(left)
        c, d = sample(left + 5.25)
        out.append([abs((c - a + 180) % 360 - 180), abs(d - b)])
    return np.array(out).T


def normalize(x):
    y = x - x.mean(axis=-1, keepdims=True)
    lengths = np.linalg.norm(y, axis=-1, keepdims=True)
    return y / np.where(lengths > 0, lengths, 1)


def audit(folder):
    rng = np.random.default_rng(2001)
    dates = defaultdict(list)
    n_base = n_ok = n_spaced = used = 0
    release = dict(sw061b=26830, sw078a=35600, sw085a=34260,
                   sw090b=32485, sw106a=30655, sw119a=33470)
    for tag, m, rows in sources(folder):
        onset = [r for r in rows if window(m, r[0], -1, 1)]
        if len(onset) < 5:
            continue
        n_base += len(onset)
        gaps, movement = [], []
        previous = -np.inf
        for t, _, _, g in onset:
            if len(g) != 4 or t + 25 >= release.get(tag, np.inf):
                continue
            if not (window(m, t, -25, -20) and window(m, t, 20, 25)):
                continue
            both = np.stack([changes(m, t, s) for s in (-25, 0)])
            if not np.isfinite(both).all():
                continue
            n_ok += 1
            if t - previous >= 50:
                gaps.append(g)
                movement.append(both)
                previous = t
        n = len(gaps)
        n_spaced += n
        if n < 2:
            continue
        used += n
        x, y = normalize(np.array(gaps)), normalize(np.array(movement))
        # Sum of standardised products over the four positions is Pearson r.
        def score(z):
            return (z[:, None, None, :] * y).sum(axis=-1).mean(axis=(0, 2))

        table = np.stack([score(np.roll(x, shift, axis=0)) for shift in range(n)])
        shifts = rng.integers(0, n, size=4999)
        dates[tag[:-1]].append(np.vstack([table[0], score(x[:, ::-1]), table[shifts]]))
        print(tag, n)
    print("base, eligible, spaced, used:", n_base, n_ok, n_spaced, used)
    print("tags, dates:", sum(map(len, dates.values())), len(dates))
    by_day = [np.mean(v, axis=0) for v in dates.values()]
    for day, obs in zip(dates, by_day):
        print(day, obs[0])
    score_table = np.mean(by_day, axis=0)
    observed, reverse, null = score_table[0], score_table[1], score_table[2:]
    exceed = (null.max(axis=1, keepdims=True) >= observed - 1e-12).sum(axis=0)
    print("past, future:", observed, "reversed:", reverse, "null mean:", null.mean(axis=0))
    print("excess:", observed - null.mean(axis=0), "max-tail counts:", exceed,
          "adjusted p:", (exceed + 1) / (len(null) + 1))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
