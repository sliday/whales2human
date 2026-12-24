"""Do two known whales of a family lean to the same calls on the same days? Plan: shared-occasion-plan.md."""
import argparse
import csv
import hashlib
import io
import pathlib
from collections import Counter, defaultdict

import numpy as np

SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"


def read(path):
    raw = pathlib.Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise SystemExit("Expected the pinned DominicaCodas.csv from SOURCES.md S01")
    table = defaultdict(Counter)
    for r in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        who = r["IDN"].strip()
        if who in ("", "0", "9999") or not who.isdigit() or "NOISE" in r["CodaType"]:
            continue
        day, month, year = r["Date"].replace("-", "/").split("/")
        table[r["Unit"], who, (int(year), int(month), int(day))][r["CodaType"]] += 1
    return table


class Days:
    def __init__(self, table, least=3, unit=None, without=None):
        cells = sorted(k for k, v in table.items() if sum(v.values()) >= least and unit in (None, k[0]) and k[1] != without)
        often = Counter(k[:2] for k in cells)
        self.cells = [k for k in cells if often[k[:2]] >= 2]
        types = sorted({t for k in self.cells for t in table[k]})
        self.counts = np.array([[table[k][t] for t in types] for k in self.cells], float)
        self.types = types
        whales = sorted({k[:2] for k in self.cells})
        self.whale = np.array([whales.index(k[:2]) for k in self.cells])
        days = sorted({(k[0], k[2]) for k in self.cells})
        self.day = np.array([days.index((k[0], k[2])) for k in self.cells])
        self.year = np.array([k[2][0] for k in self.cells])
        same = (self.day[:, None] == self.day) & (self.whale[:, None] != self.whale)
        self.i, self.j = np.nonzero(np.triu(same))
        self.whales, self.days = whales, len({self.day[a] for a in self.i})

    def lean(self, counts):
        x = np.sqrt(counts / counts.sum(-1, keepdims=True))
        for a in range(len(self.whales)):
            x[self.whale == a] -= x[self.whale == a].mean(0)
        return x

    def shared(self, x, orders=None):
        """Shared part for the real order of days, or for each given order."""
        gram = x @ x.T
        size = np.sqrt(np.diag(gram))
        i, j = (self.i, self.j) if orders is None else (orders[:, self.i], orders[:, self.j])
        return gram[i, j].sum(-1) / np.maximum((size[i] * size[j]).sum(-1), 1e-12), gram[i, j].sum(-1)

    def orders(self, n, rng, within_year=False):
        out = np.tile(np.arange(len(self.whale)), (n, 1))
        key = self.whale * 10000 + (self.year if within_year else 0)
        for k in np.unique(key):
            at = np.flatnonzero(key == k)
            out[:, at] = rng.permuted(np.tile(at, (n, 1)), axis=1)
        return out

    def p(self, x, n, rng, within_year=False):
        real = self.shared(x)[1]
        return ((self.shared(x, self.orders(n, rng, within_year))[1] >= real - 1e-12).sum() + 1) / (n + 1)


def draw(d, sd, part, rng):
    """Counts from each whale's own mix plus a lean of the day, partly common to the unit."""
    share = d.counts / d.counts.sum(1, keepdims=True)
    own = np.array([share[d.whale == a].mean(0) for a in range(len(d.whales))])[d.whale]
    common = rng.normal(size=(d.day.max() + 1, len(d.types)))[d.day]
    z = sd * (np.sqrt(part) * common + np.sqrt(1 - part) * rng.normal(size=share.shape))
    p = own * np.exp(z)
    p /= p.sum(1, keepdims=True)
    return np.array([rng.multinomial(int(n), q) for n, q in zip(d.counts.sum(1), p)], float)


def one_type(d, share, rng):
    """After review: days dealt within each whale, then a share of the calls of every whale on a day
    becomes one type, drawn for that unit and day from the calls of the unit."""
    counts = d.counts[d.orders(1, rng)[0]].copy()
    unit = np.array([k[0] for k in d.cells])
    for day in np.unique(d.day):
        at = np.flatnonzero(d.day == day)
        pool = d.counts[unit == unit[at[0]]].sum(0)
        t = rng.choice(len(pool), p=pool / pool.sum())
        for a in at:
            gone = rng.binomial(counts[a].astype(int), share)
            counts[a] -= gone
            counts[a, t] += gone.sum()
    return counts


