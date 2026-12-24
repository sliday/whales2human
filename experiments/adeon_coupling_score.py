"""Usage: python3 -s -E experiments/adeon_coupling_score.py ROWS.npz [PLANTED.npz]                      # the score
       python3 -s -E experiments/adeon_coupling_score.py ROWS.npz PLANTED.npz --power SIMS [--design SUPPLY.csv] [--also MORE.npz ...]
       python3 -s -E experiments/adeon_coupling_score.py --test

The beat of T-1171 on ADEON, from the rows of adeon_coupling.py --moved. Implements adeon-coupling-plan.md. ROWS must hold
the pairs at the same moment (--real) unless --power is given. Without PLANTED only p is printed, never a reading (for the
secondary runs). --design fills the public counts of the held-out dates with development files of about the same yield.
"""

import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from adeon_clicks import encounters

FLOOR, CAP = 8.0, 6.0  # ms, and roots of the information: no pair-minute may count for more
PACE = (0.03, 0.1, 0.3)  # limits of four classes of |log(T_A/T_B)|
ALPHA, SHARED, CLAIM, DRAWS, SEED = 0.05, 0.05, 2.0, 9999, 20261224  # 2.0 ms in click tables stands for 2.2 ms in the sound
SHARP = 1.61  # ms2, the largest SD of the turned data sets that finds CLAIM four times in five (CLAIM ** 2 / 2.49)
COPIES, HALF = 20, 3.0  # copies of the design; ms of a push on only (CLAIM / HALF) ** 2 = 44% of the encounters


def sums(rows, files, turns, floor=FLOOR, cap=CAP):
    """Files by turns by classes of pace by (twice the weighted excess, weighted information). The cap comes first."""
    if np.isnan(rows).any():
        raise SystemExit("a row without a number")
    n, k = np.searchsorted(files, rows[:, 0].astype(int)), np.maximum(rows[:, 1].astype(int), 0)
    c = np.searchsorted(PACE, rows[:, 9], "right")
    w = np.minimum(1, (rows[:, 6] / floor) ** 4)
    more = np.minimum(rows[:, 4], cap * np.sqrt(rows[:, 5]))
    out = np.zeros((len(files), turns, len(PACE) + 1, 2))
    np.add.at(out, (n, k, c, 0), 2 * w * more)
    np.add.at(out, (n, k, c, 1), w * rows[:, 5])
    return out


def ranks(rows, turned_, files, turns):
    """As sums, but each excess, in roots of its information, counts only by its rank among the turned pairs."""
    k = lambda x: x[:, 4] / np.sqrt(np.maximum(x[:, 5], 1e-30))  # noqa: E731
    ref, z, w = np.sort(k(turned_)), k(rows), np.minimum(1, (rows[:, 6] / FLOOR) ** 2) * np.sqrt(rows[:, 5])
    rank = (np.searchsorted(ref, z, "left") + np.searchsorted(ref, z, "right")) / 2 / len(ref) - 0.5
    out = np.zeros((len(files), turns, 1, 2))
    at = np.searchsorted(files, rows[:, 0].astype(int)), np.maximum(rows[:, 1].astype(int), 0), 0
    np.add.at(out, (*at, 0), w * rank)
    np.add.at(out, (*at, 1), w)
    return out


def draw(table, unit, units, count, rng):
    """Data sets by encounters by classes by sums: every file takes one of its turns at random."""
    out = np.zeros((count, units, *table.shape[2:]))
    for f, u in zip(table, unit, strict=True):
        out[:, u] += f[rng.integers(0, len(f), count)]
    return out


def beat(x):
    return x[..., 0] / np.maximum(x[..., 1], 1e-30)


def p_value(seen, base):
    return float((1 + (base >= seen).sum()) / (1 + len(base)))


def same_pace(real, null):
    """Beats of the turned data sets if each class of pace had the information it has in the real pairs."""
    null = null.sum(1)
    return beat((null * (real.sum(0)[:, 1] / np.maximum(null[..., 1].mean(0), 1e-30))[:, None]).sum(1))


