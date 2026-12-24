"""After the reviews of 24 December 2026: the checks that were missing or not like for like. The vote itself (score.py) is unchanged.

Usage: python3 -I experiments/hump-answer/recount.py DIR LAGS      (NumPy, pandas)   LAGS: folder with <tag A>_<tag B>.csv from peaks.py
1 rival of the plan: companion's calls that begin just after the start of a run, beside those that ended just before it
2 only the span in which every tag of the group has notes   3 single wedged calls dropped by the words of the plan
4 clocks moved a little   5 lag kept, by the time between two calls, and matched for group and time   6 lag change by loudness margin
"""
import importlib.util
import pathlib
import sys

import numpy as np
import pandas as pd

spec = importlib.util.spec_from_file_location("s", pathlib.Path(__file__).with_name("score.py"))
s = importlib.util.module_from_spec(spec)
spec.loader.exec_module(s)
fold = lambda v: np.abs((v + 50) % 100 - 50)
SAME, GOOD, N = 1.5, .8, 4000
d = s.table(sys.argv[1])
raw = {g: s.calls(x) for g, x in d.groupby("group")}
data = {g: s.trains(c, tags, True) for g, (c, tags) in raw.items()}
rng = np.random.default_rng(2)


def after(starts, begins):
    """Starts that are followed within 4 s by the beginning of a companion's call."""
    i = np.searchsorted(begins, starts, side="right")
    return int(np.sum(np.r_[begins, np.inf][i] - starts <= s.ANSWER))


def line(word, groups):
    s.rng = np.random.default_rng(1)
    r, mean, ci, p, each = s.score(groups)
    same = sum(np.sign(a - b) == np.sign(r - mean) for a, b, _ in each.values())
    print(f"{word}: {r} of {sum(v[2] for v in each.values())}, by chance {mean:.1f} ({ci[0]:.0f} to {ci[1]:.0f}), p {p:.4f}, same direction in {same} of {len(each)}"
          + " | " + ", ".join(f"{g} {a} against {b:.1f} of {m}" for g, (a, b, m) in each.items()), flush=True)


# 1
line("1 before the start (the vote)", data)
real, null, each = 0, np.zeros(N), []
for g, tr in data.items():
    r, q = 0, np.zeros(N)
    for k, (st, _, _) in tr.items():
        b = np.sort(np.concatenate([v[1] for u, v in tr.items() if u != k]))
        r += after(st, b)
        q += [after(st + h, b) for h in rng.choice([-1, 1], N) * rng.uniform(20, 120, N)]
    real, null = real + r, null + q
    each.append(f"{g} {r} against {q.mean():.1f}")
p = (1 + np.sum(np.abs(null - null.mean()) >= abs(real - null.mean()))) / (N + 1)
print(f"1 after the start: {real}, by chance {null.mean():.1f} ({np.quantile(null, .025):.0f} to {np.quantile(null, .975):.0f}), p {p:.4f} | " + ", ".join(each))

# 2
cut = {}
for g, x in d.groupby("group"):
    c, tags = raw[g]
    first = x[x.tag == tags[0]].t.to_numpy()
    own = [x[x.tag == k].t.to_numpy() - (0 if k == tags[0] else s.offset(first, x[x.tag == k].t.to_numpy())[0]) for k in tags]
    lo, hi = max(v.min() for v in own), min(v.max() for v in own)
    cut[g] = s.trains(c[(c.t >= lo) & (c.t <= hi)].reset_index(drop=True), tags, True)
    print(f"2 {g}: notes of all tags from {lo:.0f} to {hi:.0f} s on the clock of {tags[0]}, {np.mean((c.t >= lo) & (c.t <= hi)):.0%} of the calls")
line("2 span of all tags", cut)
line("2 the same, mn25_174 alone", {"mn25_174": cut["mn25_174"]})


# 3
def plan_trains(c, tags):
    loose, out = s.trains(c, tags, False), {}
    who, t, e = c.who.to_numpy(), c.t.to_numpy(), c.end.to_numpy()
    for k, (st, tt, ee) in loose.items():
        keep = []
        for a in st:
            q = np.flatnonzero((t == a) & (who == k))[0]
            n = np.searchsorted(tt, a)
            single = n + 1 == len(tt) or tt[n + 1] - ee[n] >= s.QUIET
            wedge = single and 0 < q < len(c) - 1 and who[q - 1] == who[q + 1] and who[q - 1] in tags and who[q - 1] != k and a - e[q - 1] < s.ANSWER and t[q + 1] - e[q] < s.ANSWER
            keep.append(not wedge)
        out[k] = st[np.array(keep)], tt, ee
    return out


