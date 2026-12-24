"""The planned checks of plan.md, none decides. checks.py CODAS.csv STATES.csv"""
import csv
from datetime import date, timedelta

import numpy as np

import day_talk as m

RNG = np.random.default_rng(1)


def show(name, X, y, b):
    r, p, each = m.test(X, y, b, RNG, 1999)
    print(f"   {name:44s} {len(y):2d} days, r {r[0]:+.2f} {r[1]:+.2f} {r[2]:+.2f}, p {p:.3f}")


def day_values():
    """date -> codas x forms, in table order"""
    out = {}
    for r in m.table(1):
        g = np.array([float(r[f"ICI{i}"]) for i in range(1, 26) if r[f"ICI{i}"]])
        out.setdefault(r["date"][4:], []).append((np.log(len(g) + 1), g.std() / g.mean() if len(g) > 1 else np.nan,
                                                  {"a": 0.0, "i": 1.0}.get(r["autovbycoda"], np.nan)))
    return {d: np.array(v) for d, v in out.items()}


def flukes():
    out = {}
    for r in m.table(2):
        out.setdefault(r["Date"][5:7] + r["Date"][8:], []).append(int(r["fluke_ups"]))
    return {d: np.mean(v) for d, v in out.items()}


def main():
    V, S = day_values(), m.states()[0]
    F = {d: np.nanmean(v, 0) for d, v in V.items()}
    adults = lambda r: float(r["Ad"]) if r["Ad"] not in ("NA", "") else 1.0
    variants = {
        "as planned": (F, S),
        "resting counted with socialising": (F, m.states(lambda s: "Soc" in s or "Res" in s)[0]),
        "rows weighted by adults": (F, m.states(weight=adults)[0]),
        "mixed states left out": (F, m.states(weight=lambda r: float(r["Behaviour.state"] in ("Soc", "Res", "For", "For/Brea")))[0]),
        "fluke-ups a row (going down)": (F, flukes()),
        "median of a day's codas (vowel: mean)": ({d: np.r_[np.nanmedian(v[:, :2], 0), np.nanmean(v[:, 2])] for d, v in V.items()}, S),
        "days of 20 codas or more": ({d: f for d, f in F.items() if len(V[d]) >= 20}, S),
    }
    whole = list(m.BLOCKS)
    for ahead, title in ((0, "same day"), (1, "next day, beyond the day itself")):
        print(title + "   (r: clicks, unevenness, share of i)")
        for name, (f, s) in variants.items():
            show(name, *m.rows(f, s, ahead))
        for i, block in enumerate(whole):
            m.BLOCKS = whole[:i] + whole[i + 1:]
            show(f"without {block[0]} to {block[-1]}", *m.rows(F, S, ahead))
        m.BLOCKS = whole
    print("the forecast turned round: the day before, beyond the day itself")
    m.nextday = lambda d: (date(2023, int(d[:2]), int(d[2:])) - timedelta(1)).strftime("%m%d")
    show("", *m.rows(F, S, 1))
    print("how well a day's codas fix its means: odd against even codas, days centred in blocks")
    d = [x for k in whole for x in k]
    b = np.array([i for i, k in enumerate(whole) for _ in k])
    u, v = (m.centre(np.array([np.nanmean(V[x][s::2], 0) for x in d]), b) for s in (0, 1))
    half = (u * v).sum(0) / np.sqrt((u * u).sum(0) * (v * v).sum(0))
    print("   r of halves", " ".join(f"{x:+.2f}" for x in half), "-> of the whole day (Spearman-Brown)", " ".join(f"{2 * x / (1 + x):+.2f}" for x in half))
    X, y, b = m.rows(F, S, 0)
    null = y[m.shuffled(b, RNG, 9999)] @ X / (y @ y)
    s = y @ X / (y @ y)
    q = np.percentile(null, [2.5, 97.5], axis=0)
    print("all-social less no-social day, same day, with the range that fits (95%):")
    for k, f in enumerate(m.FORMS):
        print(f"   {f:26s} {s[k]:+.3f} ({s[k] - q[1, k]:+.3f} to {s[k] - q[0, k]:+.3f})")


if __name__ == "__main__":
    main()