def verdict(real, null, planted):
    """real is encounters by classes by sums; null and planted are data sets of these."""
    x, y = real.sum(1), null.sum(2)
    base, all_ = beat(y.sum(1)), y.sum(1)
    v = {"beat": beat(x.sum(0)), "mean": base.mean(), "sd": base.std(), "left": []}
    v["p"], v["pace"] = p_value(v["beat"], base), p_value(v["beat"], same_pace(real, null))
    v["smaller"] = (beat(planted.sum((1, 2))) <= v["beat"]).mean() if planted is not None else np.nan
    for u in np.flatnonzero(x[:, 1] > 0):
        v["left"].append((int(u), p_value(beat(x.sum(0) - x[u]), beat(all_ - y[:, u]))))
    return v


def reading(v):
    if v["sd"] > SHARP:
        return "undetermined: too few cases"
    if v["p"] > ALPHA:
        return "not found" if v["smaller"] <= 0.05 else "undetermined: no pass, not excluded"
    if max(p for _, p in v["left"]) > ALPHA:
        return "undetermined: one encounter carries it"
    return "found" if v["pace"] <= SHARED else "undetermined: shared pace"


def load(path, opened=False):
    z = np.load(path)
    if str(z["split"]) != "dev" and z["real"] and not opened:
        raise SystemExit("STOP: held-out pairs at the same moment. They are scored once, with --open-held-out.")
    return z["rows"], [str(d) for d in z["days"]], int(z["turns"]), set(z["read"].tolist()), z["many"]


def meet(days):
    """The encounter of every recorder-day: site and first date."""
    site, day = [d.split()[0] for d in days], [d.split()[2] for d in days]
    met = {s: encounters({d for q, d in zip(site, day, strict=True) if q == s}) for s in set(site)}
    return [f"{s} {met[s][d]}" for s, d in zip(site, day, strict=True)]


def tables(rows, planted, days, turns):
    """Files, the encounter of each, names of the encounters, sums of the turned pairs and of each planted size."""
    both = np.concatenate([rows, planted])
    files, at = np.unique(both[:, 0].astype(int), return_index=True)
    met = meet(days)
    names = sorted(set(met))
    unit = np.array([names.index(met[d]) for d in both[at, 3].astype(int)])
    push = {s: sums(planted[planted[:, 2] == s], files, turns) for s in np.unique(planted[:, 2])}
    return files, unit, names, sums(turned(rows), files, turns), push


def turned(rows):
    return rows[(rows[:, 1] >= 0) & (rows[:, 2] == 0)]


# ---------------------------------------------------------------- power


def copy_design(path, rows, days, files, turns, rng):
    """Development files that together have about the pairs and the information of each held-out date, and their encounter."""
    null = turned(rows)
    n = np.searchsorted(files, null[:, 0].astype(int))
    have = np.column_stack([np.bincount(n, minlength=len(files)), np.bincount(n, null[:, 5], len(files))]) / turns
    pool = np.flatnonzero(have[:, 0] > 0)
    with path.open(newline="") as f:
        want = [r for r in csv.DictReader(f) if r["split"] == "held"]
    met = meet([f"{r['site']} {r['dep']} {r['date']}" for r in want])
    names, pick, unit = sorted(set(met)), [], []
    for r, m in zip(want, met, strict=True):
        pairs, info = float(r["pair_minutes"]), float(r["information"])
        if not pairs or not info:
            continue
        best = np.inf, None
        for _ in range(400):
            c = rng.choice(pool, rng.integers(1, min(int(r["files"]), len(pool)) + 1), replace=False)
            q = have[c].sum(0)
            miss = abs(np.log(q[0] / pairs)) + abs(np.log(max(q[1], 1e-4) / max(info, 5e-4)))
            if miss < best[0]:
                best = miss, c
        pick += list(best[1])
        unit += [names.index(m)] * len(best[1])
    return np.array(pick), np.array(unit), len(names)