line("3 wedge rule by the words of the plan", {g: plan_trains(*v) for g, v in raw.items()})

# 4
keep_offset = s.offset
for h in (-.1, -.035, .035, .1):
    s.offset = lambda a, b: (keep_offset(a, b)[0] + h, 0, 0)
    line(f"4 every other clock moved by {h:+.3f} s", {g: s.trains(*s.calls(x), True) for g, x in d.groupby("group")})
s.offset = keep_offset

# 5 and 6
pairs = []
for g, x in d.groupby("group"):
    c, tags = raw[g]
    first = x[x.tag == tags[0]].t.to_numpy()
    off = {k: 0 if k == tags[0] else s.offset(first, x[x.tag == k].t.to_numpy())[0] for k in tags}
    for i, a in enumerate(tags):
        for b in tags[i + 1:]:
            y = pd.read_csv(pathlib.Path(sys.argv[2]) / f"{a}_{b}.csv")
            y = y[y.h2 < GOOD]
            at, lag, loud = y.t_a.to_numpy() - off[a], y.lag1.to_numpy(), y.louder_a.to_numpy()
            z = c[c.who.isin([a, b])]
            j = np.array([np.argmin(np.abs(at - t)) for t in z.t])
            ok = np.abs(at[j] - z.t.to_numpy()) < .45
            t, e, w, j, at_c = z.t.to_numpy()[ok], z.end.to_numpy()[ok], z.who.to_numpy()[ok], j[ok], z.index.to_numpy()[ok]
            own = np.where(w == a, loud[j], -loud[j])
            for n in range(len(t)):  # every later call of the two whales within a minute
                for m in range(n + 1, len(t)):
                    if t[m] - e[n] >= 60:
                        break
                    if j[n] != j[m]:
                        pairs.append((g, w[n] == w[m], t[m] - e[n], fold(lag[j[n]] - lag[j[m]]), (own[n] + own[m]) / 2, at_c[m] == at_c[n] + 1))
p = pd.DataFrame(pairs, columns=["group", "same", "gap", "change", "margin", "next"])
p["kept"] = p.change < SAME
for g, y in [("ALL", p)] + list(p.groupby("group")):
    out = []
    for lo, hi in ((-9, 4), (4, 15), (15, 60)):
        q = y[(y.gap >= lo) & (y.gap < hi)]
        a, b = q[q.same], q[~q.same]
        f = lambda v: f"{v.kept.sum()} of {len(v)}" + (f" ({v.kept.mean():.0%})" if len(v) else "")
        out.append(f"{max(lo, 0)} to {hi} s: same mark {f(a)}, other mark {f(b)}")
    print(f"5 lag kept, all pairs, {g}, " + " | ".join(out))
near = p[(p.gap < s.ANSWER) & p.next]
change = near[~near.same]
expect = []
for r in change.itertuples():
    q = near[near.same & (near.group == r.group) & ((near.gap - r.gap).abs() < .5)]
    expect.append(q.kept.mean() if len(q) else np.nan)
ok = np.isfinite(expect)
print(f"5 neighbouring calls whose mark changes: lag kept in {change.kept[ok].sum()} of {ok.sum()}; same mark, same group, time between them within .5 s: {np.nanmean(expect):.0%}, that is {np.nansum(expect):.1f}")
out = []
for lo, hi in ((0, 1.5), (1.5, 3), (3, 4.5), (4.5, 6), (6, 9)):
    q = p[(p.group == "mn23_201") & (p.gap < 15) & (p.margin >= lo) & (p.margin < hi)]
    a, b = q[q.same], q[~q.same]
    out.append(f"{lo} to {hi} dB: other mark median {b.change.median():.1f} ms, kept {b.kept.mean():.0%} of {len(b)}, same mark kept {a.kept.mean():.0%} of {len(a)}")
print("6 mn23_201, pairs under 15 s, by the mean margin of the two calls: " + " | ".join(out))
c = 1500
for db in (1.3, 5.3, 12.1):
    print(f"6 a source r metres from its own tag and {db} dB louder there: a change of whale moves the lag by 1.5 ms or more only if r is above {1.5e-3 * c / 2 / (10 ** (db / 20) - 1):.1f} m")
for r in (0, 2, 4, 7):
    print(f"6 sound made {r} m ahead of the tag, whales 2 m apart side by side: lag changes by {2000 * (np.hypot(r, 2) - r) / c:.1f} ms; 1.5 ms needs whales {np.sqrt((r + 1.5e-3 * c / 2) ** 2 - r ** 2):.1f} m apart")