def spread(x):
    return (x ** 2).sum(1).mean()


def main():
    a = argparse.ArgumentParser()
    a.add_argument("table")
    a.add_argument("--part", type=float, help="planted worlds with this common part, instead of the score")
    a.add_argument("--type-share", type=float, help="after review: this share of all calls of a day is one type common to the unit")
    a.add_argument("--habit", action="store_true", help="after the score: spread of the days if each whale only drew from its usual mix")
    a.add_argument("--wider", type=int, default=1, help="with --part, after the score: this many times as many units with the same days")
    a.add_argument("--worlds", type=int, default=400)
    a = a.parse_args()
    table, rng = read(a.table), np.random.default_rng(23122026)
    d = Days(table)
    x = d.lean(d.counts)
    real = d.shared(x)[0]
    if a.type_share is not None:
        got, both = [], 0
        for _ in range(a.worlds):
            y = d.lean(one_type(d, a.type_share, rng))
            got.append(d.shared(y)[0])
            both += d.p(y, 999, rng) <= .05 and d.p(y, 999, rng, True) <= .05
        got = np.array(got)
        print(f"one common type in {a.type_share:.0%} of the calls: shared part median {np.median(got):+.3f}, "
              f"found in both shuffles in {both}, larger than the real one in {(got > real).sum()} of {a.worlds}")
        return
    if a.habit:
        got = [spread(d.lean(draw(d, 0, 0, rng))) for _ in range(1000)]
        print(f"spread of the days {spread(x):.3f}, drawn from the usual mix {np.mean(got):.3f}, at most {max(got):.3f} in 1,000")
        return
    if a.part is not None:
        if a.wider > 1:
            d = Days({(f"{k[0]}{n}", f"{n}{k[1]}", k[2]): v for k, v in table.items() for n in range(a.wider)})
            print(f"{len(d.i)} pairs")
        lo, hi = 0., 8.
        for _ in range(9):
            sd = (lo + hi) / 2
            if np.mean([spread(d.lean(draw(d, sd, a.part, rng))) for _ in range(60)]) < spread(x):
                lo = sd
            else:
                hi = sd
        got, found, both, size = [], 0, 0, []
        for _ in range(a.worlds):
            y = d.lean(draw(d, sd, a.part, rng))
            got.append(d.shared(y)[0])
            size.append(spread(y))
            hit = d.p(y, 999, rng) <= .05
            found += hit
            both += hit and d.p(y, 999, rng, True) <= .05
        got = np.array(got)
        print(f"common part {a.part}: lean {sd:.2f}, spread {np.mean(size):.3f} (real {spread(x):.3f}), shared part median "
              f"{np.median(got):+.3f} (5% {np.quantile(got, .05):+.3f}), p <= .05 in {found}, also within years in {both}, "
              f"larger than the real one in {(got > real).sum()} of {a.worlds}")
        return
    print(f"{int(d.counts.sum())} calls, {len(d.whales)} whales, {len(d.cells)} whale-days, {len(d.i)} pairs on {d.days} days, {len(d.types)} types")

    def show(name, d, x):
        print(f"{name}: {len(d.i)} pairs, {d.days} days, shared part {d.shared(x)[0]:+.3f}, p {d.p(x, 10000, rng):.4f}, within years p {d.p(x, 10000, rng, True):.4f}")
    show("all types", d, x)
    one = d.types.index("1+1+3")
    show("1+1+3 alone", d, x[:, [one]])
    for u in sorted({k[0] for k in d.cells}):
        e = Days(table, unit=u)
        if len(e.i):
            show(f"unit {u}", e, e.lean(e.counts))
    for w in d.whales:
        e = Days(table, without=w[1])
        if len(e.i) < len(d.i):
            show(f"without {w[0]} {w[1]}", e, e.lean(e.counts))
    e = Days(table, least=5)
    show("5 calls or more", e, e.lean(e.counts))


if __name__ == "__main__":
    main()
