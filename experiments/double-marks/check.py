"""Second count of T-2538, written by a reviewing agent from plan.md and
experiments/wearer-join-plan.md. It imports nothing from the study or from T-737.
The reviewer had read the study's program before writing this one.

    python3 -I experiments/double-marks/check.py "$D"

Parts 1 to 3 recompute the planned numbers. Parts 4 to 8 are attacks chosen after the score.
"""
import csv
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal, getcontext
from pathlib import Path

import numpy as np

getcontext().prec = 40
SEC = 10 ** 12                                     # whole picoseconds
MS = SEC // 1000
T975 = {11: 2.2010, 12: 2.1788, 13: 2.1604, 14: 2.1448, 15: 2.1314}


def ps(x):
    return int((x * SEC).to_integral_value())


def read(root):
    day = {}
    with (root / "S01/DominicaCodas.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            d, m, y = r["Date"].strip().replace("/", "-").split("-")
            day[r["codaNUM2018"]] = f"{int(y):04d}-{int(m):02d}-{int(d):02d}"
    rows, votes, ids = [], defaultdict(Counter), defaultdict(Counter)
    with (root / "S19A/dswp-2014-2016-retagged-maor-2025.csv").open(encoding="utf-8-sig", newline="") as f:
        for q, r in enumerate(csv.DictReader(f)):
            n = int(r["nClicks"])
            gaps = [Decimal(r[f"ICI{k}"].strip()) for k in range(1, min(n, 41))]
            t = [Decimal(r["TsTo"].strip())]
            for g in gaps:
                if g <= 0:
                    break
                t.append(t[-1] + g)
            role = {"1.0": "w", "0.0": "o"}.get(r["Focal"].strip())
            rows.append(dict(q=q, tag=r["Tag"], n=n, gaps=gaps, c=[ps(x) for x in t], role=role,
                             full=n <= 40 and len(t) == n,
                             ipi=[r[f"IPI{k}"].strip() for k in range(1, 41)]))
            if r["codaNUM2018"] in day:
                votes[r["Tag"]][day[r["codaNUM2018"]]] += 1
            if role == "w":
                ids[r["Tag"]][r["IDN"]] += 1
    return (rows, {t: v.most_common(1)[0][0] for t, v in votes.items()},
            {t: v.most_common(1)[0][0] for t, v in ids.items()})


def twins(rows, date):
    """Same coda on two tags of one date: both rows are flagged."""
    out, tol = set(), Decimal("0.002")
    g = defaultdict(list)
    for r in rows:
        g[date.get(r["tag"]), r["n"]].append(r)
    for (d, _), v in g.items():
        for a in v if d else ():
            if a["role"] == "w":
                for b in v:
                    if a["tag"] != b["tag"] and all(abs(x - y) <= tol for x, y in zip(a["gaps"], b["gaps"])):
                        out |= {a["q"], b["q"]}
    return out


def silences(rows, flag):
    """[tag, end of the wearer's coda, length, did a start end it, row of that start]"""
    out = []
    tags = defaultdict(list)
    for r in rows:
        tags[r["tag"]].append(r)
    for tag in sorted(tags):
        v = sorted(tags[tag], key=lambda r: (r["c"][0], r["q"]))
        far, group, edge = None, {}, []
        for r in v:
            if far is None or r["c"][0] > far + 30 * SEC:
                edge.append(r["c"][-1])
                far = r["c"][-1]
            far = max(far, r["c"][-1])
            edge[-1] = far
            group[r["q"]] = len(edge) - 1
        w = [r for r in v if r["role"] == "w"]
        blind = [r["c"][-1] for r in v if r["role"] == "o" and not r["full"]]
        fl = [r for r in v if r["q"] in flag]
        for k, r in enumerate(w):
            if not r["full"] or r["q"] in flag:
                continue
            e = r["c"][-1]
            if any(x["c"][0] <= e and x["c"][-1] >= e - 60 * SEC for x in fl):
                continue
            nx = w[k + 1] if k + 1 < len(w) else None
            if nx and nx["c"][0] <= e or any(b <= e < b + 7 * SEC for b in blind):
                continue
            end = min(e + 60 * SEC, edge[group[r["q"]]])
            hit = bool(nx and group[nx["q"]] == group[r["q"]] and nx["c"][0] <= end)
            if hit:
                end = nx["c"][0]
            for b in blind:
                if e < b < end:
                    end, hit = b, False
            for x in fl:
                if e < x["c"][0] <= end:
                    end, hit = x["c"][0], False
            if end > e:
                out.append((tag, e, end - e, hit, nx["q"] if hit else None))
    return out


def within(sorted_times, lo, hi):
    """How many times lie in (lo, hi]."""
    return np.searchsorted(sorted_times, hi, "right") - np.searchsorted(sorted_times, lo, "right")


class Table:
    def __init__(self, rows, date, flag, who):
        self.rows, self.sil = rows, silences(rows, flag)
        self.tags = sorted({s[0] for s in self.sil})
        self.t, self.X, self.ev, self.obs, self.tag, self.target = {}, [], [], [], [], []
        n = base = 0
        self.span = []
        for tag in self.tags:
            s = [x for x in self.sil if x[0] == tag]
            e, L = np.array([x[1] for x in s]), np.array([x[2] for x in s])
            mine = [r for r in rows if r["tag"] == tag]
            on = np.sort([r["c"][0] for r in mine if r["role"] == "o"] or [10 ** 18])
            off = np.sort([r["c"][-1] for r in mine if r["role"] == "o" and r["full"]] or [10 ** 18])
            own = np.sort([r["c"][-1] for r in mine if r["role"] == "w" and r["full"] and r["q"] not in flag])
            ts, b0 = [], base
            for k, x in enumerate(s):
                if x[3]:
                    risk = np.flatnonzero(L >= x[2])
                    t = e[risk] + x[2]
                    ts.append(t)
                    self.X.append(np.stack([
                        within(off, t - 2 * SEC, t) > 0, np.log1p(within(off, t - 60 * SEC, t - 2 * SEC)),
                        np.log1p(within(on, t - 60 * SEC, t - SEC)), np.log1p(within(own, t - 60 * SEC, t))], 1))
                    self.obs.append(base + int(np.searchsorted(risk, k)))
                    self.ev.append(np.full(len(t), n))
                    self.tag.append(tag)
                    self.target.append(x[4])
                    n += 1
                    base += len(t)
            if ts:
                self.span.append((tag, b0, base, np.concatenate(ts)))
        self.X, self.ev, self.obs = np.concatenate(self.X).astype(float), np.concatenate(self.ev), np.array(self.obs)
        self.date = np.array([date[t] for t in self.tag])
        self.who = np.array([who[t] for t in self.tag])

    def cue(self, without=frozenset()):
        z = np.zeros(len(self.ev))
        for tag, a, b, t in self.span:
            on = np.sort([r["c"][0] for r in self.rows if r["tag"] == tag and r["role"] == "o"
                          and r["q"] not in without] or [10 ** 18])
            z[a:b] = within(on, t - SEC, t) > 0
        return z

    def seen(self, z):
        size = np.bincount(self.ev)
        return int(z[self.obs].sum()), float((np.bincount(self.ev, z) / size).sum())

    def fit(self, z, keep=None):
        X, ev, obs = np.column_stack([z, self.X]), self.ev, self.obs
        if keep is not None:
            m = keep[ev]
            new = np.cumsum(m) - 1
            obs = new[obs[keep]]
            X, ev = X[m], (np.cumsum(keep) - 1)[ev[m]]
        b = np.zeros(5)
        cut = np.flatnonzero(np.r_[True, ev[1:] != ev[:-1]])
        for _ in range(50):
            u = np.exp(np.clip(X @ b, -50, 50))
            u /= np.add.reduceat(u, cut)[ev]
            m = np.add.reduceat(u[:, None] * X, cut)
            H = X.T @ (u[:, None] * X) - m.T @ m + np.eye(5)
            step = np.linalg.solve(H, X[obs].sum(0) - m.sum(0) - b)
            b += step
            if abs(step).max() < 1e-9:
                break
        return b, H

    def ratio(self, without=frozenset(), wide=True):
        z = self.cue(without)
        b, H = self.fit(z)
        if not wide:
            return math.exp(b[0])
        half = [1.96 * math.sqrt(np.linalg.inv(H)[0, 0])]
        for g in (self.date, self.who):            # every refit run to the end
            names = sorted(set(g))
            v = np.array([self.fit(z, g != x)[0][0] for x in names])
            k = len(v)
            half.append(T975[k - 1] * math.sqrt((k - 1) / k * ((v - v.mean()) ** 2).sum()))
        return math.exp(b[0]), math.exp(b[0] - max(half)), math.exp(b[0] + max(half))


def meet(rows):
    """Double marks {row: {click}}, and each other coda's least distance to a wearer click."""
    dbl, gap, pairs = defaultdict(set), {}, []
    for tag in sorted({r["tag"] for r in rows}):
        side = {k: sorted((t, r["q"], j) for r in rows if r["tag"] == tag and r["role"] == k
                          for j, t in enumerate(r["c"])) for k in "wo"}
        if not side["w"] or not side["o"]:
            continue
        w = np.array([x[0] for x in side["w"]])
        for t, q, j in side["o"]:
            a, b = np.searchsorted(w, t - MS, "left"), np.searchsorted(w, t + MS, "right")
            for k in range(a, b):
                dbl[q].add(j)
                dbl[side["w"][k][1]].add(side["w"][k][2])
                pairs.append(((q, j), side["w"][k][1:]))
            i = np.searchsorted(w, t)
            gap[q] = min([gap.get(q, 10 ** 18)] + [abs(int(w[k]) - t) for k in (i - 1, i) if 0 <= k < len(w)])
    return dbl, gap, pairs


def repair(rows, dbl):
    out = []
    for r in rows:
        c = [t for j, t in enumerate(r["c"]) if j not in dbl.get(r["q"], ())]
        if len(c) == len(r["c"]):
            out.append(r)
        elif len(c) > 1:
            out.append(dict(r, c=c))
    return out


def nears(rng, double, near, tag):
    out, rest, lack = set(), [], 0
    want = Counter(tag[q] for q in double)
    for t in sorted(set(tag[q] for q in near) | set(want)):
        v = rng.permutation([q for q in near if tag[q] == t]).astype(int).tolist()
        out |= set(v[:want[t]])
        rest += v[want[t]:]
        lack += max(0, want[t] - len(v))
    return out | set(rng.permutation(rest)[:lack].astype(int).tolist())


def spin(rows, rng):
    """All but the wearer move together round each spell of calling (gap 30 s)."""
    new = {}
    for tag in sorted({r["tag"] for r in rows}):
        v = sorted((r for r in rows if r["tag"] == tag), key=lambda r: (r["c"][0], r["q"]))
        box = []
        for r in v:
            if not box or r["c"][0] > box[-1][1] + 30 * SEC:
                box.append([r["c"][0], r["c"][-1], []])
            box[-1][1] = max(box[-1][1], r["c"][-1])
            box[-1][2].append(r)
        for a, b, g in box:
            u = int(rng.random() * (b - a))
            for r in g:
                if r["role"] == "o":
                    s = u - (b - a if r["c"][0] + u >= b else 0)
                    new[r["q"]] = dict(r, c=[t + s for t in r["c"]])
    return [new.get(r["q"], r) for r in rows]


def f3(x):
    return f"{x[0]:.4f} ({x[1]:.2f} to {x[2]:.2f})"


def main(root):
    rows, date, who = read(root)
    tag = {r["q"]: r["tag"] for r in rows}
    at = {r["q"]: r for r in rows}
    flag = twins(rows, date)
    dbl, gap, pairs = meet(rows)
    double = {q for q, d in gap.items() if d <= MS}
    near = {q for q, d in gap.items() if MS < d <= 40 * MS}
    print("1. counts: other codas", len(gap), "double", len(double), "near", len(near), "| twins flagged", len(flag))
    big = [q for q in gap if date[tag[q]] == "2015-03-02"]
    print("   on 2 March 2015:", len(big), len(double & set(big)), len(near & set(big)))
    pl = Counter()
    for q, ks in dbl.items():
        for k in ks:
            pl[at[q]["role"], "first" if k == 0 else "last" if k == len(at[q]["c"]) - 1 else "inside"] += 1
    print("   place of the doubled click:", dict(sorted(pl.items())), "sum", sum(pl.values()))

    def block(rr, name, seed):
        a, fx = Table(rr, date, flag, who), Table(repair(rr, dbl), date, flag, who)
        rng = np.random.default_rng(seed)
        r3 = np.array([a.ratio(nears(rng, double & {r["q"] for r in rr}, near & {r["q"] for r in rr}, tag), False)
                       for _ in range(300)])
        r1, r2 = fx.ratio(), a.ratio(double)
        v = ("falls" if min(r1[2], r2[2]) < 1.5 else "stands" if r1[1] > 1.5 and r2[1] > 1 else "undecided")
        q = r2[0] / np.median(r3)
        print(name)
        print(f"   as listed {f3(a.ratio())}, starts {len(a.obs)}, joint {a.seen(a.cue())}")
        print(f"   repaired  {f3(r1)}, starts {len(fx.obs)}, joint {fx.seen(fx.cue())}")
        print(f"   dropped   {f3(r2)}, joint {a.seen(a.cue(double))}")
        print(f"   near misses dropped {np.median(r3):.3f} (90% {np.quantile(r3, .05):.2f} to {np.quantile(r3, .95):.2f}),"
              f" quotient {q:.3f} | {v}, size", "alike" if q >= .97 else "inflated" if q < .93 else "between")
        return a
    a = block(rows, "2. main comparison, own near-miss draws, every left-out group refitted", 1)
    block([r for r in rows if date.get(r["tag"]) != "2015-03-02"], "3. without 2 March 2015", 2)

    print("4. do near misses run together with the wearer as much as doubled codas do?")
    w = defaultdict(list)
    for r in rows:
        if r["role"] == "w":
            w[r["tag"]].append((r["c"][0], r["c"][-1]))
    z = a.cue()
    st = {t: s for t, s in zip(a.target, [at[q]["c"][0] for q in a.target])}
    for name, g in (("doubled", double), ("near miss", near), ("other", set(gap) - double - near)):
        ov = [max(0, max(min(e, at[q]["c"][-1]) - max(s, at[q]["c"][0]) for s, e in w[tag[q]])) / SEC for q in g]
        j = sum(any(tag[t] == tag[q] and 0 <= s - at[q]["c"][0] < SEC for t, s in st.items()) for q in g)
        print(f"   {name:9s}: {len(g)} codas, overlap in {np.mean(np.array(ov) > 0):.0%}, median {np.median(ov):.2f} s,"
              f" begun in the second before a counted start {j} = {j / len(g):.0%}")

    print("5. is the pulse interval at the doubled click the same number in both rows?")
    c = Counter()
    for (q, j), (p, k) in pairs:
        if j < 40 and k < 40:
            x, y = at[q]["ipi"][j], at[p]["ipi"][k]
            c["no value" if not x or not y or float(x) == 0 or float(y) == 0 else
              "same" if float(x) == float(y) else "differs"] += 1
    print("  ", dict(c), "of", len(pairs))

    print("6. no link, 154 false codas: how bad can it get? (60 worlds a row, medians)")
    counted = defaultdict(list)
    for q in a.target:
        counted[tag[q]].append(q)
    allw = defaultdict(list)
    for r in rows:
        if r["role"] == "w":
            allw[r["tag"]].append(r["q"])
    want = Counter(tag[q] for q in double)
    others = defaultdict(list)
    for q in gap:
        others[tag[q]].append(q)
    for name, pool in (("placed on any wearer coda (the study's 'worst case')", allw),
                       ("placed only on different starts that are counted", counted)):
        res, says, hits = [], Counter(), []
        for s in range(60):
            rng = np.random.default_rng([3, s])
            new = {r["q"]: r for r in spin(rows, rng)}
            for t, n in sorted(want.items()):
                pick = pool[t]
                tg = rng.permutation(pick)[:n] if pool is counted else rng.choice(pick, n)
                for q, p in zip(rng.permutation(others[t]).tolist(), tg.tolist()):
                    b, c0 = new[q]["c"], new[p]["c"]
                    ok = [x - y for x in c0 for y in b if 0 <= c0[0] - b[0] - (x - y) < SEC]
                    if ok:
                        k = ok[rng.integers(len(ok))]
                        new[q] = dict(new[q], c=[x + k for x in b])
            rr = list(new.values())
            d2, g2, _ = meet(rr)
            bad = {q for q, d in g2.items() if d <= MS}
            m = Table(rr, date, flag, who)
            r1, r2 = Table(repair(rr, d2), date, flag, who).ratio(), m.ratio(bad)
            res.append((m.ratio(frozenset(), False), r1[0], r2[0]))
            hits.append(m.seen(m.cue())[0] - m.seen(m.cue(bad))[0])
            says["falls" if min(r1[2], r2[2]) < 1.5 else "stands" if r1[1] > 1.5 and r2[1] > 1 else "undecided"] += 1
        v = np.array(res)
        print(f"   {name}: as listed {np.median(v[:, 0]):.2f} (95% of worlds {np.quantile(v[:, 0], .025):.2f} to "
              f"{np.quantile(v[:, 0], .975):.2f}), repaired {np.median(v[:, 1]):.2f}, dropped {np.median(v[:, 2]):.2f};"
              f" joint starts that go when doubles are dropped {np.median(hits):.0f}; {dict(says)}")
    print("   the same in the real table:", a.seen(z)[0] - a.seen(a.cue(double))[0])

    print("7. twins looked for again in the repaired table")
    fx = repair(rows, dbl)
    re = []
    for r in fx:
        re.append(r if r is at[r["q"]] else
                  dict(r, n=r["n"] - len(at[r["q"]]["c"]) + len(r["c"]),
                       gaps=[Decimal(y - x) / SEC for x, y in zip(r["c"], r["c"][1:])]))
    fl2 = twins(re, date)
    t2 = Table(re, date, fl2, who)
    print(f"   flagged {len(fl2)}, starts {len(t2.obs)}, repaired ratio {t2.ratio(wide=False):.3f}")

    print("8. other codas with a click near one of the wearer's, wearer clicks moved by 60 to 400 ms, 36 moves")
    side = {}
    for t in sorted({tag[q] for q in gap}):
        o = sorted((x, q) for q in others[t] for x in at[q]["c"])
        side[t] = (np.array([x for x, _ in o]), [q for _, q in o],
                   np.sort([x for p in allw[t] for x in at[p]["c"]]))

    def close(shift, lim):
        got = set()
        for o, q, w_ in side.values():
            w_ = w_ + shift * MS
            n = np.searchsorted(w_, o + lim * MS, "right") - np.searchsorted(w_, o - lim * MS, "left")
            got |= {q[i] for i in np.flatnonzero(n)}
        return len(got)
    for lim in (1, 10, 20, 40):
        v = {k * s: close(k * s, lim) for k in range(60, 401, 20) for s in (-1, 1)}
        u = np.array(list(v.values()))
        by = [np.mean([v[k] for k in v if lo <= abs(k) <= hi]) for lo, hi in ((60, 120), (140, 260), (280, 400))]
        print(f"   {lim} ms: real {close(0, lim)}, moved {u.mean():.0f}, spread (SD) {u.std(ddof=1):.0f}, "
              f"lowest {u.min()}, highest {u.max()}; by size of move (60-120, 140-260, 280-400): "
              + ", ".join(f"{x:.0f}" for x in by))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