def trial(table, null, many, unit, units, rng):
    """One data set, every file in one turn, and 999 turned sets that never use that turn, as with the real pairs. The
    third value holds 999 sets in which that turn is one of those a file can take."""
    j = rng.integers(0, many)
    x, base = np.zeros((units, *null.shape[2:])), np.zeros((999, units, *null.shape[2:]))
    with_ = np.zeros_like(base)
    for f, (u, k, m) in enumerate(zip(unit, j, many, strict=True)):
        x[u] += table[f, k]
        if m > 1:
            base[:, u] += null[f, (k + rng.integers(1, m, 999)) % m]
        own = np.concatenate([null[f, [(k + i) % m for i in range(1, m)]], table[f, k][None]])
        with_[:, u] += own[rng.integers(0, m, 999)]
    return x, base, with_


def power(rows, planted, days, turns, many, sims, design, more):
    """Encounters are drawn with replacement, so that a run of poor or rich ones shows."""
    rng = np.random.default_rng(SEED)
    files, unit, names, null, push = tables(rows, planted, days, turns)
    push |= {name: sums(t[t[:, 2] == CLAIM], files, turns) for name, t in more.items()}
    many, got, facts = many[files], {}, []
    print(f"turns a file: {dict(sorted(Counter(many.tolist()).items()))}")
    copies = COPIES if design else 1
    for copy in range(copies):
        pick, u, units = copy_design(design, rows, days, files, turns, rng) if design else (np.arange(len(files)), unit, len(names))
        near, all_ = draw(push[CLAIM][pick], u, units, 999, rng), draw(null[pick], u, units, 999, rng)
        i = all_[..., 1].sum(2).mean(0)
        facts.append((beat(all_.sum((1, 2))).mean(), beat(all_.sum((1, 2))).std(), (i > 0).sum(), i.sum() ** 2 / (i**2).sum(), i.max() / i.sum()))
        tables_ = {"no push": null[pick]} | {s if isinstance(s, str) else f"push {s:g} ms": t[pick] for s, t in push.items() if s}
        for name in (*tables_, f"push {HALF:g} ms in {100 * (CLAIM / HALF) ** 2:.0f}% of encounters"):
            for _ in range(sims // copies):
                if name in tables_:
                    t = tables_[name]
                else:
                    t = np.where((rng.random(units) < (CLAIM / HALF) ** 2)[u][:, None, None, None], push[HALF][pick], null[pick])
                x, base, own = trial(t, null[pick], many[pick], u, units, rng)
                d = rng.integers(0, units, units)
                if x[d][..., 1].sum():
                    v = verdict(x[d], base[:, d], near[:, d])
                    got.setdefault(name, []).append((copy, v["p"] <= ALPHA, reading(v), p_value(v["beat"], beat(own[:, d].sum((1, 2)))) <= ALPHA))
    f = np.mean(facts, 0)
    print(f"{'copies of the held-out design' if design else 'the files themselves'}: {len(facts)}; turned beat {f[0]:+.2f} ({f[1]:.2f}) ms2; {f[2]:.0f} encounters with pairs, worth {f[3]:.1f} equal ones, the largest holds {100 * f[4]:.0f}%")
    for name, r in got.items():
        parts = ", ".join(f"{k} {c / len(r):.3f}" for k, c in sorted(Counter(x[2] for x in r).items()))
        one = [np.mean([x[1] for x in r if x[0] == c]) for c in range(copies)]
        spread = f" (copies {np.quantile(one, 0.1):.2f} to {np.quantile(one, 0.9):.2f})" if design else ""
        print(f"  {name}: p <= {ALPHA} in {np.mean([x[1] for x in r]):.3f}{spread}, {np.mean([x[3] for x in r]):.3f} if the real moment is one of the turns; {parts}", flush=True)


# ---------------------------------------------------------------- score


def part(name, now, null, keep, unit, units, rng):
    """One secondary line: p for some of the files, or for other limits."""
    b, s = draw(null[keep], unit[keep], units, 1999, rng), now[keep].sum((0, 1))
    y = beat(b.sum((1, 2)))
    print(f"  {name} (secondary): {beat(s.sum(0)):+.2f}; {y.mean():+.2f} ({y.std():.2f}); p {p_value(beat(s.sum(0)), y):.4f}")


def score(rows, planted, days, turns, read, many):
    rng = np.random.default_rng(SEED)
    files, unit, names, null, push = tables(rows, planted if planted is not None else rows[:0], days, turns)
    base = draw(null, unit, len(names), DRAWS, rng)
    near = draw(push[CLAIM], unit, len(names), 999, rng) if push else None
    now = rows[rows[:, 1] < 0]
    one = sums(now, files, 1)
    real = np.zeros((len(names), *one.shape[2:]))
    np.add.at(real, unit, one[:, 0])
    v = verdict(real, base, near)
    x, y = real.sum(1), base.sum(2)
    print(f"{len(now)} pair-minutes in {len(np.unique(now[:, 0]))} files and {(x[:, 1] > 0).sum()} encounters")
    print(f"BEAT {v['beat']:+.3f} ms2; turned {v['mean']:+.3f} ({v['sd']:.3f}); p {v['p']:.4f}")
    more = [np.concatenate([t[:m], o]) for t, o, m in zip(null, one, many[files], strict=True)]
    own = beat(sum(t.sum(1)[rng.integers(0, len(t), DRAWS)] for t in more))
    print(f"WITH the real moment as one of the turns: {own.mean():+.3f} ({own.std():.3f}); p {p_value(v['beat'], own):.4f}")
    m = same_pace(real, base)
    print(f"LIKE PACE turned {m.mean():+.3f} ({m.std():.3f}); p {v['pace']:.4f}; share of information by |log(T_A/T_B)| up to {', '.join(map(str, PACE))} and over:")
    r, n = real.sum(0)[:, 1], base.sum(1)[..., 1].mean(0)
    print(f"  real {' '.join(f'{q:.3f}' for q in r / r.sum())}; turned {' '.join(f'{q:.3f}' for q in n / n.sum())}")
    for u, p in v["left"]:
        b = beat(y[:, u])
        print(f"  {names[u]}: {100 * x[u, 1] / x[:, 1].sum():.1f}% of the information, beat {beat(x[u]):+.2f}, turned {b.mean():+.2f} ({b.std():.2f}); without it p {p:.4f}")
    every, turned_ = np.ones(len(files), bool), turned(rows)
    for floor, cap in ((1e-9, 1e9), (1e-9, CAP), (FLOOR, 1e9), (15.0, CAP)):
        a, b = sums(now, files, 1, floor, cap), sums(turned_, files, turns, floor, cap)
        part(f"floor {floor:.0f} ms, cap {cap:.0f}", a, b, every, unit, len(names), rng)
    part("rank beat", *(ranks(q, turned_, files, t) for q, t in ((now, 1), (turned_, turns))), every, unit, len(names), rng)
    day = dict(zip(rows[:, 0].astype(int), rows[:, 3].astype(int)))
    where = np.array([days[day[f]] if f in day else "" for f in files])
    new = np.array([w not in read for w in where])
    if not new.all():
        part("without the dates of #1255", one, null, new, unit, len(names), rng)
    for k in sorted({w[:5] for w in where if w}):
        keep = np.array([w[:5] == k for w in where])
        if one[keep][..., 1].sum():
            part(f"only {k}", one, null, keep, unit, len(names), rng)
    if planted is not None:
        print(f"PLANTED {CLAIM} ms: {100 * v['smaller']:.1f}% of data sets give no more")
        print(f"READING: {reading(v)}")


def self_test():
    rng = np.random.default_rng(0)

    def fake(push, files=40, turns=12):
        return np.array([(f, k, 0, f // 5, rng.normal() * 0.03 + 0.5e-3 * (push if k < 0 else 0), 1e-3, 20.0, 0, 0, rng.uniform(0, 0.4)) for f in range(files) for k in range(-1, turns) for _ in range(30)])

    days = [f"BLE 3 2019-0{i + 1}-01" for i in range(8)]
    assert meet(["BLE 3 2019-04-01", "BLE 4 2019-04-03", "SAV 3 2019-04-03"]) == ["BLE 2019-04-01", "BLE 2019-04-01", "SAV 2019-04-03"]
    for push, want in ((0, False), (12, True)):
        rows = fake(push)
        files, unit, names, null, _ = tables(rows, rows[:0], days, 12)
        assert (null[..., 1].sum(2) > 0).all()  # every file is in every turn
        real = np.zeros((8, 4, 2))
        np.add.at(real, unit, sums(rows[rows[:, 1] < 0], files, 1)[:, 0])
        v = verdict(real, draw(null, unit, 8, 999, rng), None)
        assert (v["p"] <= 0.01) == want and (v["pace"] <= 0.01) == want
        q = turned(rows)
        a, b = ranks(rows[rows[:, 1] < 0], q, files, 1), ranks(q, q, files, 12)
        assert (p_value(beat(a.sum((0, 1, 2))), beat(draw(b, unit, 8, 999, rng).sum((1, 2)))) <= 0.01) == want
    short = np.concatenate([null[:2, :6]] * 2, 1)  # six turns, repeated
    x, base, _ = trial(short, short, np.full(2, 6), np.zeros(2, int), 1, rng)
    assert (base[:, 0, :, 0] != x[0, :, 0]).any(1).all()
    # a beat that sits only in pairs of like pace, and more of these in the real pairs, is caught
    null = np.zeros((999, 1, 4, 2))
    null[..., 1], null[:, 0, 0, 0] = 1, 8 + rng.normal(size=999)
    real = np.array([[[32.0, 4], [0, 0], [0, 0], [0, 0]]])
    assert p_value(beat(real.sum((0, 1))), beat(null.sum((1, 2)))) < 0.01 and p_value(8, same_pace(real, null)) > 0.3
    ok = {"sd": 1, "p": 0.04, "left": [(0, 0.05)], "smaller": 0.5, "pace": 0.05}
    assert reading(ok) == "found" and reading({**ok, "pace": 0.06}).endswith("pace")
    assert reading({**ok, "left": [(0, 0.06)]}).endswith("carries it") and reading({**ok, "sd": 2}).endswith("cases")
    assert reading({**ok, "p": 0.3, "smaller": 0.01}) == "not found" and reading({**ok, "p": 0.06}).endswith("excluded")
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("rows", type=Path, nargs="?")
    ap.add_argument("planted", type=Path, nargs="?")
    ap.add_argument("--power", type=int, metavar="SIMS")
    ap.add_argument("--design", type=Path, metavar="SUPPLY.csv")
    ap.add_argument("--also", nargs="+", default=[], metavar="PLANTED.npz", help="with --power, more rows with other pushes")
    ap.add_argument("--open-held-out", action="store_true", help="the one score of the held-out pairs")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    rows, days, turns, read, many = load(a.rows, a.open_held_out)
    planted = None
    if a.planted:
        planted, same, places, *_ = load(a.planted, a.open_held_out)
        if days != same or turns != places:
            raise SystemExit("the two tables hold different days or turns")
    if a.power:
        more = {f"push {CLAIM} ms, {Path(p).stem}": load(p)[0] for p in a.also}
        return power(rows, planted, days, turns, many, a.power, a.design, more)
    if not (rows[:, 1] < 0).any():
        raise SystemExit("no pairs at the same moment in these rows")
    score(rows, planted, days, turns, read, many)


if __name__ == "__main__":
    main()
