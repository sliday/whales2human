"""Are the first and last calls of a day special? See plan.md.

Usage: python3 -I experiments/greeting/score.py S02.csv S782M.csv --planted | --real [--typed | --counts | --two] [--ranks]
--typed leaves out calls without a catalogue type. Otherwise they count as one more type.
--counts gives them their number of clicks as type, --ranks takes ranks of typicality inside a day. See plan-2.md.
--two gives them one of two types, 2 clicks or more than 10. Added after the second score, asked for in review.
Needs NumPy and pandas.
"""
import collections
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd

SHA = ["96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
       "67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71"]
NAMES = ["G1 first typicality", "G2 last typicality", "G3 first repeats", "G4 last repeats"]


def number(v):
    """Order inside a day: 0012 and TON0012 are both 12. A day never mixes prefixes."""
    return v.astype(str).str.extract(r"(\d+)$")[0].astype(float)


def read(paths, typed=False):
    """Days as (sea, clan of each call, type of each call), in order, with sorted days left out."""
    for path, digest in zip(paths, SHA):
        if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != digest:
            sys.exit(f"unexpected version of {path}")
    a, b = (pd.read_csv(p, low_memory=False) for p in paths)
    a = a[a.date.str.len() == 10]
    b = b[b.codacontam == "clean"]
    d = pd.concat([pd.DataFrame(dict(sea="Pacific", day=a["loc"] + a.date, clan=a.clan_name, kind=a.coda_type, n=a.nclicks, at=number(a.coda_number))),
                   pd.DataFrame(dict(sea="Mediterranean", day=b["loc"] + b.date, clan=b.dialectname, kind=b.codatype, n=b.nclicks, at=b.codanum))]).dropna(subset=["at"])
    if "--counts" in sys.argv:
        empty = d.kind.isna()
        d["kind"] = d.kind.astype(object)
        d.loc[empty, "kind"] = d.n[empty].astype(int).astype(str) + " clicks"
    if "--two" in sys.argv:
        empty = d.kind.isna()
        d["kind"] = d.kind.astype(object)
        d.loc[empty, "kind"] = np.where(d.n[empty] <= 2, "2 clicks", "more than 10 clicks")
    if typed:
        d = d.dropna(subset=["kind"])
    d["clan"], d["kind"] = d.clan.fillna("none").astype(str), d.kind.astype(object).where(d.kind.notna(), "none").astype(str)
    rng, out, left = np.random.default_rng(0), [], 0
    for (sea, _), g in d.sort_values("at", kind="stable").groupby(["sea", "day"]):
        n = g.n.values
        if len(n) < 20:
            continue
        shuffled = np.mean([np.mean(np.diff(rng.permutation(n)) < 0) for _ in range(100)])
        if np.mean(np.diff(n) < 0) < .5 * shuffled:
            left += 1
            continue
        out.append((sea, g.clan.values, g.kind.values))
    print("days left out for order", left)
    return out


class Typical:
    def __init__(self, days):
        self.all = collections.defaultdict(collections.Counter)
        for sea, clan, kind in days:
            for c, k in zip(clan, kind):
                self.all[sea, c][k] += 1
        self.size = {c: sum(v.values()) for c, v in self.all.items()}

    def score(self, sea, clan, kind, before=None):
        """ln share of each call's type in its clan on other days. `before` holds the types before planting."""
        own = collections.Counter(zip(clan, kind if before is None else before))
        many = collections.Counter(clan)
        v = np.array([np.log((self.all[sea, c][k] - own[c, k] + .5) / (self.size[sea, c] - many[c] + 1)) for c, k in zip(clan, kind)])
        return pd.Series(v).rank().values / len(v) if "--ranks" in sys.argv else v


def four(v, kind):
    same = (kind[1:] == kind[:-1]).astype(float)
    middle, inner = v[6:-6].mean(), same[6:-6].mean()
    return np.array([v[:3].mean() - middle, v[-3:].mean() - middle, same[:5].mean() - inner, same[-5:].mean() - inner])


def turned(rng, v, kind):
    k = rng.integers(len(v))
    return np.roll(v, k), np.roll(kind, k)


def spread(days, t, rng, k=5000):
    """Mean over days of the four figures at random turns."""
    total = np.zeros((k, 4))
    for sea, clan, kind in days:
        v = t.score(sea, clan, kind)
        table = np.array([four(np.roll(v, j), np.roll(kind, j)) for j in range(len(v))])
        total += table[rng.integers(len(v), size=k)]
    return total / len(days)


def main():
    rng = np.random.default_rng(1)
    days = read(sys.argv[1:3], "--typed" in sys.argv)
    t = Typical(days)
    for sea in ("Pacific", "Mediterranean"):
        use = [d for d in days if d[0] == sea]
        null = spread(use, t, rng)
        centre = null.mean(0)
        if "--planted" in sys.argv:
            for mode in ("random type", "commonest type"):
                line = []
                for share in (0, .1, .25, .5):
                    hits = 0
                    for _ in range(100):
                        total = 0
                        for s, clan, kind in use:
                            j = rng.integers(len(kind))
                            c, q = np.roll(clan, j), np.roll(kind, j).copy()
                            for i in range(3):
                                if rng.random() < share:
                                    kinds, count = zip(*t.all[s, c[i]].items())
                                    q[i] = rng.choice(kinds, p=np.array(count) / sum(count)) if mode == "random type" else t.all[s, c[i]].most_common(1)[0][0]
                            total += four(t.score(s, c, q, np.roll(kind, j)), q)[0]
                        hits += abs(total / len(use) - centre[0]) > np.quantile(np.abs(null[:, 0] - centre[0]), .9875)
                    line.append(f"{100 * share:.0f}% found {hits / 100:.2f}")
                print(f"{sea}, days {len(use)}, first three calls replaced by the {mode}:", ", ".join(line), flush=True)
            continue
        real = np.mean([four(t.score(*d), d[2]) for d in use], 0)
        for i, name in enumerate(NAMES):
            d, e = real[i] - centre[i], null[:, i] - centre[i]
            lo, hi = np.quantile(e, [.025, .975])
            print(f"{sea:14} {name:20} days {len(use):3}  {d:+.3f} ({d - hi:+.3f} to {d - lo:+.3f})  p {(1 + np.sum(np.abs(e) >= abs(d))) / 5001:.4f}  one-sided {(1 + np.sum(np.sign(d) * e >= abs(d))) / 5001:.4f}")


if __name__ == "__main__":
    main()
